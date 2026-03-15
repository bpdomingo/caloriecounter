from __future__ import annotations

import re
from typing import Any

import httpx

from src.app.core.config import settings


_PREFERRED_DATA_TYPES: tuple[str, ...] = (
    "Foundation",
    "SR Legacy",
    "Survey (FNDDS)",
    "Branded",
    "Experimental",
)

_CORE_DATA_TYPES: tuple[str, ...] = (
    "Foundation",
    "SR Legacy",
    "Survey (FNDDS)",
)

_FALLBACK_DATA_TYPES: tuple[str, ...] = _PREFERRED_DATA_TYPES


def _tokenize_query(query: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", query.lower())
    return [token for token in tokens if len(token) >= 3]


def choose_best_candidate(query: str, candidates: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not candidates:
        return None

    tokens = _tokenize_query(query)
    type_rank = {name: idx for idx, name in enumerate(_PREFERRED_DATA_TYPES)}

    def score(candidate: dict[str, Any]) -> tuple[int, int, float, int]:
        data_type = str(candidate.get("dataType") or "")
        dtype_score = type_rank.get(data_type, len(_PREFERRED_DATA_TYPES) + 1)

        desc = str(candidate.get("description") or "").lower()
        token_matches = sum(1 for token in tokens if token in desc)
        token_score = -token_matches

        brand_penalty = 1.0 if candidate.get("brandOwner") else 0.0

        api_score = candidate.get("score")
        api_score_norm = int(-(api_score if isinstance(api_score, (int, float)) else 0))
        return (dtype_score, token_score, brand_penalty, api_score_norm)

    return sorted(candidates, key=score)[0]


class USDAClient:
    def __init__(self) -> None:
        if not settings.usda_api_key:
            raise ValueError("USDA_API_KEY is not configured")
        self._api_key = settings.usda_api_key
        self._base_url = "https://api.nal.usda.gov/fdc/v1"

    def search_foods(
        self,
        query: str,
        page_size: int = 25,
        data_types: tuple[str, ...] | None = _CORE_DATA_TYPES,
    ) -> list[dict[str, Any]]:
        payload: dict[str, Any] = {"query": query, "pageSize": page_size}
        if data_types:
            payload["dataType"] = list(data_types)
        response = httpx.post(
            f"{self._base_url}/foods/search",
            params={"api_key": self._api_key},
            json=payload,
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        return data.get("foods", [])

    def get_food_details(self, fdc_id: str | int) -> dict[str, Any]:
        response = httpx.get(
            f"{self._base_url}/food/{fdc_id}",
            params={"api_key": self._api_key},
            timeout=20,
        )
        response.raise_for_status()
        return response.json()


def extract_nutrients(food_details: dict[str, Any]) -> dict[str, float]:
    by_number: dict[str, dict[str, Any]] = {}
    for entry in food_details.get("foodNutrients", []) or []:
        nutrient = entry.get("nutrient") or {}
        number = nutrient.get("number")
        if number:
            by_number[str(number)] = entry

    def amount_for(number: str) -> float | None:
        entry = by_number.get(number)
        if not entry:
            return None
        try:
            return float(entry.get("amount", 0.0))
        except (TypeError, ValueError):
            return None

    # Prefer canonical nutrient numbers from FDC.
    # - Energy (kcal): 208
    # - Protein (g): 203
    # - Total lipid (fat) (g): 204
    # - Carbohydrate, by difference (g): 205
    calories = amount_for("208")
    protein = amount_for("203")
    fat = amount_for("204")
    carbs = amount_for("205")

    # Fallback: if kcal missing but kJ present (268), convert.
    if calories is None:
        kj = amount_for("268")
        if kj is not None:
            calories = kj / 4.184

    protein_val = float(protein or 0.0)
    carbs_val = float(carbs or 0.0)
    fat_val = float(fat or 0.0)
    calories_val = float(calories or 0.0)
    if calories_val == 0.0 and (protein_val or carbs_val or fat_val):
        calories_val = protein_val * 4 + carbs_val * 4 + fat_val * 9

    return {
        "calories": calories_val,
        "protein": protein_val,
        "carbs": carbs_val,
        "fat": fat_val,
    }


def resolve_serving_grams(food_details: dict[str, Any]) -> float | None:
    serving = food_details.get("servingSize")
    unit = food_details.get("servingSizeUnit")
    if serving is None or unit is None:
        return None
    if str(unit).lower() in {"g", "gram", "grams"}:
        return float(serving)
    return None
