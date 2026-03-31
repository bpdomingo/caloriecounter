.PHONY: install dev dev-ui dev-all kill db-up db-down db-migrate db-reset db-create-migration db-rollback db-history ollama-up ollama-pull test test-unit test-integration format lint typecheck clean

install:
	@echo "Installing Python dependencies with uv..."
	uv sync

dev:
	@if [ "$(SKIP_KILL)" != "1" ]; then $(MAKE) kill; fi
	@echo "Starting FastAPI dev server..."
	@echo "Ensure Postgres is running: make db-up"
	uv run fastapi dev src/app/main.py

dev-ui:
	@if [ "$(SKIP_KILL)" != "1" ]; then $(MAKE) kill; fi
	@echo "Starting React dev server..."
	cd src/ui && npm install && npm run dev

dev-all:
	@$(MAKE) kill
	@$(MAKE) -j 2 dev SKIP_KILL=1 dev-ui SKIP_KILL=1

kill:
	@echo "Stopping dev servers on ports 8000 and 5173..."
	@kill -9 $$(lsof -ti:8000 2>/dev/null) 2>/dev/null || true
	@kill -9 $$(lsof -ti:5173 2>/dev/null) 2>/dev/null || true

db-up:
	@echo "Starting Postgres container..."
	docker compose up -d postgres

db-down:
	@echo "Stopping Postgres container..."
	docker compose down

db-migrate:
	@echo "Running database migrations..."
	uv run alembic upgrade head

db-reset:
	@echo "Resetting database..."
	docker compose down -v
	docker compose up -d postgres
	uv run alembic upgrade head

db-create-migration:
	@echo "Creating migration: $(NAME)"
	uv run alembic revision --autogenerate -m "$(NAME)"

db-rollback:
	@echo "Rolling back last migration..."
	uv run alembic downgrade -1

db-history:
	@echo "Migration history..."
	uv run alembic history

ollama-up:
	@echo "Starting Ollama container..."
	docker compose up -d ollama

ollama-pull:
	@echo "Pulling llava model into Ollama (this may take a while)..."
	docker compose exec ollama ollama pull llava

test:
	@echo "Running all tests..."
	uv run pytest tests/

test-unit:
	@echo "Running unit tests..."
	uv run pytest tests/unit/

test-integration:
	@echo "Running integration tests..."
	uv run pytest tests/integration/

format:
	@echo "Formatting code with ruff..."
	uv run ruff format .

lint:
	@echo "Linting code with ruff..."
	uv run ruff check .

typecheck:
	@echo "Type checking with mypy..."
	uv run mypy src/app

clean:
	@echo "Cleaning artifacts..."
	rm -rf .pytest_cache .ruff_cache .mypy_cache
	find . -type d -name "__pycache__" -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
