"""The inbox's new songs on a plain `djmap import`.

The inbox (server/inbox/, data/inbox/, owned by the inbox step; read only here) reads each new
file before the names step and the layout catch up, and keeps:

- data/inbox/versions.json: {"versions": [...], "songs": [...]} in the names-file contract, for
  files the names file does not list yet.
- data/inbox/placed.json: {"songs": {song id: {x, y, pinned, source, genre, between, ...}}}, where
  it put each new song.

Folded in with the inbox's own rules: once the names file lists a file, its reading wins; once the
layout places a song, its spot wins. A file that is gone is left out.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from .names import NamesFile
from .paths import nfc


@dataclass
class InboxReport:
    dir: str | None = None
    versions_added: int = 0
    songs_added: int = 0
    positions_added: int = 0
    already_owned: int = 0  # files the names file now lists itself
    alias: dict[str, str] = field(default_factory=dict)  # inbox song id -> names-file id, same file


def _read(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None


def overlay_names(nf: NamesFile | None, inbox_dir: Path, rep: InboxReport, exists=os.path.exists) -> NamesFile | None:
    staged = _read(inbox_dir / "versions.json")
    if not staged:
        return nf
    rep.dir = str(inbox_dir)
    nf = nf or NamesFile(generated_at=None)
    staged_songs = {s["id"]: s for s in staged.get("songs", []) if s.get("id")}
    for v in staged.get("versions", []):
        p = nfc(v.get("path", ""))
        if p in nf.versions:  # the names step has read it itself: its ids win
            rep.already_owned += 1
            theirs, mine = nf.versions[p].get("song_ids") or [], v.get("song_ids") or []
            if len(theirs) == len(mine):
                rep.alias.update({m: t for m, t in zip(mine, theirs) if m != t})
            continue
        if not p or not exists(p):
            continue
        nf.versions[p] = v
        rep.versions_added += 1
        for sid in v.get("song_ids") or []:
            if sid not in nf.songs and sid in staged_songs:
                nf.songs[sid] = staged_songs[sid]
                rep.songs_added += 1
    return nf


def overlay_positions(doc: dict | None, inbox_dir: Path, rep: InboxReport) -> dict | None:
    placed = _read(inbox_dir / "placed.json")
    if not placed or not placed.get("songs"):
        return doc
    rep.dir = str(inbox_dir)
    doc = json.loads(json.dumps(doc)) if doc else {"model": placed.get("model"), "songs": {}}
    songs = doc.setdefault("songs", {})
    if not isinstance(songs, dict):
        return doc  # an older list shape: leave it to the layout
    for sid, p in placed["songs"].items():
        sid = rep.alias.get(sid, sid)
        if sid in songs or not isinstance(p, dict):
            continue  # the layout has placed it itself: its spot wins
        songs[sid] = {k: v for k, v in p.items() if k not in ("placed_at", "inbox")}
        rep.positions_added += 1
    return doc
