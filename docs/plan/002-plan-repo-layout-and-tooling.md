# Repo layout and tooling plan (UV + Make + Docker)

## Metadata

| Field | Value |
| --- | --- |
| **Owner** | Brian |
| **Status** | Approved |
| **LastUpdated** | 2026-02-08 |

<!-- mdformat-toc -->

## Goal

This plan defines the repository structure and build tooling so the project can be developed locally with repeatable commands. The goal is for a new developer to run simple Make commands to set up dependencies, start the database, and run the backend locally, while keeping the project structured for later deployment.

## Constraints and decisions

| Topic | Decision | Rationale |
| --- | --- | --- |
| Source layout | All code in `src/` | Clear root and consistent imports |
| Backend location | `src/app/` | "App" contains API and domain services |
| UI location | `src/ui/` | Separates frontend build system from backend |
| Python tooling | UV | Fast env + lockfile; simple reproducibility |
| Build scripting | Makefile | Standard Unix automation tool; widely supported |
| Database | PostgreSQL in Docker | Production-ready from day 1; already available |
| Dev workflow | Backend runs locally | Fast iteration; connects to Postgres in Docker |

## Proposed repo structure

| Path | Contents |
| --- | --- |
| `src/app/` | FastAPI app, domain services, DB models, migrations |
| `src/ui/` | React + TypeScript app (Vite), Tailwind + shadcn/ui |
| `tests/` | Python unit and integration tests (pytest) |
| `docs/` | documentation by type (`functional/`, `technical/`, `plan/`) |
| `scripts/` | utility scripts (seed data, migrations, etc.) |
| `uploads/` | persisted meal images (gitignored) |
| `.env` | local environment variables (gitignored) |
| `.env.example` | environment variable template (committed) |
| `Makefile` | developer automation commands |
| `pyproject.toml` | Python dependencies and project config |
| `uv.lock` | UV dependency lock file |
| `README.md` | project setup and usage documentation |

## UV conventions

The backend should be managed using UV so dependencies and scripts are consistent. The intention is to maintain a lockfile for reproducibility and to keep the backend install isolated from global Python.

- **Dependency management**: use UV to add/lock dependencies.
- **Local execution**: use UV to run backend, tests, and one-off scripts.
- **Environment variables**: prefer `.env` (not committed) for local development.

## PostgreSQL Docker conventions

PostgreSQL runs in a Docker container while the backend runs locally. This provides production-ready database features while maintaining fast local development iteration.

| Concern | Approach | Notes |
| --- | --- | --- |
| DB | PostgreSQL in Docker | Use existing container or create new one |
| Connection | `.env` file with credentials | `DATABASE_URL=postgresql://user:password@localhost:5432/caloriecounter` |
| Persistence | Named Docker volumes | Data persists between container restarts |
| Uploads | Local filesystem `./uploads/` | Backend writes images; UI reads via API |
| Ollama | Local installation or Docker | `http://localhost:11434` for local Ollama |
| Gemini/USDA keys | `.env` file | Never commit secrets to git |

## Makefile command surface

The `Makefile` provides a standard "developer API" so common tasks don't require remembering long commands. All commands use UV for Python environment management.

| Command | What it does | Notes |
| --- | --- | --- |
| `make install` | Install Python dependencies with UV | Run after `git pull` with dependency changes |
| `make dev` | Start FastAPI dev server locally | Backend runs on `localhost:8000` |
| `make dev-ui` | Start React dev server | Frontend runs on `localhost:5173` |
| `make db-up` | Start PostgreSQL Docker container | Required before running backend |
| `make db-down` | Stop PostgreSQL Docker container | Shuts down database |
| `make db-migrate` | Run Alembic migrations | Apply schema changes to database |
| `make db-reset` | Drop and recreate database | Destructive! For development only |
| `make test` | Run all tests | Unit + integration tests |
| `make test-unit` | Run unit tests only | Fast tests, no DB required |
| `make test-integration` | Run integration tests | Requires `make db-up` first |
| `make format` | Format code with ruff | Auto-fixes code style |
| `make lint` | Lint code with ruff | Checks for issues |
| `make typecheck` | Type check with mypy | Static type checking |
| `make clean` | Remove build artifacts | Cleans cache and temp files |

## Environment configuration plan

All environment variables are stored in a `.env` file (gitignored) with a `.env.example` template committed to the repository.

| Variable | Purpose | Example |
| --- | --- | --- |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:password@localhost:5432/caloriecounter` |
| `POSTGRES_USER` | Database user | `caloriecounter_user` |
| `POSTGRES_PASSWORD` | Database password | `your_secure_password` |
| `POSTGRES_DB` | Database name | `caloriecounter` |
| `API_HOST` | FastAPI host | `0.0.0.0` |
| `API_PORT` | FastAPI port | `8000` |
| `DEBUG` | Debug mode | `true` for development |
| `LLM_PROVIDER` | LLM switch | `gemini` or `ollama` |
| `GEMINI_API_KEY` | Gemini access | `<secret>` |
| `OLLAMA_BASE_URL` | Ollama endpoint | `http://localhost:11434` |
| `USDA_API_KEY` | FoodData Central key | `<secret>` |

## Development workflow

### Initial setup

```bash
# 1. Clone repository
git clone <repo-url>
cd caloriecounter

# 2. Copy environment template
cp .env.example .env
# Edit .env with your credentials

# 3. Install dependencies
make install

# 4. Start PostgreSQL
make db-up

# 5. Run migrations
make db-migrate

# 6. Start backend
make dev
```

### Daily development

```bash
# Ensure Postgres is running
make db-up

# Start backend (in one terminal)
make dev

# Start frontend (in another terminal)
make dev-ui

# Run tests before committing
make format lint test
```

## Key principles

1. **Backend runs locally** (not in Docker) for fast iteration with hot reload
2. **Only PostgreSQL runs in Docker** for consistency and persistence
3. **UV manages Python dependencies** - never use `pip install` directly
4. **Make is the primary developer interface** - use targets instead of raw commands
5. **`.env` contains all secrets** and is never committed to git
6. **`pyproject.toml` is the single source of truth** for Python dependencies
