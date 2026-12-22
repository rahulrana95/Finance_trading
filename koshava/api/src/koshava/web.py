"""Serves the built Angular app: real files when they exist, index.html for app routes."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse

IMMUTABLE = "public, max-age=31536000, immutable"
NO_CACHE = "no-cache"


def router(static_dir: Path) -> APIRouter:
    root = static_dir.resolve()
    index = root / "index.html"
    web = APIRouter()

    @web.get("/{path:path}", include_in_schema=False)
    def page(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status.HTTP_404_NOT_FOUND)
        target = (root / path).resolve()
        if path and target.is_file() and target.is_relative_to(root):
            hashed = "-" in target.stem and target.suffix in {".js", ".css", ".woff2"}
            cache = IMMUTABLE if hashed else NO_CACHE
            return FileResponse(target, headers={"Cache-Control": cache})
        return FileResponse(index, headers={"Cache-Control": NO_CACHE})

    return web
