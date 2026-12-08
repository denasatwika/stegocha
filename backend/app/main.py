"""Titik masuk aplikasi FastAPI StegoCha.

Development : uvicorn app.main:app --reload --port 8000
Demo        : build frontend dulu (npm run build), lalu jalankan perintah yang sama;
              hasil build di frontend/dist/ ikut disajikan dari server ini.
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from app.api import analysis, embed, extract, keys

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


def create_app(frontend_dist: Path = FRONTEND_DIST) -> FastAPI:
    app = FastAPI(title="StegoCha API", version="1.0.0")

    @app.get("/api/health", tags=["meta"])
    def health() -> dict:
        return {"status": "ok"}

    for module in (keys, embed, extract, analysis):
        app.include_router(module.router)

    if frontend_dist.is_dir():
        _mount_frontend(app, frontend_dist)

    return app


def _mount_frontend(app: FastAPI, frontend_dist: Path) -> None:
    """Sajikan SPA React: file statis bila ada, selain itu index.html.

    Didaftarkan paling akhir agar rute /api/... selalu diproses lebih dulu.
    """
    root = frontend_dist.resolve()

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str) -> FileResponse:
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404)
        candidate = (root / full_path).resolve()
        if full_path and candidate.is_file() and candidate.is_relative_to(root):
            return FileResponse(candidate)
        return FileResponse(root / "index.html")


app = create_app()