# API contracts plan (MVP)

## Metadata

| Field | Value |
| --- | --- |
| **Owner** | Brian |
| **Status** | Pending |
| **LastUpdated** | 2026-01-28 |

## Goal

This plan defines the initial API surface area required to support the skateboard milestones. The API is intentionally small, optimized for single-user local use, and structured so it can later expand to multi-user auth without breaking core resource semantics.

## Principles

- **Create-first**: `POST /meals` should always succeed if persistence succeeds, even if estimation cannot run.
- **Provenance**: meal detail must expose both estimate and effective (post-edit) values.
- **Deterministic nutrition math**: macros/calories should be computed from USDA data, not invented by the LLM.

## Endpoints (MVP)

| Area | Method | Path | Purpose |
| --- | --- | --- | --- |
| Health | GET | `/healthz` | basic health |
| Profile | GET | `/profile` | fetch profile |
| Profile | PUT | `/profile` | upsert profile |
| Goals | GET | `/goals/active` | fetch active goal plan |
| Goals | PUT | `/goals/active` | set/replace active goal plan |
| Meals | GET | `/meals?date=YYYY-MM-DD` | list meals for journal day |
| Meals | POST | `/meals` | create meal (image+text) |
| Meals | GET | `/meals/{meal_id}` | meal detail (estimate + effective) |
| Meals | POST | `/meals/{meal_id}/retry-estimate` | trigger re-estimation |
| Meals | POST | `/meals/{meal_id}/revisions` | create an edit revision |
| Workouts | GET | `/workouts?date=YYYY-MM-DD` | list workouts |
| Workouts | POST | `/workouts` | create workout |
| Totals | GET | `/totals/daily?date=YYYY-MM-DD` | daily totals vs targets |
| Trends | GET | `/trends/weekly?weekStart=YYYY-MM-DD` | weekly averages, macro split |

## Request/response shapes (conceptual)

### Meal create request

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `image` | multipart file | no (but recommended) | stored in uploads |
| `text` | string | no | short note e.g. “chicken salad” |
| `timestamp` | ISO datetime | no | defaults now |
| `mealLabel` | enum | no | breakfast/lunch/dinner/snack |

### Meal response (journal list)

| Field | Type | Notes |
| --- | --- | --- |
| `id` | string/int | stable id |
| `timestamp` | ISO datetime | |
| `status` | `needs_estimate|estimating|estimated|edited` | |
| `title` | string | derived from estimate or text |
| `thumbUrl` | string | served by API |
| `effectiveTotals` | object | calories + macros used for totals |
| `confidenceTier` | `high|medium|low` | null if none |

### Meal detail response

| Field | Type | Notes |
| --- | --- | --- |
| `estimate` | object | original agent estimate payload |
| `effective` | object | estimate with edits applied |
| `revisions` | array | list of revisions (latest first) |

## Error model

| Status | Meaning | Example |
| --- | --- | --- |
| 400 | validation error | invalid date |
| 404 | resource not found | unknown meal id |
| 409 | conflicting state | edit submitted while meal deleted |
| 500 | unexpected error | internal failure |

## Open questions

- Should IDs be integer PKs (simple) or UUIDs (future-proof for sync/multi-user)?

