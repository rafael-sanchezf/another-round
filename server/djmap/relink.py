"""Find where a file Rekordbox points at lives now.

Order: the path as given if the file is there; then the move log (folder moves, file moves, and
duplicates sent to the Trash, which point at the copy that was kept); then the file name alone
among the files the scan found.
"""

from __future__ import annotations

import csv
import os
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from .paths import nfc
from .text import fold, variants


@dataclass
class Match:
    path: str | None
    method: str  # exists move-log file-name ambiguous none
    candidates: tuple[str, ...] = ()


class MoveLog:
    def __init__(self, rows: list[dict[str, str]]):
        self.folders: list[tuple[str, str]] = []
        self.files: dict[str, str] = {}
        for r in rows:
            action, src, dst = r["action"], nfc(r["from"]), nfc(r["to_or_kept"])
            if dst.startswith("kept: "):
                dst = dst[len("kept: "):]
            if action == "move-folder":
                self.folders.append((src.rstrip("/"), dst.rstrip("/")))
            else:  # move-file, trash, trash-same-audio: the file now lives at dst
                self.files[src] = dst
        # longest prefix first, so a nested folder move wins over its parent
        self.folders.sort(key=lambda fd: len(fd[0]), reverse=True)

    @classmethod
    def load(cls, path: str | Path) -> "MoveLog":
        p = Path(path)
        if not p.exists():
            return cls([])
        with p.open(newline="", encoding="utf-8") as fh:
            return cls(list(csv.DictReader(fh)))

    def follow(self, path: str, exists=os.path.exists) -> str | None:
        """Follow the log from `path` until a file that exists, or None."""
        p = nfc(path)
        for _ in range(10):
            if exists(p):
                return p
            if p in self.files:
                p = self.files[p]
                continue
            for old, new in self.folders:
                if p == old or p.startswith(old + "/"):
                    p = new + p[len(old):]
                    break
            else:
                return None
        return p if exists(p) else None


class Resolver:
    def __init__(self, move_log: MoveLog, scanned_paths: list[str], exists=os.path.exists):
        self.log = move_log
        self.exists = exists
        self.by_name: dict[str, list[str]] = defaultdict(list)
        for p in scanned_paths:
            for key in _name_keys(os.path.basename(p)):
                if p not in self.by_name[key]:
                    self.by_name[key].append(p)

    def resolve(self, rb_path: str) -> Match:
        p = nfc(rb_path)
        if self.exists(p):
            return Match(p, "exists")
        moved = self.log.follow(p, self.exists)
        if moved:
            return Match(moved, "move-log")
        candidates: list[str] = []
        for key in _name_keys(os.path.basename(p)):
            for c in self.by_name.get(key, []):
                if c not in candidates:
                    candidates.append(c)
        if len(candidates) == 1:
            return Match(candidates[0], "file-name")
        if len(candidates) > 1:
            # prefer the candidate whose parent folder has the same name
            parent = fold(os.path.basename(os.path.dirname(p)))
            same = [c for c in candidates if fold(os.path.basename(os.path.dirname(c))) == parent]
            if len(same) == 1:
                return Match(same[0], "file-name")
            return Match(None, "ambiguous", tuple(candidates))
        return Match(None, "none")


def _name_keys(name: str) -> list[str]:
    """The exact NFC name, and its folded form under every repaired reading."""
    keys = [nfc(name)]
    for v in variants(name):
        f = "folded:" + fold(v)
        if f not in keys:
            keys.append(f)
    return keys
