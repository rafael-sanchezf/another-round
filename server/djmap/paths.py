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
# Which map layout the server reads (positions and nearest songs, both from data/layout/).
# v2 is Rafa's pick of 2026-12-03: every song in one wheel, English songs hidden by default.
# Back to the first map: DJMAP_MAP=v1, or change the default here.
LAYOUT_FILES = {
    "v1": ("positions.json", "neighbours.json"),
    "v2": ("positions-v2.json", "neighbours-v2.json"),
}
MAP_LAYOUT = os.environ.get("DJMAP_MAP", "v2")
POSITIONS_FILE, NEIGHBOURS_FILE = (DATA / "layout" / name for name in LAYOUT_FILES[MAP_LAYOUT])
INBOX_DIR = DATA / "inbox"  # the inbox step's staging, read only here
INBOX_NEIGHBOURS_FILE = INBOX_DIR / "stage" / "neighbours.json"
DRAFTS_FILE = DATA / "recipes" / "drafts.json"  # the recipe-drafts step's output, read only here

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
