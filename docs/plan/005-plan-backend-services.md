# Backend services plan (FastAPI + SQLAlchemy + Alembic)

## Metadata

| Field | Value |
| --- | --- |
| **Owner** | Brian |
| **Status** | Pending |
| **LastUpdated** | 2026-01-28 |

## Goal

This plan describes how the Python backend in `src/app/` will be structured to support meal capture, agentic estimation, edits with provenance, daily totals, and trends. The backend should remain simple for local single-user use, while keeping boundaries clean so Postgres migration and multi-user auth can be added later without a rewrite.

## Constraints and decisions

| Topic | Decision | Rationale |
| --- | --- | --- |
| Framework | FastAPI | Typed APIs + great local DX |
| ORM | SQLAlchemy + Alembic | Migration-ready for Postgres |
| DB | SQLite first | Low friction for local |
| Images | Filesystem storage | Avoid BLOB bloat in SQLite |
| Estimation | async job + tool-using agent | meal created immediately; estimate computed after |

## Service boundaries (within `src/app/`)

The intent is to separate “web concerns” (request/response, auth later) from domain logic (meal estimation, totals) so the system is testable without HTTP.

| Module | Responsibilities |
| --- | --- |
| `api/` | FastAPI routers, request/response models, error mapping |
| `db/` | SQLAlchemy engine/session, models, migrations |
| `services/` | domain services (meals, goals, totals, trends) |
| `estimation/` | estimator agent orchestration + job runner |
| `integrations/` | external API clients (USDA, Gemini) |
| `llm/` | provider abstraction (Gemini vs Ollama) |

## Key backend workflows

### Onboarding + goals

The backend should store one `UserProfile` row and one active `GoalPlan` (or allow history while keeping one active). Recommendation is a deterministic formula so it’s explainable and testable, and the UI can always override.

### Meal capture (create-first, estimate-later)

Meal creation must succeed even when estimation fails. The API should persist the meal record and image reference first, then enqueue an estimation job. The job writes an estimate payload and updates meal status to `estimated`.

### Edit flow with provenance

Edits should create a `MealRevision` record with either:
- a full snapshot of the edited state, or
- a delta patch referencing the prior effective state.

For SQLite simplicity, the “effective” view can be computed as: latest revision (if any) else estimate. The meal detail API should return both estimate and effective values to support the UI’s “Estimated vs Edited” display.

### Totals and trends

Daily totals and weekly aggregates should be derived via SQL queries over effective values. Even if effective values are stored as JSON, we can maintain a small denormalized table for totals if query performance becomes an issue later; for MVP, compute on demand.

## Background job approach (local)

Because this is local single-user, the background execution can be pragmatic:

| Option | Description | Tradeoff |
| --- | --- | --- |
| In-process task queue | spawn an async task after request | simplest, but tied to server process |
| Lightweight worker thread | a single worker thread consumes a queue | stable for local |
| External queue (RQ/Celery) | separate worker + redis | overkill for local |

This plan assumes a lightweight in-process worker. If you later deploy multi-instance, switch to a real queue with minimal refactor because the estimation pipeline is already encapsulated.

## Error handling strategy

| Failure | Backend behavior | User-visible behavior |
| --- | --- | --- |
| USDA unavailable | mark estimate failed; keep meal | meal stays `needs-estimate`, user can edit manually |
| LLM provider error | record error + retry policy | show “couldn’t estimate yet” with retry button |
| Invalid LLM output | schema validation fails; retry with repair prompt | same as above |

## Python unit tests (`src/tests/`)

Unit tests should focus on deterministic behavior and boundary correctness:

- **Nutrition math**: portion scaling, conversions, totals consistency.
- **USDA client**: response parsing, caching logic (mock HTTP).
- **Estimator agent**: tool-call sequencing and schema validation (mock LLM).
- **Totals**: daily/weekly aggregation correctness with representative fixtures.

## Open questions

- Do you want estimation to be synchronous for MVP (request blocks) or always async with `needs-estimate` state? The spec leans async-friendly but doesn’t require it.

