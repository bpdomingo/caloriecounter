# Data model and migrations plan (PostgreSQL with Alembic)

## Metadata

| Field | Value |
| --- | --- |
| **Owner** | Brian |
| **Status** | Approved |
| **LastUpdated** | 2026-02-08 |

<!-- mdformat-toc -->

## Goal

This plan defines a PostgreSQL schema that supports meal estimates, edits with provenance, derived totals/trends, and uses production-ready database features from day 1. The guiding idea is to keep the relational "spine" stable (meals, revisions, goals) while allowing estimate payloads to evolve without painful migrations.

## Constraints and decisions

| Topic | Decision | Rationale |
| --- | --- | --- |
| ORM/migrations | SQLAlchemy + Alembic | Industry standard; excellent PostgreSQL support |
| DB | PostgreSQL from start | Production-ready; already available in Docker |
| Images | filesystem (`uploads/`) | keep DB small; simpler image handling |
| Provenance | estimate snapshot + revisions | explainability + trust |
| JSON usage | JSONB columns in Postgres | flexible estimate schema with indexing support |

## Core entities

| Entity | Purpose | Notes |
| --- | --- | --- |
| `UserProfile` | profile + preferences | single row for MVP |
| `GoalPlan` | targets and mode | one active at a time |
| `MealEntry` | meal record and metadata | references image path |
| `MealEstimate` | agent estimate payload | one current estimate per meal |
| `MealRevision` | user edits with provenance | 0..n per meal |
| `WorkoutEntry` | workout log | no calories-out in MVP |

## Mermaid ER diagram (conceptual)

```mermaid
erDiagram
  UserProfile ||--o{ GoalPlan : has
  MealEntry ||--|| MealEstimate : has
  MealEntry ||--o{ MealRevision : has
  MealEntry ||--o{ WorkoutEntry : relatesToDay
```

## Provenance model (recommended)

The key is to keep both the original estimate and the user-edited effective view accessible without expensive recomputation.

| Stored artifact | Why we store it | How it's used |
| --- | --- | --- |
| Estimate snapshot | baseline, audit, revert target | "Estimated" view |
| Revisions list | edit history | audit + diff UI |
| Effective snapshot (optional) | fast totals | journal + trends |

For MVP, you can compute effective as: last revision if exists else estimate. PostgreSQL's JSONB support allows efficient querying of JSON payloads. If totals queries become slow, introduce a small denormalized table `MealEffectiveTotals` maintained on write.

## PostgreSQL conventions

| Concern | Convention | Rationale |
| --- | --- | --- |
| Timestamps | store UTC with timezone support | PostgreSQL native timezone handling |
| IDs | use auto-incrementing integers (SERIAL) | simpler for MVP; can migrate to UUIDs later |
| JSON | use JSONB columns for estimate payloads | efficient storage + query support + indexing |
| Constraints | define uniqueness + FK relationships | PostgreSQL enforces data integrity |
| Indexes | add indexes on frequently queried columns | optimize day/week aggregations |

## Database setup

PostgreSQL runs in a Docker container with named volumes for persistence:

```bash
# Start PostgreSQL
make db-up

# Run migrations
make db-migrate

# Create initial schema
uv run alembic upgrade head
```

Connection via `.env`:
```
DATABASE_URL=postgresql://user:password@localhost:5432/caloriecounter
```

## Indexing considerations

| Table | Index | Why |
| --- | --- | --- |
| `MealEntry` | `(timestamp)` | day/week queries |
| `MealEntry` | `(user_id, timestamp)` | user-specific day queries (future multi-user) |
| `MealRevision` | `(meal_id, created_at)` | latest revision lookup |
| `WorkoutEntry` | `(timestamp)` | daily list |

## JSONB schema for estimates

### MealEstimate.payload (JSONB)

```json
{
  "confidence": "high",
  "explanation": "Single serving of grilled chicken breast...",
  "components": [
    {
      "food_name": "Grilled chicken breast",
      "quantity": 150,
      "unit": "g",
      "calories": 165,
      "protein": 31,
      "carbs": 0,
      "fat": 3.6,
      "usda_fdc_id": "171477"
    }
  ],
  "totals": {
    "calories": 165,
    "protein": 31,
    "carbs": 0,
    "fat": 3.6
  }
}
```

### MealRevision.payload (JSONB)

Stores the edited components after user modifications:

```json
{
  "components": [
    {
      "food_name": "Grilled chicken breast",
      "quantity": 200,
      "unit": "g",
      "calories": 220,
      "protein": 41,
      "carbs": 0,
      "fat": 4.8,
      "usda_fdc_id": "171477"
    }
  ],
  "totals": {
    "calories": 220,
    "protein": 41,
    "carbs": 0,
    "fat": 4.8
  }
}
```

## Migration workflow

### Creating migrations

```bash
# Auto-generate migration from model changes
uv run alembic revision --autogenerate -m "Add meal estimate table"

# Create empty migration for manual changes
uv run alembic revision -m "Add custom index"
```

### Running migrations

```bash
# Apply all pending migrations
make db-migrate

# Or manually
uv run alembic upgrade head

# Rollback one migration
uv run alembic downgrade -1

# View migration history
uv run alembic history
```

## PostgreSQL-specific features to leverage

1. **JSONB indexing**: Create GIN indexes on JSONB columns for fast queries
2. **Array types**: Consider using arrays for simple lists instead of separate tables
3. **Partial indexes**: Index only relevant rows (e.g., active goal plans)
4. **Check constraints**: Enforce business rules at DB level (e.g., positive quantities)
5. **Materialized views**: Consider for expensive trend aggregations (future optimization)

## Open questions

- Should we store `MealComponent` as a normalized table (more relational, easier querying), or keep components inside JSONB payloads (more flexible, simpler schema)?
  - **Recommendation**: Start with JSONB for flexibility during MVP; normalize later if query performance requires it
