"""HTTP API for the map and play mode, on the LAN, port 8421. No auth: wifi only, for now.

The sketch on port 8420 may call it, reading and writing (CORS)."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from typing import Any

from . import drafts, queries, sets, writes
from .db import connect
from .neighbours import neighbours
from .paths import DRAFTS_FILE, INBOX_DIR, LIBRARY_DB, NAMES_FILE, NEIGHBOURS_FILE
from .watched import JsonFile

PORT = 8421


class PlacementIn(BaseModel):
    x: float
    y: float
    group: str | None = None


class LinkIn(BaseModel):
    from_song_id: str
    to_song_id: str
    note: str | None = None


class PlayIn(BaseModel):
    played_at: str = Field(description="ISO time; with a zone it is converted to the Mac's local time")
    version_id: int | None = None
    song_id: str | None = None
    from_song_id: str | None = None
    set_name: str | None = None
    client_ref: str | None = Field(None, description="the browser's own id for this play, so a resend is stored once")


class RecipeIn(BaseModel):
    out_marker: Any = Field(None, description='a label ("hot cue C") or {label, time_s, cue}')
    in_marker: Any = None
    steps: list[str] | None = Field(None, description="in order, in controller words; numbered 1, 2, 3 by position")
    note: str | None = None
    source_url: str | None = None
    status: Literal["draft", "accepted"] | None = Field(None, description="default accepted; only accepted go to Rekordbox")
    out_version_id: int | None = Field(None, description="the file the out marker is on")
    in_version_id: int | None = Field(None, description="the file the in marker is on")


class FeedbackIn(BaseModel):
    worked: bool
    played_at: str
    client_ref: str | None = None


class StepIn(BaseModel):
    version_id: int | None = None
    song_id: str | None = None
    link_id: int | None = Field(None, description="the link into this step from the step before")
    note: str | None = None
    position: int | None = Field(None, description="where to put it, 0 first; default the end")


class SetIn(BaseModel):
    name: str
    purpose: str | None = None
    note: str | None = None
    steps: list[StepIn] = []


class SetPatch(BaseModel):
    name: str | None = None
    purpose: str | None = None
    note: str | None = None


class FromPlaysIn(BaseModel):
    name: str | None = None
    purpose: str | None = None
    note: str | None = None
    since: str | None = Field(None, description="ISO time; default 12 hours ago")
    until: str | None = Field(None, description="ISO time; default now")


class CorrectionIn(BaseModel):
    model_config = ConfigDict(extra="allow")
    type: Literal["merge", "split", "set_version", "set_songs", "set_song"]


def create_app(db_path: str | Path = LIBRARY_DB, names_path: str | Path = NAMES_FILE,
               neighbours_path: str | Path = NEIGHBOURS_FILE, inbox_dir: str | Path | None = INBOX_DIR,
               drafts_path: str | Path = DRAFTS_FILE) -> FastAPI:
    """inbox_dir: the inbox's staging, folded in when a correction re-reads the names file, and its
    neighbours copy for songs the layout has not placed yet. None leaves the inbox out."""
    names_path = Path(names_path)
    inbox_dir = Path(inbox_dir) if inbox_dir is not None else None
    neighbours_file = JsonFile(neighbours_path)
    inbox_neighbours = JsonFile(inbox_dir / "stage" / "neighbours.json") if inbox_dir else None
    drafts_file = JsonFile(drafts_path)
    app = FastAPI(title="DJ map library", version="0.2.0")
    app.add_middleware(
        CORSMiddleware,
        # the sketch page, served by apps/web/serve.py on port 8420, from any host on the LAN
        allow_origin_regex=r"^https?://[^/]+:8420$",
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["*"],
    )

    def conn() -> sqlite3.Connection:
        return connect(db_path)

    def call(fn, *args, **kwargs):
        c = conn()
        try:
            return fn(c, *args, **kwargs)
        except writes.NotFound as e:
            raise HTTPException(404, str(e))
        except writes.Invalid as e:
            raise HTTPException(400, str(e))
        except writes.Conflict as e:
            raise HTTPException(409, str(e))
        finally:
            c.close()

    # --- read -----------------------------------------------------------------------------

    @app.get("/api/health")
    def health() -> dict:
        def f(c):
            run = c.execute("SELECT finished_at FROM import_run ORDER BY id DESC LIMIT 1").fetchone()
            return {"ok": True, "last_import": run["finished_at"] if run else None}
        return call(f)

    @app.get("/api/search")
    def search(q: str = Query("", max_length=200), limit: int = Query(50, ge=1, le=500)) -> dict:
        return call(queries.search, q, limit)

    @app.get("/api/songs/{song_id}")
    def song(song_id: str) -> dict:
        out = call(queries.song, song_id)
        if out is None:
            raise HTTPException(404, f"no song {song_id!r}")
        return out

    @app.get("/api/library")
    def library() -> dict:
        return call(queries.library)

    @app.get("/api/review")
    def review() -> dict:
        return call(queries.review)

    @app.get("/api/songs/{song_id}/neighbours")
    def song_neighbours(song_id: str, limit: int = Query(10, ge=1, le=100)) -> dict:
        docs = [neighbours_file.get(), inbox_neighbours.get() if inbox_neighbours else None]
        out = call(neighbours, song_id, docs, limit)
        if out is None:
            raise HTTPException(404, f"no song {song_id!r}")
        return out

    # --- write: the map ---------------------------------------------------------------------

    @app.put("/api/placements/{song_id}")
    def put_placement(song_id: str, body: PlacementIn) -> dict:
        return call(writes.put_placement, song_id, body.x, body.y, body.group)

    @app.delete("/api/placements/{song_id}", status_code=204)
    def delete_placement(song_id: str) -> Response:
        call(writes.delete_placement, song_id)
        return Response(status_code=204)

    @app.post("/api/links")
    def add_link(body: LinkIn, response: Response) -> dict:
        link, created = call(writes.add_link, body.from_song_id, body.to_song_id, body.note)
        response.status_code = 201 if created else 200
        return link

    @app.delete("/api/links/{link_id}", status_code=204)
    def delete_link(link_id: int) -> Response:
        call(writes.delete_link, link_id)
        return Response(status_code=204)

    # --- recipe drafts (not his until he accepts one) ---------------------------------------

    @app.get("/api/drafts")
    def draft_pair(from_: str = Query(..., alias="from"), to: str = Query(...)) -> dict:
        out = call(drafts.pair, drafts_file.get(), from_, to)
        if out is None:
            raise HTTPException(404, f"no draft from {from_!r} into {to!r}")
        return out

    @app.get("/api/songs/{song_id}/drafts")
    def song_drafts(song_id: str, limit: int = Query(20, ge=1, le=500),
                    min_confidence: float = Query(0.0, ge=0, le=1)) -> dict:
        if call(lambda c: c.execute("SELECT 1 FROM song WHERE id=?", (song_id,)).fetchone()) is None:
            raise HTTPException(404, f"no song {song_id!r}")
        return call(drafts.out_of, drafts_file.get(), song_id, limit, min_confidence)

    # --- recipes and how a link went ---------------------------------------------------------

    @app.get("/api/links/{link_id}/recipe")
    def get_recipe(link_id: int) -> dict:
        return call(writes.get_recipe, link_id)

    @app.post("/api/links/{link_id}/recipe", status_code=201)
    def create_recipe(link_id: int, body: RecipeIn) -> dict:
        return call(writes.save_recipe, link_id, body.model_dump(), create_only=True)[0]

    @app.put("/api/links/{link_id}/recipe")
    def put_recipe(link_id: int, body: RecipeIn, response: Response) -> dict:
        recipe, created = call(writes.save_recipe, link_id, body.model_dump(exclude_unset=True), partial=True)
        response.status_code = 201 if created else 200
        return recipe

    @app.delete("/api/links/{link_id}/recipe", status_code=204)
    def delete_recipe(link_id: int) -> Response:
        call(writes.delete_recipe, link_id)
        return Response(status_code=204)

    @app.post("/api/links/{link_id}/feedback")
    def add_feedback(link_id: int, body: FeedbackIn, response: Response) -> dict:
        out, created = call(writes.add_feedback, link_id, body.worked, body.played_at, body.client_ref)
        response.status_code = 201 if created else 200
        return out

    @app.get("/api/links/{link_id}/feedback")
    def feedback(link_id: int) -> dict:
        return call(writes.list_feedback, link_id)

    # --- prepared sets ----------------------------------------------------------------------

    @app.get("/api/sets")
    def list_sets() -> list[dict]:
        return call(sets.list_sets)

    @app.post("/api/sets", status_code=201)
    def create_set(body: SetIn) -> dict:
        return call(sets.create_set, body.model_dump())

    @app.post("/api/sets/from-plays", status_code=201)
    def set_from_plays(body: FromPlaysIn) -> dict:
        return call(sets.from_plays, body.model_dump())

    @app.get("/api/sets/{set_id}")
    def get_set(set_id: int) -> dict:
        return call(sets.get_set, set_id)

    @app.put("/api/sets/{set_id}")
    def update_set(set_id: int, body: SetPatch) -> dict:
        return call(sets.update_set, set_id, body.model_dump(exclude_unset=True))

    @app.delete("/api/sets/{set_id}", status_code=204)
    def delete_set(set_id: int) -> Response:
        call(sets.delete_set, set_id)
        return Response(status_code=204)

    @app.put("/api/sets/{set_id}/steps")
    def replace_steps(set_id: int, body: list[StepIn]) -> dict:
        return call(sets.replace_steps, set_id, [st.model_dump() for st in body])

    @app.post("/api/sets/{set_id}/steps", status_code=201)
    def add_step(set_id: int, body: StepIn) -> dict:
        return call(sets.add_step, set_id, body.model_dump())

    @app.put("/api/sets/{set_id}/steps/{step_id}")
    def update_step(set_id: int, step_id: int, body: StepIn) -> dict:
        return call(sets.update_step, set_id, step_id, body.model_dump(exclude_unset=True))

    @app.delete("/api/sets/{set_id}/steps/{step_id}")
    def delete_step(set_id: int, step_id: int) -> dict:
        return call(sets.delete_step, set_id, step_id)

    # --- write: plays -----------------------------------------------------------------------

    @app.post("/api/plays")
    def add_play(body: PlayIn, response: Response) -> dict:
        play, created = call(writes.add_play, **body.model_dump())
        response.status_code = 201 if created else 200
        return play

    @app.delete("/api/plays/{play_id}", status_code=204)
    def delete_play(play_id: int) -> Response:
        call(writes.delete_play, play_id)
        return Response(status_code=204)

    @app.get("/api/plays")
    def plays(limit: int = Query(200, ge=1, le=5000)) -> list[dict]:
        return call(writes.list_plays, limit)

    # --- write: the fix screen --------------------------------------------------------------

    @app.post("/api/corrections", status_code=201)
    def add_correction(body: CorrectionIn) -> dict:
        return call(writes.add_correction, body.model_dump(), names_path, inbox_dir)

    @app.get("/api/corrections")
    def corrections() -> list[dict]:
        return call(writes.list_corrections)

    @app.delete("/api/corrections/{batch_id}", status_code=204)
    def undo_correction(batch_id: int) -> Response:
        call(writes.undo_correction, batch_id, names_path, inbox_dir)
        return Response(status_code=204)

    return app
