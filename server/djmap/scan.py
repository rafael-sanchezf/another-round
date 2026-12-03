"""Read every audio file under the music folders: path, tags, duration. Files are only read."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from .paths import AUDIO_EXTENSIONS, nfc


@dataclass
class FileInfo:
    path: str
    root: str
    file_name: str
    format: str
    size_bytes: int
    mtime: float
    duration_s: float | None = None
    tags: dict[str, str | float | None] = field(default_factory=dict)
    error: str | None = None


def walk(roots: list[Path]) -> list[tuple[str, str]]:
    """(path, root) for every audio file, sorted, NFC."""
    out = []
    for root in roots:
        if not root.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]
            for name in filenames:
                if name.startswith("."):
                    continue
                if os.path.splitext(name)[1].lower() in AUDIO_EXTENSIONS:
                    out.append((nfc(os.path.join(dirpath, name)), nfc(root)))
    return sorted(out)


def read(path: str, root: str, stat: os.stat_result | None = None, with_tags: bool = True) -> FileInfo:
    st = stat or os.stat(path)
    info = FileInfo(
        path=path,
        root=root,
        file_name=os.path.basename(path),
        format=os.path.splitext(path)[1].lower().lstrip("."),
        size_bytes=st.st_size,
        mtime=st.st_mtime,
    )
    if with_tags:
        try:
            _read_tags(info)
        except Exception as e:  # a broken file must not stop the scan
            info.error = f"{type(e).__name__}: {e}"
    return info


def _first(v) -> str | None:
    if v is None:
        return None
    if isinstance(v, (list, tuple)):
        v = v[0] if v else None
    if v is None:
        return None
    s = str(v).strip()
    return s or None


def _num(v) -> float | None:
    s = _first(v)
    if not s:
        return None
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None


def _read_tags(info: FileInfo) -> None:
    import mutagen
    from mutagen.id3 import ID3

    f = mutagen.File(info.path)
    if f is None:
        info.error = "not recognised as audio"
        return
    if getattr(f, "info", None) is not None and getattr(f.info, "length", None):
        info.duration_s = round(float(f.info.length), 3)
    tags = f.tags
    t: dict[str, str | float | None] = {}
    if isinstance(tags, ID3):
        def frame(fid):
            fr = tags.get(fid)
            return fr.text if fr is not None and hasattr(fr, "text") else None
        t["title"] = _first(frame("TIT2"))
        t["artist"] = _first(frame("TPE1"))
        t["album"] = _first(frame("TALB"))
        t["genre"] = _first(frame("TCON"))
        t["year"] = _first(frame("TDRC")) or _first(frame("TYER"))
        t["bpm"] = _num(frame("TBPM"))
        t["key"] = _first(frame("TKEY"))
    elif tags is not None:
        def g(*names):
            for n in names:
                try:
                    v = tags.get(n)
                except Exception:
                    v = None
                if v:
                    return v
            return None
        t["title"] = _first(g("\xa9nam", "title", "TITLE"))
        t["artist"] = _first(g("\xa9ART", "artist", "ARTIST"))
        t["album"] = _first(g("\xa9alb", "album", "ALBUM"))
        t["genre"] = _first(g("\xa9gen", "genre", "GENRE"))
        t["year"] = _first(g("\xa9day", "date", "DATE"))
        t["bpm"] = _num(g("tmpo", "bpm", "BPM"))
        t["key"] = _first(g("initialkey", "INITIALKEY", "----:com.apple.iTunes:initialkey"))
    if t.get("bpm") is not None and not (40 <= t["bpm"] <= 250):
        t["bpm"] = None
    info.tags = t
