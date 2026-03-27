# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

An AI-powered meal logging app. Users photograph meals, and the backend uses a vision LLM + USDA nutrition database to estimate calories and macros. The frontend is a React SPA; the backend is FastAPI + PostgreSQL.

## Commands

All common tasks go through `make`. These are the most important ones:

```bash
# Setup
make install           # Install Python deps with UV
make db-up             # Start PostgreSQL Docker container (port 5433)
make db-migrate        # Run Alembic migrations

# Development
make dev               # Backend on :8000 (kills existing process first)
make dev-ui            # Frontend on :5173 (kills existing process first)
make dev-all           # Both in parallel

# Database
make db-create-migration NAME="short description"  # Generate new migration
make db-reset          # Drop and recreate the entire database
make db-rollback       # Revert last migration

# Code quality
make format            # ruff format
make lint              # ruff check
make typecheck         # mypy

# Testing
make test              # All tests
make test-unit         # Unit tests only
make test-integration  # Integration tests (requires db-up)

make kill              # Kill processes on ports 8000 and 5173
```

## Architecture

### Request Flow

```
React UI (port 5173)
  → FastAPI (port 8000)
    → PostgreSQL (port 5433, Docker)
    → LLM provider (Gemini / Ollama / OpenAI / Stub)
    → USDA FoodData Central API
```

### Backend (`src/app/`)

- **`main.py`** — FastAPI app entry, mounts router, serves static uploads from `/uploads`
- **`core/config.py`** — Pydantic Settings; all config comes from `.env`
- **`api/router.py`** — Composes sub-routers from `api/routes/`
- **`db/models.py`** — SQLAlchemy ORM: `UserProfile`, `GoalPlan`, `MealEntry`, `MealEstimate`, `MealRevision`, `WorkoutEntry`
- **`schemas/models.py`** — Pydantic request/response models (separate from ORM)
- **`estimation/estimator.py`** — Two-stage pipeline: LLM interpretation → USDA grounding
- **`llm/providers.py`** — Provider abstraction (`BaseLLMProvider`). Graceful fallback chain: Gemini → OpenAI → Ollama → Stub
- **`integrations/usda.py`** — USDA FoodData Central client with unit conversion (g, oz, cups, tbsp, servings)

### Estimation Pipeline

Meal estimates run two stages:

1. **Interpretation**: LLM vision model reads the image + optional text → structured JSON array of food components (food name, quantity, unit, confidence). The prompt schema lives in `src/app/llm/schemas/meal_picture_breakdown.json`.
2. **Grounding**: Each component is looked up in USDA, nutrients are scaled to actual portion weight, producing a `MealEstimatePayload` with calorie/macro totals, per-component breakdown, and a confidence score.

Meals are saved with `status="needs_estimate"` and estimation happens after creation. Users can retry estimation or manually edit via revisions. A `MealRevision` overrides the estimate for totals/trends calculations.

### Frontend (`src/ui/`)

React 18 + TypeScript + Vite. Key dependencies: TanStack React Query (data fetching), React Router 6 (navigation), Recharts (trends charts), Tailwind + shadcn/ui (styling). Pages: `JournalPage`, `MealDetailPage`, `OnboardingPage`, `TrendsPage`.

## Configuration

Copy `.env.example` to `.env` and fill in:

```bash
DATABASE_URL=postgresql://user:pass@localhost:5433/caloriecounter
LLM_PROVIDER=gemini          # gemini | ollama | openai | stub
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-2.0-flash
USDA_API_KEY=...
ESTIMATION_DEBUG=false       # Set true for detailed estimation logs
```

The Stub provider requires no API keys and returns zeroed-out estimates — useful for frontend development without LLM access.

## Key Conventions

- **Migrations**: always generate via `make db-create-migration NAME="..."` (uses Alembic autogenerate). Never hand-edit migration files unless autogenerate misses something.
- **ORM vs Pydantic**: ORM models in `db/models.py`; API schemas in `schemas/models.py`. Don't conflate them.
- **Effective nutrition values**: daily totals use `MealRevision` data if present, otherwise `MealEstimate`. This logic lives in `services/totals.py`.
- **UV** is the Python package manager (not pip). Use `uv add <pkg>` to add dependencies.
- **API docs**: available at `http://localhost:8000/docs` (Swagger) and `/redoc` when the backend is running.
