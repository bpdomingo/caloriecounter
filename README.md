# Calorie Counter

A modern calorie tracking app with AI-powered meal estimation from photos. Built with FastAPI (Python) and React (TypeScript).

## 📋 Overview

Calorie Counter helps you track your daily nutrition by logging meals with photos or text. The app uses AI to estimate nutrition information from meal photos, provides transparent confidence ratings, and allows you to edit estimates while preserving provenance.

**Key Features:**
- 📸 Photo-based meal logging with AI estimation
- 📝 Manual text-based meal entry
- 🎯 Daily calorie and macro tracking against goals
- 📊 Weekly trends and progress visualization
- ✏️ Edit meal components while preserving history
- 🔍 Transparent confidence ratings and explanations

## 🏗️ Architecture

- **Backend**: FastAPI (Python 3.11+) with SQLAlchemy ORM
- **Frontend**: React + TypeScript + Vite + Tailwind CSS + shadcn/ui
- **Database**: PostgreSQL (Docker container)
- **AI**: Gemini for photo interpretation (optional; falls back to stub if not configured)
- **Nutrition Data**: USDA FoodData Central API

## 📚 Documentation

Full documentation is available in the [`docs/`](./docs) folder:

- **[Functional Documentation](./docs/functional/)**: What the product does and why
- **[Technical Documentation](./docs/technical/)**: System design and architecture
- **[Implementation Plans](./docs/plan/)**: Skateboard roadmap and build plans

Start with the [Skateboard Roadmap](./docs/plan/001-plan-skateboard-roadmap.md) to understand the phased delivery approach.

## 🚀 Quick Start

### Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.11+** ([Download](https://www.python.org/downloads/))
- **Node.js 18+** and **npm** ([Download](https://nodejs.org/))
- **Docker** ([Download](https://www.docker.com/get-started))
- **UV** - Python package manager ([Install](https://astral.sh/uv))
- **Make** (usually pre-installed on macOS/Linux)

#### Install UV

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify installation:
```bash
uv --version
```

### Initial Setup

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/caloriecounter.git
cd caloriecounter
```

2. **Set up environment variables**

```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```bash
# Database (your existing Postgres Docker container)
DATABASE_URL=postgresql://user:password@localhost:5433/caloriecounter
POSTGRES_USER=user
POSTGRES_PASSWORD=password
POSTGRES_DB=caloriecounter

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=true

# Estimation debugging (optional)
ESTIMATION_DEBUG=false

# LLM Configuration
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-1.5-flash

# USDA FoodData Central
USDA_API_KEY=your_key_here
```

3. **Install dependencies**

```bash
make install
```

This will:
- Run `uv sync` to install Python dependencies
- Set up the Python virtual environment

4. **Start PostgreSQL** (if not already running)

```bash
make db-up
```

5. **Run database migrations**

```bash
make db-migrate
```

6. **Start the development server**

```bash
make dev
```

The API will be available at `http://localhost:8000`

### Verify Setup

Check the API is running:
```bash
curl http://localhost:8000/healthz
```

You should see a healthy response.

## 🛠️ Development

### Available Make Commands

All common tasks are automated via `Makefile`. Run `make <target>` for any of these:

#### Setup & Development
```bash
make install      # Install all dependencies with UV
make dev          # Start backend (calls make kill first)
make dev-ui       # Start frontend (calls make kill first)
make kill         # Kill dev servers on 8000/5173
make dev-all      # Kill ports, then start backend + frontend
```

#### Database Operations
```bash
make db-up        # Start Postgres Docker container
make db-down      # Stop Postgres Docker container
make db-migrate   # Run database migrations
make db-reset     # Drop and recreate database (destructive!)
```

#### Testing
```bash
make test              # Run all tests
make test-unit         # Run unit tests only
make test-integration  # Run integration tests (requires db-up)
```

#### Code Quality
```bash
make format     # Format code with ruff
make lint       # Lint code with ruff
make typecheck  # Type check with mypy
```

#### Cleanup
```bash
make clean      # Remove build artifacts and cache files
```

### Daily Development Workflow

```bash
# 1. Start Postgres (if not running)
make db-up

# 2. Start backend development server
make dev

# 3. Start frontend dev server (new terminal)
make dev-ui

# Or start both together (single command)
make dev-all

# 4. In another terminal: run tests
make test

# 5. Before committing: format and lint
make format lint
```

### Project Structure

```
caloriecounter/
├── .cursor/              # Cursor IDE rules and configuration
├── .env                  # Local environment variables (gitignored)
├── .env.example          # Template for environment variables
├── Makefile              # Automation scripts
├── pyproject.toml        # Python dependencies and project config
├── uv.lock               # UV dependency lock file
├── README.md             # This file
│
├── src/
│   ├── app/              # FastAPI backend
│   │   ├── main.py       # FastAPI app entry point
│   │   ├── models/       # SQLAlchemy models
│   │   ├── routes/       # API endpoints
│   │   ├── services/     # Business logic
│   │   └── migrations/   # Alembic migrations
│   │
│   └── ui/               # React frontend
│       ├── src/
│       ├── public/
│       └── package.json
│
├── tests/
│   ├── unit/             # Unit tests
│   └── integration/      # Integration tests
│
├── docs/
│   ├── functional/       # Functional specifications
│   ├── technical/        # Technical documentation
│   └── plan/             # Implementation plans
│
├── scripts/              # Utility scripts
└── uploads/              # Meal images (gitignored)
```

## 📦 Dependency Management

This project uses **UV** for Python package management.

### Adding a New Package

```bash
# Add runtime dependency
uv add <package>

# Add development dependency
uv add --dev <package>

# Example: Add FastAPI
uv add fastapi

# Example: Add pytest for testing
uv add --dev pytest
```

### Updating Dependencies

```bash
# Sync to match lock file (after git pull)
uv sync

# Update all packages
uv lock --upgrade
```

### Running Commands in UV Environment

```bash
# Run Python script
uv run python scripts/seed_data.py

# Run FastAPI
uv run fastapi dev src/app/main.py

# Run tests
uv run pytest
```

**Best Practice**: Always use `make` targets instead of running `uv` directly.

## 🗄️ Database

### PostgreSQL Setup

The project uses PostgreSQL running in a Docker container.

If you don't have a Postgres container yet:

```bash
# Option 1: Create via docker-compose.yml
docker compose up -d postgres

# Option 2: Use existing Postgres container
# Update .env with your container's connection details
```

### Migrations

Database migrations are managed with Alembic:

```bash
# Create a new migration
make db-create-migration NAME="add_user_table"

# Run migrations
make db-migrate

# Rollback one migration
make db-rollback

# View migration history
make db-history
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
make test

# Run with coverage
make test-coverage

# Run specific test file
uv run pytest tests/unit/test_meals.py

# Run tests matching pattern
uv run pytest -k "test_meal"
```

### Writing Tests

Tests are located in `tests/` and organized by type:

- `tests/unit/` - Fast, isolated unit tests
- `tests/integration/` - Tests requiring database or external services

Example test:
```python
# tests/unit/test_meals.py
def test_calculate_meal_totals():
    meal = create_test_meal()
    totals = calculate_totals(meal)
    assert totals.calories == 500
    assert totals.protein == 30
```

## 🔧 Configuration

### Environment Variables

All configuration is done via `.env` file. See `.env.example` for all available options.

**Important**: Never commit `.env` to git. It contains secrets.

### LLM Configuration

The app supports two LLM providers:

**Option 1: Gemini (Cloud)**
```bash
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_api_key_here
```

**Option 2: Ollama (Local)**
```bash
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
```

### USDA API Key

Get your free API key from [USDA FoodData Central](https://fdc.nal.usda.gov/api-key-signup.html):

```bash
USDA_API_KEY=your_key_here
```

## 🐛 Troubleshooting

### UV Not Found

```bash
# Install UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add to PATH (add to ~/.zshrc or ~/.bashrc)
export PATH="$HOME/.cargo/bin:$PATH"
```

### Postgres Connection Failed

```bash
# Check if Postgres is running
docker ps | grep postgres

# Check connection details in .env
cat .env | grep DATABASE_URL

# Restart Postgres
make db-down
make db-up
```

### Port Already in Use

```bash
# Find process using port 8000
lsof -ti:8000

# Kill the process
kill -9 $(lsof -ti:8000)

# Or change port in .env
API_PORT=8001
```

### Import Errors

```bash
# Ensure dependencies are synced
make install

# Clear Python cache
make clean

# Verify UV environment
uv run python -c "import fastapi; print(fastapi.__version__)"
```

## 📖 API Documentation

Once the server is running, interactive API documentation is available at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🎯 Roadmap

This project follows a "skateboard" approach with vertical slices. Each milestone is a usable end-to-end product:

- **Milestone 0**: Manual text-based meal logging with USDA lookup ✅
- **Milestone 1**: Photo upload with async AI estimation 🚧
- **Milestone 2**: Edit meals with provenance preservation 📋
- **Milestone 3**: Weekly trends and streak tracking 📋

See the [Skateboard Roadmap](./docs/plan/001-plan-skateboard-roadmap.md) for details.

## 🤝 Contributing

### Before Committing

Always run these commands before committing:

```bash
# Format code
make format

# Lint code
make lint

# Run tests
make test
```

### Commit Convention

Follow conventional commits format:

```bash
git commit -m "feat: add photo upload endpoint"
git commit -m "fix: correct macro calculation for edited meals"
git commit -m "docs: update API documentation"
```

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`

## 📄 License

[Add your license here]

## 🙏 Acknowledgments

- [USDA FoodData Central](https://fdc.nal.usda.gov/) for nutrition data
- [FastAPI](https://fastapi.tiangolo.com/) for the excellent Python framework
- [shadcn/ui](https://ui.shadcn.com/) for beautiful UI components
- [UV](https://astral.sh/uv) for fast Python package management

---

**Questions or Issues?** Check the [documentation](./docs/) or open an issue.
