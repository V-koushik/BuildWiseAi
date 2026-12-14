"""BuildWise AI FastAPI application entry point."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.api.routes import router as api_router
from backend.db import DEFAULT_DB_PATH, Database

FRONTEND_DIR = ROOT_DIR / "frontend"


def create_app(db_path: Path | str = DEFAULT_DB_PATH) -> FastAPI:
    app = FastAPI(
        title="BuildWise AI",
        description="Site Intelligence, Generative Building Design & 3D Construction Planning Platform",
        version="0.1.0",
    )
    app.state.db = Database(db_path=db_path)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def no_cache_frontend(request: Request, call_next):
        response = await call_next(request)
        if request.url.path == "/" or request.url.path.startswith("/src/"):
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            response.headers["Pragma"] = "no-cache"
        return response

    app.include_router(api_router)

    src_dir = FRONTEND_DIR / "src"
    if src_dir.exists():
        app.mount("/src", StaticFiles(directory=src_dir), name="frontend-src")

    @app.get("/")
    def serve_frontend() -> FileResponse:
        index_file = FRONTEND_DIR / "index.html"
        return FileResponse(index_file)

    return app


app = create_app()
