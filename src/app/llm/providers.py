from __future__ import annotations

import base64
import json
import logging
import mimetypes
import re
from abc import ABC, abstractmethod
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

import certifi
import httpx

from src.app.core.config import settings
from src.app.schemas.models import MealComponent

logger = logging.getLogger(__name__)


MEAL_PICTURE_BREAKDOWN_FORMAT_PATH = Path(__file__).resolve().parent / "schemas" / "meal_picture_breakdown.json"


@lru_cache
def _load_meal_picture_breakdown_format() -> dict[str, object]:
    with open(MEAL_PICTURE_BREAKDOWN_FORMAT_PATH, encoding="utf-8") as fh:
        payload = json.load(fh)
    if not isinstance(payload, dict):
        raise ValueError("Meal picture breakdown format must be a JSON object")
    return payload


def _build_meal_picture_prompt(text: str | None) -> str:
    payload = _load_meal_picture_breakdown_format()
    format_instructions = str(payload.get("format_instructions", "")).strip()
    rules = payload.get("rules", [])
    output_format = payload.get("output_format")

    lines = [
        "You are a nutrition logging assistant. Your job is to identify EVERY individual food item in a meal photo and return them as separate JSON array entries.",
        "",
        format_instructions,
        "",
        "Rules:",
    ]
    if isinstance(rules, list):
        for rule in rules:
            lines.append(f"- {str(rule).strip()}")
    if output_format is not None:
        lines.append(f"\nExample output format (use this exact shape):\n{json.dumps(output_format, indent=2)}")
    if text:
        lines.append(f"\nUser note about this meal: {text}")
    return "\n".join(lines).strip()


def _confidence_to_float(value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        numeric = float(value)
        return max(0.0, min(1.0, numeric))
    if isinstance(value, str):
        normalized = value.strip().lower()
        mapping = {"low": 0.33, "medium": 0.66, "high": 0.9}
        if normalized in mapping:
            return mapping[normalized]
        try:
            numeric = float(normalized)
        except ValueError:
            return None
        return max(0.0, min(1.0, numeric))
    return None


def _to_string_list(value: object) -> list[str] | None:
    if value is None:
        return None
    if isinstance(value, list):
        converted = [str(item).strip() for item in value if str(item).strip()]
        return converted or None
    if isinstance(value, str):
        cleaned = value.strip()
        return [cleaned] if cleaned else None
    return None


def _to_float(value: object, default: float | None = None) -> float | None:
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip())
        except ValueError:
            return default
    return default


class BaseLLMProvider(ABC):
    @abstractmethod
    def interpret_image(self, image_path: str, text: str | None) -> list[MealComponent]:
        raise NotImplementedError


def _split_food_text(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text.strip())
    if not cleaned:
        return []
    parts = re.split(r",| and | with | plus ", cleaned, flags=re.IGNORECASE)
    return [part.strip(" .").strip() for part in parts if part.strip(" .").strip()]


class StubProvider(BaseLLMProvider):
    def interpret_image(self, image_path: str, text: str | None) -> list[MealComponent]:
        logger.info("Using LLM: Stub (no real vision model)")
        # Best-effort fallback: use user-provided text as component list.
        names = _split_food_text(text or "")
        if not names:
            components = [MealComponent(food_name="Meal from photo", quantity=1.0, unit="serving")]
        else:
            components = [MealComponent(food_name=name, quantity=1.0, unit="serving") for name in names]
        logger.info("Stub provider derived %d components from %s | text=%s", len(components), image_path, text)
        return components


class GeminiProvider(BaseLLMProvider):
    def __init__(self) -> None:
        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is not configured")

    def interpret_image(self, image_path: str, text: str | None) -> list[MealComponent]:
        logger.info("Using LLM: Gemini (model=%s)", settings.gemini_model)
        mime, _ = mimetypes.guess_type(image_path)
        mime_type = mime or "image/jpeg"
        with open(image_path, "rb") as fh:
            image_b64 = base64.b64encode(fh.read()).decode("ascii")

        prompt = _build_meal_picture_prompt(text)

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent"
        body = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": prompt},
                        {"inlineData": {"mimeType": mime_type, "data": image_b64}},
                    ],
                }
            ],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 800,
                "responseMimeType": "application/json",
            },
        }

        request_kwargs = {
            "params": {"key": settings.gemini_api_key},
            "json": body,
            "timeout": 60,
            "trust_env": False,
        }
        try:
            # First attempt: strict TLS verification with certifi CA bundle.
            response = httpx.post(url, verify=certifi.where(), **request_kwargs)
        except httpx.ConnectError as exc:
            # Some local environments inject custom cert chains that are not in certifi.
            # For local development, retry once without TLS verification.
            if "CERTIFICATE_VERIFY_FAILED" not in str(exc):
                raise
            logger.warning(
                "Gemini TLS verification failed; retrying with verify=False for local development."
            )
            response = httpx.post(url, verify=False, **request_kwargs)
        response.raise_for_status()
        data = response.json()

        raw_text = (
            data.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text", "")
        )
        logger.info("Meal breakdown raw JSON | image=%s", image_path)
        logger.info("LLM JSON response:\n%s", raw_text)
        parsed = _parse_components_json(raw_text)
        logger.info("Parsed %d components from %s", len(parsed), image_path)
        if not parsed:
            raise ValueError("Gemini returned no components")
        return parsed


class OllamaProvider(BaseLLMProvider):
    def interpret_image(self, image_path: str, text: str | None) -> list[MealComponent]:
        logger.info("Using LLM: Ollama (model=%s, base=%s)", settings.ollama_model, settings.ollama_base_url)
        with open(image_path, "rb") as fh:
            image_b64 = base64.b64encode(fh.read()).decode("ascii")

        prompt = _build_meal_picture_prompt(text)
        base_url = settings.ollama_base_url.rstrip("/")

        # Prefer Chat API with format=json (Ollama 0.3+)
        try:
            raw_text = self._call_ollama_chat(base_url, prompt, image_b64)
        except (httpx.HTTPStatusError, httpx.ConnectError) as exc:
            logger.warning("Ollama Chat API failed, falling back to Generate API: %s", exc)
            raw_text = self._call_ollama_generate(base_url, prompt, image_b64)

        logger.info("Meal breakdown raw JSON | image=%s", image_path)
        logger.info("LLM JSON response:\n%s", raw_text)
        parsed = _parse_components_json(raw_text)
        logger.info("Parsed %d components from %s", len(parsed), image_path)
        if parsed:
            return parsed
        raise ValueError("Ollama returned no usable components")

    # JSON schema that forces the model to return a structured components list.
    # Ollama's structured output requires the root type to be "object", not "array".
    # _parse_components_json already handles the {"components": [...]} wrapper.
    _COMPONENT_SCHEMA = {
        "type": "object",
        "required": ["components"],
        "properties": {
            "components": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["component_id", "food_name", "quantity", "unit", "confidence"],
                    "properties": {
                        "component_id": {"type": "string"},
                        "food_name": {"type": "string"},
                        "quantity": {"type": "number"},
                        "unit": {"type": "string"},
                        "confidence": {"type": "number"},
                        "group_label": {"type": ["string", "null"]},
                        "possible_matches": {"type": ["array", "null"], "items": {"type": "string"}},
                        "visual_qualifiers": {"type": ["array", "null"], "items": {"type": "string"}},
                        "estimated_grams": {"type": ["number", "null"]},
                    },
                },
            },
        },
    }

    def _call_ollama_chat(self, base_url: str, prompt: str, image_b64: str) -> str:
        url = f"{base_url}/api/chat"
        body = {
            "model": settings.ollama_model,
            "stream": False,
            "format": self._COMPONENT_SCHEMA,
            "messages": [{"role": "user", "content": prompt, "images": [image_b64]}],
            "options": {"temperature": 0.2},
        }
        response = httpx.post(url, json=body, timeout=httpx.Timeout(45.0, connect=10.0), trust_env=False)
        if response.status_code == 400:
            # Older Ollama versions don't support schema in format; fall back to plain json.
            logger.warning("Ollama schema-constrained format rejected (likely older version); retrying with format='json'")
            body["format"] = "json"
            response = httpx.post(url, json=body, timeout=httpx.Timeout(45.0, connect=10.0), trust_env=False)
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "") or data.get("response", "")

    def _call_ollama_generate(self, base_url: str, prompt: str, image_b64: str) -> str:
        url = f"{base_url}/api/generate"
        body = {
            "model": settings.ollama_model,
            "stream": False,
            "prompt": prompt,
            "images": [image_b64],
            "options": {"temperature": 0.2},
        }
        response = httpx.post(url, json=body, timeout=httpx.Timeout(45.0, connect=10.0), trust_env=False)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "")


def _strip_markdown_json(raw: str) -> str:
    """Remove markdown code blocks (```json ... ``` or ``` ... ```) that LLMs often wrap JSON in."""
    stripped = raw.strip()
    # Match ```json ... ``` or ``` ... ```
    block_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", stripped)
    if block_match:
        return block_match.group(1).strip()
    return stripped


def _parse_components_json(raw: str) -> list[MealComponent]:
    stripped = _strip_markdown_json(raw)
    try:
        obj = json.loads(stripped)
    except json.JSONDecodeError:
        # Fallback: extract first JSON array in the text.
        match = re.search(r"\[[\s\S]*\]", stripped)
        if match:
            obj = json.loads(match.group(0))
        else:
            raise

    # Some local models return a wrapped object instead of a bare array.
    if isinstance(obj, dict):
        if obj.get("food_name") or obj.get("name"):
            obj = [obj]
        else:
            for key in ("components", "items", "foods"):
                maybe_list = obj.get(key)
                if isinstance(maybe_list, list):
                    obj = maybe_list
                    break
    if not isinstance(obj, list):
        raise ValueError("Expected JSON array of components")
    components: list[MealComponent] = []
    for item in obj:
        if not isinstance(item, dict):
            continue
        components.append(
            MealComponent(
                component_id=str(item.get("component_id") or item.get("id") or uuid4().hex[:12]).strip(),
                food_name=str(item.get("food_name") or item.get("name") or "").strip(),
                quantity=_to_float(item.get("quantity") or item.get("qty") or item.get("quality"), default=1.0) or 1.0,
                unit=str(item.get("unit") or "serving").strip(),
                confidence=_confidence_to_float(item.get("confidence")),
                group_label=str(item.get("group_label") or item.get("group") or item.get("dish_group") or "").strip() or None,
                possible_matches=_to_string_list(item.get("possible_matches") or item.get("alternatives")),
                visual_qualifiers=_to_string_list(item.get("visual_qualifiers") or item.get("qualifiers")),
                estimated_grams=_to_float(item.get("estimated_grams"), default=_to_float(item.get("grams"))),
            )
        )
    return [c for c in components if c.food_name]


class OpenAIVisionProvider(BaseLLMProvider):
    """GPT-4 Vision for image interpretation with structured JSON output."""

    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is not configured")

    def interpret_image(self, image_path: str, text: str | None) -> list[MealComponent]:
        logger.info("Using LLM: OpenAI (%s)", settings.openai_model)
        mime, _ = mimetypes.guess_type(image_path)
        mime_type = mime or "image/jpeg"
        with open(image_path, "rb") as fh:
            image_b64 = base64.b64encode(fh.read()).decode("ascii")

        prompt = _build_meal_picture_prompt(text)
        image_url = f"data:{mime_type};base64,{image_b64}"

        url = "https://api.openai.com/v1/chat/completions"
        body = {
            "model": settings.openai_model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                }
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2,
            "max_tokens": 800,
        }
        headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
        response = httpx.post(url, json=body, headers=headers, timeout=60.0, trust_env=False)
        response.raise_for_status()
        data = response.json()
        raw_text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        logger.info("Meal breakdown raw JSON | image=%s", image_path)
        logger.info("LLM JSON response:\n%s", raw_text)
        parsed = _parse_components_json(raw_text)
        logger.info("Parsed %d components from %s", len(parsed), image_path)
        if not parsed:
            raise ValueError("OpenAI returned no components")
        return parsed


def get_llm_provider() -> BaseLLMProvider:
    if settings.llm_provider == "gemini" and settings.gemini_api_key:
        return GeminiProvider()
    if settings.llm_provider == "openai" and settings.openai_api_key:
        return OpenAIVisionProvider()
    if settings.llm_provider == "ollama":
        return OllamaProvider()
    return StubProvider()
