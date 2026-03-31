---
description: Format, lint, and typecheck the backend
---

Run all code quality checks in order:

```
make format && make lint && make typecheck
```

- `make format` — ruff format
- `make lint` — ruff check
- `make typecheck` — mypy
