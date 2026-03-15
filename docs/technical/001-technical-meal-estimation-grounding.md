## Metadata

| Field | Value |
| --- | --- |
| **Owner** | Brian |
| **Status** | Draft |
| **LastUpdated** | 2026-02-24 |

<!-- mdformat-toc -->

## Overview

The meal estimation system is intentionally split into two stages:

- **Interpretation**: produce structured components and rough portions from user input (photo + optional text).
- **Grounding**: resolve each component against USDA FoodData Central (FDC) and compute macros/calories deterministically.

This ensures the LLM does not invent numeric totals.

Key code paths:

- `src/app/estimation/estimator.py`: orchestrates interpretation + grounding
- `src/app/integrations/usda.py`: USDA client, candidate selection, and nutrient parsing
- `src/app/llm/providers.py`: interpreter providers (Gemini optional; stub fallback)

## Goals and non-goals

### Goals

- Deterministic macro + calorie computation from USDA nutrient data.
- Prefer stable, complete USDA datasets (Foundation / SR Legacy / Survey) over Branded.
- Debuggability: make it obvious why a specific `fdcId` and scaling were chosen.

### Non-goals

- Perfect portion estimation from a single photo (we start with rough portions and improve iteratively).
- Full agentic tool-use (LLM choosing USDA matches and generating explanations) in MVP.

## Architecture

### Pipeline

1. **Interpretation**
   - If configured, Gemini returns a JSON array of components with `{food_name, quantity, unit}`.
   - Otherwise, the stub fallback uses the provided text (splitting on commas / “and” / “with” / “plus”).
   - For image-only inputs, if first-pass interpretation returns only one non-generic food, a **coverage pass** runs a second prompt to enumerate all distinct foods and merge results.
1. **USDA grounding**
   - Search candidates via `USDAClient.search_foods()`.
   - Rank candidates via `choose_best_candidate()` (dataset preference + token overlap + branded penalty).
   - Fetch details via `USDAClient.get_food_details(fdcId)`.
1. **Nutrition parsing + scaling**
   - Parse macros via USDA nutrient numbers:
     - **kcal**: `208`
     - **protein (g)**: `203`
     - **carbs (g)**: `205`
     - **fat (g)**: `204`
   - If energy is missing, compute calories using Atwater factors: (4P + 4C + 9F).
   - Convert quantity/unit to grams when possible; otherwise default to 100g per component.

## Interfaces

| Interface | Purpose | Owner | Notes |
| --- | --- | --- | --- |
| `POST /meals/` | Create a meal entry (text and/or image) | Backend API | Image estimates are async; text-only can be grounded synchronously |
| USDA `POST /foods/search` | Find candidate foods for a component query | `USDAClient` | Prefers non-branded datasets first |
| USDA `GET /food/{fdcId}` | Fetch nutrient details for the chosen candidate | `USDAClient` | Nutrients parsed by nutrient number |

## Data model

- Each estimate component stores a `usda_fdc_id` so you can trace “why these numbers”.
- Estimates are stored as JSON payloads on the meal estimate record.

## Operational considerations

### Debug logging

Set `ESTIMATION_DEBUG=true` to log:

- interpreted components (`food_name`, `quantity`, `unit`)
- top USDA candidates (description, `fdcId`, dataType, score)
- chosen candidate
- gram conversion and scaling applied

Fallback explanations can include a coverage note, e.g. “Coverage pass was applied to improve multi-item detection.”

### Configuration

Key environment variables:

- `USDA_API_KEY`: required for grounding
- `LLM_PROVIDER`: set to `gemini` to enable Gemini interpretation when a key is present
- `GEMINI_API_KEY`: enables Gemini provider for photo interpretation
- `GEMINI_MODEL`: optional model override (default set in backend settings)
- `ESTIMATION_DEBUG`: enables verbose estimator logs

## Security and privacy

- Meal photos are stored on the local filesystem under `UPLOADS_DIR`.
- API keys are loaded from `.env` and must not be committed.
- If Gemini is enabled, photos are transmitted to the Gemini API for interpretation.

## Open questions

- Should we persist the “top candidates” list per component in the stored estimate payload for UI-visible debugging?
- Should we add caching for USDA search/details to reduce repeated network calls during retries?
- Which portion/unit heuristics should be supported first beyond grams/oz/lb/kg/serving?
