## Metadata

| Field | Value |
| --- | --- |
| **Owner** | Brian |
| **Status** | InReview |
| **LastUpdated** | 2026-02-24 |

<!-- mdformat-toc -->

## Goal

Deliver an image-first meal estimation pipeline that converts a meal photo (+ optional short text) into a structured estimate grounded in USDA FoodData Central (FDC). The LLM proposes components and rough portions; nutrition totals are computed deterministically from USDA data.

## Constraints and decisions

| Topic | Decision | Rationale |
| --- | --- | --- |
| Canonical nutrition | USDA FDC | Deterministic macro/calorie source |
| LLM numeric output | Disallowed | Prevent hallucinated totals; LLM proposes components only |
| USDA search strategy | Prefer non-branded datasets first | Branded items frequently omit macros or encode unusual serving measures |
| Energy parsing | Prefer kcal nutrient number `208` | Avoid accidental kJ (`268`) selection and other schema variants |
| Debugging | Toggleable estimator logs via `ESTIMATION_DEBUG` | Fast local iteration when estimates look wrong |
| UX | Create-first, estimate-later | Logging never blocked by estimation failures |

## Skateboard approach

Build vertically, keeping each slice useful and debuggable.

- **Slice 1 (text-only grounding)**: Split a multi-item text description into components and ground each via USDA.
- **Slice 2 (debug visibility)**: Log interpreted components, USDA candidates, chosen `fdcId`, and gram scaling.
- **Slice 3 (image interpretation)**: If configured, use Gemini to propose components from the photo; otherwise fall back to text-based interpretation.
- **Slice 4 (portion improvements)**: Improve unit conversion, serving-size handling, and heuristics for common foods.

## Milestones

| Milestone | Outcome | Status |
| --- | --- | --- |
| M0 — deterministic grounding | USDA-backed components + totals | Done |
| M1 — safer USDA parsing and matching | Correct kcal parsing, better dataset preference, candidate ranking | Done |
| M2 — debuggable estimation | Toggleable logs that explain “why these numbers” | Done |
| M3 — image component interpretation | Gemini-backed image interpreter (optional) | Implemented behind `GEMINI_API_KEY` |
| M3.1 — multi-item coverage pass | Second interpretation pass when image-only first pass is too sparse | Implemented |
| M4 — fully agentic selection | LLM-assisted `choose_usda_match` and explanation/confidence | Planned |

### Milestone details

**M1 — safer USDA parsing and matching**

- Acceptance criteria:
  - [x] Prefer USDA non-branded datasets (Foundation / SR Legacy / Survey) for search.
  - [x] Rank USDA candidates and avoid blindly picking the first result.
  - [x] Parse macros via nutrient numbers: kcal `208`, protein `203`, carbs `205`, fat `204`.
  - [x] If energy is missing, compute calories from macros ((4P + 4C + 9F)).

**M2 — debuggable estimation**

- Acceptance criteria:
  - [x] `ESTIMATION_DEBUG=true` logs:
    - interpreted components (food name, quantity, unit)
    - top USDA candidates with `{description, fdcId, dataType, brandOwner, score}`
    - chosen candidate
    - gram conversion + scale applied

**M3 — image component interpretation**

- Acceptance criteria:
  - [x] If `LLM_PROVIDER=gemini` and `GEMINI_API_KEY` is set, interpret meal photos into a JSON array of components.
  - [x] If not configured, fall back to a stub interpreter (text splitting) so the app still works locally.

**M3.1 — multi-item coverage pass**

- Acceptance criteria:
  - [x] For image-only uploads, if first-pass interpretation returns only one non-generic component, run a second “list all distinct foods” pass.
  - [x] Merge first-pass + second-pass components and continue grounding when coverage improves.

## High-level pipeline (current)

| Stage | Output | Notes |
| --- | --- | --- |
| Interpret | components + rough portions | Gemini (optional) or stub fallback |
| Ground | USDA match + macros | deterministic math from USDA nutrient data |

## Tools used by the estimator (current)

| Tool | Implementation | Notes |
| --- | --- | --- |
| USDA search | `USDAClient.search_foods()` | searches core datasets first; falls back to unfiltered search |
| USDA details | `USDAClient.get_food_details()` | used to extract macros + compute totals |
| Candidate selection | `choose_best_candidate()` | heuristics based on dataset type, token overlap, and branded penalty |
| Unit conversion | `_quantity_to_grams()` | best-effort conversion; falls back to 100g when unknown |
| Macro math | `sum_totals()` | sums grounded component macros |

## Failure handling (non-blocking)

| Failure | What we store | What user sees |
| --- | --- | --- |
| LLM interpreter error | estimation error + status `needs_estimate` | “Needs estimate” with retry |
| USDA error | estimation error + status `needs_estimate` | “Needs estimate” with retry |
| Missing/misaligned nutrients | fallback parsing/calories | estimate still produced, flagged via logs when debugging |

## Test strategy

- **Golden tests**: fixed “component interpretation” outputs to test grounding + math.
- **USDA fixtures**: sample responses for Foundation/SR Legacy/Survey/Branded to validate parsing and normalization.
- **Unit conversion tests**: grams/oz/lb/kg/serving conversions and fallbacks.

## Risks and mitigations

| Risk | Why it matters | Mitigation |
| --- | --- | --- |
| Branded foods missing macros | produces near-zero protein/carbs/fat | prefer core datasets; only fall back if needed |
| Energy unit mismatch (kJ vs kcal) | calories can be ~4.184× off | parse energy by nutrient number `208` (kcal) |
| Portion unit ambiguity | “plate”, “piece”, “bowl” cause under/over counts | convert known units; fall back to 100g; improve heuristics over time |
| API limits/outages | estimation becomes flaky | retries + non-blocking UX; allow manual edits |

## Open questions

- For trust and debugging, the UI should expose what was interpreted and how each component was grounded. See plan [006 (Frontend UI)](./006-plan-frontend-ui.md) user story **US-006-B: Meal breakdown visibility**.
- Should we persist USDA candidate lists in the estimate payload for easier UI-side debugging?
- Should we persist and expose interpreted components (pre-USDA) separately so the UI can show "Interpreted as: X, Y, Z" before grounding?
- Should we add a small cache layer for USDA searches/details (per session) to reduce latency?
- What portion heuristics should we support first (e.g., “chicken thigh”, “cup mashed potatoes”)?
