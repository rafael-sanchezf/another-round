"""HTTP API for the map and play mode. Serves on the LAN, port 8421; the sketch on 8420 may call it."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from . import queries
from .db import connect
from .paths import LIBRARY_DB

PORT = 8421


def create_app(db_path: str | Path = LIBRARY_DB) -> FastAPI:
    app = FastAPI(title="DJ map library", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        # the sketch page, served by apps/web/serve.py on port 8420, from any host on the LAN
        allow_origin_regex=r"^https?://[^/]+:8420$",
        allow_methods=["GET"],
        allow_headers=["*"],
    )

    def conn() -> sqlite3.Connection:
        return connect(db_path)

    @app.get("/api/health")
    def health() -> dict:
        c = conn()
        try:
            run = c.execute("SELECT finished_at FROM import_run ORDER BY id DESC LIMIT 1").fetchone()
            return {"ok": True, "last_import": run["finished_at"] if run else None}
        finally:
            c.close()

    @app.get("/api/search")
    def search(q: str = Query("", max_length=200), limit: int = Query(50, ge=1, le=500)) -> dict:
        c = conn()
        try:
            return queries.search(c, q, limit)
        finally:
            c.close()

    @app.get("/api/songs/{song_id}")
    def song(song_id: str) -> dict:
        c = conn()
        try:
            out = queries.song(c, song_id)
        finally:
            c.close()
        if out is None:
            raise HTTPException(404, f"no song {song_id!r}")
        return out

    @app.get("/api/library")
    def library() -> dict:
        c = conn()
        try:
            return queries.library(c)
        finally:
            c.close()

    return app
