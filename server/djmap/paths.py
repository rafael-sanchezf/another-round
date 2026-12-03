"""Where things live. Every default can be overridden on the command line."""

from __future__ import annotations

import os
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get("DJMAP_DATA", REPO / "data"))

LIBRARY_DB = DATA / "library.db"
REKORDBOX_COPY_DIR = DATA / "rekordbox"
MOVE_LOG = DATA / "music-moves-2026-12-02.csv"
NAMES_FILE = DATA / "names" / "versions.json"
POSITIONS_FILE = DATA / "layout" / "positions.json"

HOME = Path.home()
MUSIC_ROOTS = [
    HOME / "Music" / "DJ",
    HOME / "Music" / "Music" / "Media.localized" / "Music",
]
# Read-only. Never opened directly: only copied, and only when Rekordbox is not running.
REKORDBOX_MASTER = HOME / "Library" / "Pioneer" / "rekordbox" / "master.db"

AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aif", ".aiff", ".flac", ".ogg", ".alac", ".mp4"}


def nfc(path: str | os.PathLike) -> str:
    """macOS hands back file names in NFD; every path we store or compare is NFC."""
    return unicodedata.normalize("NFC", os.fspath(path))
