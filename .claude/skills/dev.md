---
description: Start the development servers
---

Start both backend and frontend in parallel:

```
make dev-all
```

- Backend at http://localhost:8000 (API docs at /docs)
- Frontend at http://localhost:5173

To start individually: `make dev` (backend only) or `make dev-ui` (frontend only).
Use `make kill` to stop processes on both ports.
