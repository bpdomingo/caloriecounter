import logging
import os
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.app.api.router import api_router
from src.app.core.config import settings

# Ensure LLM/estimation logs appear in the dev console.
# We configure each logger directly rather than relying on parent propagation,
# so that uvicorn's logging setup order doesn't cause logs to be silently dropped.
_LOG_FORMAT = "%(levelname)s [%(name)s] %(message)s"
_LOG_NAMES = [
    "src.app.estimation.estimator",
    "src.app.estimation.worker",
    "src.app.llm.providers",
]
for _name in _LOG_NAMES:
    _log = logging.getLogger(_name)
    _log.setLevel(logging.INFO)
    _log.propagate = False
    _log.handlers = []
    _h = logging.StreamHandler(sys.stdout)
    _h.setFormatter(logging.Formatter(_LOG_FORMAT))
    _log.addHandler(_h)


def create_app() -> FastAPI:
    app = FastAPI(title="Calorie Counter API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    os.makedirs(settings.uploads_dir, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=settings.uploads_dir), name="uploads")
    app.include_router(api_router)
    return app


app = create_app()
