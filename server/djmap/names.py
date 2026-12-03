"""Read data/names/versions.json, which the file-names step writes. Read only, never written here.

Contract (2026-12-02):
  versions: [{path, name_fixed, kind, made_by, song_ids, bpm_in_name, pack, confidence, review}]
  songs:    [{id, title, artists, aliases, style_guess, style_confidence, year_guess, year_confidence}]
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .paths import nfc

KINDS = {"original", "remix", "edit", "extended", "mashup", "transition", "intro", "mix", "other"}


@dataclass
class NamesFile:
    generated_at: str | None
    versions: dict[str, dict] = field(default_factory=dict)  # NFC path -> entry
    songs: dict[str, dict] = field(default_factory=dict)  # id -> entry
    problems: list[str] = field(default_factory=list)


def load(path: str | Path) -> NamesFile | None:
    p = Path(path)
    if not p.exists():
        return None
    raw = json.loads(p.read_text(encoding="utf-8"))
    nf = NamesFile(generated_at=raw.get("generated_at"))
    for s in raw.get("songs", []):
        sid = s.get("id")
        if not sid or not s.get("title"):
            nf.problems.append(f"song without id or title: {s!r:.120}")
            continue
        nf.songs[sid] = s
    for v in raw.get("versions", []):
        path_ = v.get("path")
        if not path_:
            nf.problems.append(f"version without path: {v!r:.120}")
            continue
        kind = v.get("kind")
        if kind is not None and kind not in KINDS:
            nf.problems.append(f"unknown kind {kind!r} for {path_}")
        missing = [sid for sid in v.get("song_ids") or [] if sid not in nf.songs]
        if missing:
            nf.problems.append(f"{path_}: song ids not in songs list: {missing}")
        nf.versions[nfc(path_)] = v
    return nf
