from __future__ import annotations

import logging
import os
import re
from typing import Any

import httpx

from src.app.core.config import settings
from src.app.integrations.usda import USDAClient, choose_best_candidate, extract_nutrients, resolve_serving_grams
from src.app.llm.providers import OllamaProvider, OpenAIVisionProvider, StubProvider, get_llm_provider
from src.app.schemas.models import MealComponent, MealEstimatePayload
from src.app.services.nutrition import sum_totals


logger = logging.getLogger(__name__)


def _split_food_text(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text.strip())
    if not cleaned:
        return []
    parts = re.split(r",| and | with | plus ", cleaned, flags=re.IGNORECASE)
    return [part.strip(" .").strip() for part in parts if part.strip(" .").strip()]


def _split_list_like_food_name(food_name: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", food_name.strip())
    if not cleaned:
        return []

    # Conservative split for model outputs that collapse many foods into one string.
    # Prefer comma/semicolon delimiters to avoid over-splitting dish names like "mac and cheese".
    parts = re.split(r",|;", cleaned)
    normalized = [part.strip(" .").strip() for part in parts if part.strip(" .").strip()]
    if len(normalized) > 1:
        return normalized
    return [cleaned]


def _expand_list_like_components(components: list[MealComponent]) -> tuple[list[MealComponent], bool]:
    expanded: list[MealComponent] = []
    did_expand = False

    for component in components:
        names = _split_list_like_food_name(component.food_name)
        if len(names) <= 1:
            expanded.append(component)
            continue

        did_expand = True
        for name in names:
            expanded.append(
                MealComponent(
                    food_name=name,
                    quantity=1.0,
                    unit="serving",
                    confidence=component.confidence,
                    group_label=component.group_label,
                    possible_matches=component.possible_matches,
                    visual_qualifiers=component.visual_qualifiers,
                )
            )

    return expanded, did_expand


def _sanitize_interpreted_components(components: list[MealComponent]) -> list[MealComponent]:
    sanitized: list[MealComponent] = []
    dedupe_index: dict[tuple[str, str], int] = {}

    for component in components:
        food_name = (component.food_name or "").strip()
        if not food_name:
            continue

        unit = (component.unit or "serving").strip().lower() or "serving"
        quantity = float(component.quantity or 1.0)
        if quantity <= 0:
            quantity = 1.0

        # Vision models often emit unrealistic tiny grams (e.g. 1-5g for full dishes).
        # Default these to a safer coarse serving estimate.
        if unit in {"g", "gram", "grams"} and quantity < 20:
            unit = "serving"
            quantity = 1.0

        normalized = MealComponent(
            component_id=component.component_id,
            food_name=food_name,
            quantity=quantity,
            unit=unit,
            confidence=component.confidence,
            group_label=component.group_label,
            possible_matches=component.possible_matches,
            visual_qualifiers=component.visual_qualifiers,
            estimated_grams=component.estimated_grams,
        )
        key = (food_name.lower(), unit)

        # Collapse duplicate components by keeping the larger quantity.
        existing_idx = dedupe_index.get(key)
        if existing_idx is None:
            dedupe_index[key] = len(sanitized)
            sanitized.append(normalized)
        else:
            if quantity > sanitized[existing_idx].quantity:
                sanitized[existing_idx] = normalized

    return sanitized if sanitized else [MealComponent(food_name="Meal from photo", quantity=1.0, unit="serving")]


def _non_generic_component_count(components: list[MealComponent]) -> int:
    return sum(1 for c in components if c.food_name.strip().lower() != "meal from photo")


def _normalize_phrase(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def _prefer_text_components_when_interpretation_sparse(
    interpreted: list[MealComponent], text: str | None
) -> tuple[list[MealComponent], bool]:
    if not text:
        return interpreted, False

    text_names = _split_food_text(text)
    if len(text_names) < 2:
        return interpreted, False

    sanitized = _sanitize_interpreted_components(interpreted)
    non_generic = _non_generic_component_count(sanitized)
    single_name = sanitized[0].food_name if len(sanitized) == 1 else ""
    text_norm = _normalize_phrase(text)
    single_norm = _normalize_phrase(single_name)
    looks_like_echo = bool(single_norm) and (single_norm == text_norm or text_norm in single_norm or single_norm in text_norm)

    if non_generic <= 1 or looks_like_echo:
        text_components = [MealComponent(food_name=name, quantity=1.0, unit="serving") for name in text_names]
        return text_components, True

    return interpreted, False


def _interpret_with_coverage_pass(
    provider: Any, image_path: str, text: str | None
) -> tuple[list[MealComponent], bool]:
    components = provider.interpret_image(image_path, text)
    used_coverage = False

    if settings.estimation_debug:
        logger.info(
            "LLM first-pass: %d component(s) — %s",
            len(components),
            [(c.food_name, c.quantity, c.unit) for c in components],
        )

    # Coverage pass: for image-only inputs, if only one non-generic component is detected,
    # ask the model again to enumerate all distinct foods visible.
    if text is None and _non_generic_component_count(_sanitize_interpreted_components(components)) <= 1:
        coverage_prompt = (
            "List all distinct foods visible in the image. "
            "If there are multiple foods, include each as a separate component. "
            "Return JSON array with food_name, quantity, unit."
        )
        try:
            coverage_components = provider.interpret_image(image_path, coverage_prompt)
            if settings.estimation_debug:
                logger.info(
                    "LLM coverage-pass: %d component(s) — %s",
                    len(coverage_components),
                    [(c.food_name, c.quantity, c.unit) for c in coverage_components],
                )
            merged = _sanitize_interpreted_components(components + coverage_components)
            if _non_generic_component_count(merged) > _non_generic_component_count(
                _sanitize_interpreted_components(components)
            ):
                components = merged
                used_coverage = True
        except Exception as exc:
            logger.warning("Coverage pass failed; continuing with first-pass interpretation: %s", exc)

    return components, used_coverage


def _quantity_to_grams(quantity: float, unit: str, serving_grams: float | None) -> float | None:
    normalized = unit.strip().lower()
    if normalized in {"g", "gram", "grams"}:
        return quantity
    if normalized in {"kg", "kilogram", "kilograms"}:
        return quantity * 1000
    if normalized in {"oz", "ounce", "ounces"}:
        return quantity * 28.3495
    if normalized in {"lb", "lbs", "pound", "pounds"}:
        return quantity * 453.592
    if normalized in {"serving", "servings"} and serving_grams:
        return quantity * serving_grams
    return None


def _build_component_from_usda(component: MealComponent, food_details: dict[str, Any]) -> MealComponent:
    nutrients = extract_nutrients(food_details)
    serving_grams = resolve_serving_grams(food_details)
    grams = _quantity_to_grams(component.quantity, component.unit, serving_grams)
    if grams is None:
        if settings.estimation_debug:
            logger.info(
                "Estimation: unit not convertible; defaulting grams=100. unit=%s quantity=%s serving_grams=%s food=%s fdcId=%s",
                component.unit,
                component.quantity,
                serving_grams,
                component.food_name,
                food_details.get("fdcId"),
            )
        grams = 100.0
    scale = grams / 100.0
    if settings.estimation_debug:
        logger.info(
            "Estimation: scaling nutrients grams=%s scale=%s serving_grams=%s food=%s fdcId=%s",
            grams,
            scale,
            serving_grams,
            component.food_name,
            food_details.get("fdcId"),
        )
    return MealComponent(
        component_id=component.component_id,
        food_name=component.food_name,
        quantity=component.quantity,
        unit=component.unit,
        confidence=component.confidence,
        group_label=component.group_label,
        possible_matches=component.possible_matches,
        visual_qualifiers=component.visual_qualifiers,
        estimated_grams=grams,
        calories=nutrients["calories"] * scale,
        protein=nutrients["protein"] * scale,
        carbs=nutrients["carbs"] * scale,
        fat=nutrients["fat"] * scale,
        usda_fdc_id=str(food_details.get("fdcId")) if food_details.get("fdcId") else None,
    )


def estimate_from_components(
    components: list[MealComponent], explanation: str = "Estimated using USDA nutrition data from interpreted components."
) -> MealEstimatePayload:
    components = _sanitize_interpreted_components(components)
    client = USDAClient()
    resolved: list[MealComponent] = []
    for component in components:
        if settings.estimation_debug:
            logger.info(
                "Estimation: component from interpretation food_name=%s quantity=%s unit=%s",
                component.food_name,
                component.quantity,
                component.unit,
            )
        try:
            results = client.search_foods(component.food_name, page_size=25)
            if not results:
                # Fall back to an unfiltered search (can return Branded items).
                results = client.search_foods(component.food_name, page_size=25, data_types=None)
            if not results:
                raise ValueError(f"No USDA matches for {component.food_name}")
            chosen = choose_best_candidate(component.food_name, results) or results[0]
            if settings.estimation_debug:
                preview = [
                    {
                        "description": candidate.get("description"),
                        "fdcId": candidate.get("fdcId"),
                        "dataType": candidate.get("dataType"),
                        "brandOwner": candidate.get("brandOwner"),
                        "score": candidate.get("score"),
                    }
                    for candidate in results[:5]
                ]
                logger.info(
                    "Estimation: USDA candidates query=%s top5=%s chosen=%s",
                    component.food_name,
                    preview,
                    {
                        "description": chosen.get("description"),
                        "fdcId": chosen.get("fdcId"),
                        "dataType": chosen.get("dataType"),
                        "brandOwner": chosen.get("brandOwner"),
                        "score": chosen.get("score"),
                    },
                )
            details = client.get_food_details(chosen.get("fdcId"))
            resolved.append(_build_component_from_usda(component, details))
        except (httpx.HTTPError, ValueError) as exc:
            logger.warning("USDA grounding failed for component '%s': %s", component.food_name, exc)
            # Keep the interpreted component so meal estimation still completes.
            resolved.append(
                MealComponent(
                    component_id=component.component_id,
                    food_name=component.food_name,
                    quantity=component.quantity,
                    unit=component.unit,
                    confidence=component.confidence,
                    group_label=component.group_label,
                    possible_matches=component.possible_matches,
                    visual_qualifiers=component.visual_qualifiers,
                    estimated_grams=component.estimated_grams,
                    calories=0.0,
                    protein=0.0,
                    carbs=0.0,
                    fat=0.0,
                    usda_fdc_id=None,
                )
            )
    totals = sum_totals(resolved)
    return MealEstimatePayload(
        confidence="medium",
        explanation=explanation,
        components=resolved,
        totals=totals,
    )


def estimate_from_text(text: str) -> MealEstimatePayload:
    names = _split_food_text(text)
    if not names:
        raise ValueError("Text estimate requires non-empty text")
    components = [MealComponent(food_name=name, quantity=1.0, unit="serving") for name in names]
    return estimate_from_components(components)


def estimate_from_image(image_path: str, text: str | None) -> MealEstimatePayload:
    provider = get_llm_provider()
    full_path = image_path
    if not os.path.isabs(full_path):
        full_path = os.path.join(settings.uploads_dir, image_path)
    explanation = "Estimated using USDA nutrition data from image/text interpretation."
    if settings.llm_provider == "gemini" and not settings.gemini_api_key:
        explanation = (
            "Fallback estimate: GEMINI_API_KEY is missing, so image interpretation used a stub. "
            "Add GEMINI_API_KEY for real photo-based component detection."
        )
        logger.warning("Gemini provider configured but GEMINI_API_KEY is missing; using fallback image interpretation.")
        components = StubProvider().interpret_image(full_path, text)
        return estimate_from_components(components, explanation=explanation)

    try:
        components, used_coverage = _interpret_with_coverage_pass(provider, full_path, text)
        if used_coverage:
            explanation += " Coverage pass was applied to improve multi-item detection."
        components, used_text_fallback = _prefer_text_components_when_interpretation_sparse(components, text)
        if used_text_fallback:
            explanation += " Interpreted image was generic, so text components were used for USDA grounding."
        components, used_list_split = _expand_list_like_components(components)
        if used_list_split:
            explanation += " Combined list-like component names were split into distinct foods for grounding."
    except Exception as exc:
        logger.warning("Primary image interpretation failed; trying fallback providers: %s", exc)
        # Hybrid fallback: Gemini -> OpenAI -> Ollama -> Stub (or Ollama -> OpenAI -> Stub)
        if settings.llm_provider == "gemini":
            # Try OpenAI first if configured, then Ollama
            if settings.openai_api_key:
                try:
                    components, used_coverage = _interpret_with_coverage_pass(OpenAIVisionProvider(), full_path, text)
                    explanation = (
                        "Fallback estimate: Gemini was unavailable, so GPT-4 Vision was used."
                    )
                    if used_coverage:
                        explanation += " Coverage pass was applied."
                    components, used_text_fallback = _prefer_text_components_when_interpretation_sparse(components, text)
                    if used_text_fallback:
                        explanation += " Interpreted image was generic, so text components were used."
                    components, used_list_split = _expand_list_like_components(components)
                    if used_list_split:
                        explanation += " Combined list-like component names were split."
                    return estimate_from_components(components, explanation=explanation)
                except Exception as openai_exc:
                    logger.warning("OpenAI fallback after Gemini failure: %s", openai_exc)
            try:
                components, used_coverage = _interpret_with_coverage_pass(OllamaProvider(), full_path, text)
                explanation = (
                    "Fallback estimate: Gemini interpretation was unavailable, so Ollama local interpretation was used."
                )
                if used_coverage:
                    explanation += " Coverage pass was applied to improve multi-item detection."
                components, used_text_fallback = _prefer_text_components_when_interpretation_sparse(components, text)
                if used_text_fallback:
                    explanation += " Interpreted image was generic, so text components were used for USDA grounding."
                components, used_list_split = _expand_list_like_components(components)
                if used_list_split:
                    explanation += " Combined list-like component names were split into distinct foods for grounding."
                return estimate_from_components(components, explanation=explanation)
            except Exception as ollama_exc:
                logger.warning("Ollama fallback after Gemini failure also failed: %s", ollama_exc)
                components = StubProvider().interpret_image(full_path, text)
                explanation = (
                    "Fallback estimate: Gemini and Ollama interpretation were unavailable "
                    "(for example rate-limited/network issue), so a stub interpretation was used."
                )
        elif settings.llm_provider == "ollama":
            if settings.openai_api_key:
                try:
                    components, used_coverage = _interpret_with_coverage_pass(OpenAIVisionProvider(), full_path, text)
                    explanation = (
                        "Fallback estimate: Ollama was unavailable, so GPT-4 Vision was used."
                    )
                    if used_coverage:
                        explanation += " Coverage pass was applied."
                    components, used_text_fallback = _prefer_text_components_when_interpretation_sparse(components, text)
                    if used_text_fallback:
                        explanation += " Interpreted image was generic, so text components were used."
                    components, used_list_split = _expand_list_like_components(components)
                    if used_list_split:
                        explanation += " Combined list-like component names were split."
                    return estimate_from_components(components, explanation=explanation)
                except Exception as openai_exc:
                    logger.warning("OpenAI fallback after Ollama failure: %s", openai_exc)
            components = StubProvider().interpret_image(full_path, text)
            explanation = (
                "Fallback estimate: Ollama interpretation was unavailable, so a stub interpretation was used."
            )
        elif settings.llm_provider == "openai":
            components = StubProvider().interpret_image(full_path, text)
            explanation = (
                "Fallback estimate: OpenAI interpretation was unavailable (missing OPENAI_API_KEY?), "
                "so a stub interpretation was used."
            )
        else:
            components = StubProvider().interpret_image(full_path, text)
            explanation = (
                "Fallback estimate: configured image interpretation was unavailable, "
                "so a stub interpretation was used."
            )
    return estimate_from_components(components, explanation=explanation)
