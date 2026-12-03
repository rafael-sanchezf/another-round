"""Rekordbox in: from a copy of master.db (pyrekordbox) or from a rekordbox.xml export.

Both readers return the same `RbLibrary`. Neither ever opens anything under
~/Library/Pioneer/rekordbox: `copy_master` copies master.db into data/rekordbox/ first, and only
when Rekordbox is not running.
"""

from __future__ import annotations

import datetime as dt
import shutil
import subprocess
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote, urlparse

from .paths import REKORDBOX_COPY_DIR, REKORDBOX_MASTER, nfc


@dataclass
class RbTrack:
    rb_id: str
    path: str
    title: str | None = None
    artist: str | None = None
    album: str | None = None
    genre: str | None = None
    bpm: float | None = None
    musical_key: str | None = None
    duration_s: float | None = None
    rating: int | None = None
    play_count: int | None = None
    date_added: str | None = None
    last_played: str | None = None
    comment: str | None = None
    analysis_path: str | None = None


@dataclass
class RbCue:
    rb_id: str
    kind: str  # memory hot
    type: str  # cue loop fade-in fade-out load
    num: int | None
    start_s: float
    end_s: float | None
    name: str | None
    color: str | None
    ref: str


@dataclass
class RbPlaylist:
    id: str
    name: str
    parent_id: str | None
    kind: str  # folder playlist smart
    position: int | None
    track_ids: list[str] = field(default_factory=list)


@dataclass
class RbPlay:
    rb_id: str
    played_at: str
    set_name: str | None
    ref: str


@dataclass
class RbLibrary:
    source: str  # masterdb xml
    tracks: list[RbTrack] = field(default_factory=list)
    cues: list[RbCue] = field(default_factory=list)
    playlists: list[RbPlaylist] = field(default_factory=list)
    plays: list[RbPlay] = field(default_factory=list)


class RekordboxRunning(RuntimeError):
    pass


def rekordbox_running() -> bool:
    r = subprocess.run(["pgrep", "-i", "rekordbox"], capture_output=True, text=True)
    return r.returncode == 0 and bool(r.stdout.strip())


def copy_master(dest_dir: Path = REKORDBOX_COPY_DIR, src: Path = REKORDBOX_MASTER) -> Path:
    """Copy master.db to data/rekordbox/master-<date>.db. Refuses while Rekordbox runs."""
    if rekordbox_running():
        raise RekordboxRunning("Rekordbox is running; quit it before copying its database.")
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"master-{dt.date.today().isoformat()}.db"
    shutil.copy2(src, dest)
    return dest


# --- master.db copy -------------------------------------------------------------------------


def read_masterdb(copy_path: str | Path, unlock: bool = True) -> RbLibrary:
    """Read a copy of master.db. The path must be the copy, never the original."""
    copy_path = Path(copy_path).resolve()
    if copy_path == REKORDBOX_MASTER.resolve() or "Library/Pioneer" in str(copy_path):
        raise ValueError("Read a copy of master.db in data/rekordbox/, never the original.")

    import pyrekordbox.masterdb.database as rbdb

    # pyrekordbox looks up Rekordbox's own settings on construction; we pass every path
    # ourselves, so skip that and read nothing outside the copy's folder.
    rbdb.get_config = lambda *a, **k: {}
    db = rbdb.MasterDatabase(path=str(copy_path), db_dir=str(copy_path.parent), unlock=unlock)
    try:
        lib = RbLibrary(source="masterdb")
        for c in db.get_content().all():
            lib.tracks.append(
                RbTrack(
                    rb_id=str(c.ID),
                    path=nfc(c.FolderPath or ""),
                    title=c.Title,
                    artist=c.Artist.Name if c.Artist else None,
                    album=c.Album.Name if c.Album else None,
                    genre=c.Genre.Name if c.Genre else None,
                    bpm=(c.BPM / 100.0) if c.BPM else None,
                    musical_key=c.Key.ScaleName if c.Key else None,
                    duration_s=float(c.Length) if c.Length else None,
                    rating=c.Rating,
                    play_count=c.DJPlayCount,
                    date_added=c.StockDate,
                    comment=c.Commnt or None,
                    analysis_path=c.AnalysisDataPath or None,
                )
            )
        for q in db.get_cue().all():
            hot = bool(q.Kind and q.Kind > 0)
            end = (q.OutMsec / 1000.0) if q.OutMsec and q.OutMsec > 0 else None
            lib.cues.append(
                RbCue(
                    rb_id=str(q.ContentID),
                    kind="hot" if hot else "memory",
                    type="loop" if end else "cue",
                    num=(q.Kind - 1) if hot else None,  # unverified: Kind 1 = pad A
                    start_s=(q.InMsec or 0) / 1000.0,
                    end_s=end,
                    name=q.Comment or None,
                    color=str(q.ColorTableIndex) if q.ColorTableIndex not in (None, -1) else None,
                    ref=f"rekordbox:cue:{q.ID}",
                )
            )
        songs_by_list: dict[str, list[tuple[int, str]]] = {}
        for s in db.get_playlist_songs().all():
            songs_by_list.setdefault(str(s.PlaylistID), []).append((s.TrackNo or 0, str(s.ContentID)))
        for p in db.get_playlist().all():
            kind = {0: "playlist", 1: "folder", 4: "smart"}.get(p.Attribute or 0, "playlist")
            lib.playlists.append(
                RbPlaylist(
                    id=f"rekordbox:{p.ID}",
                    name=p.Name or "",
                    parent_id=None if p.ParentID in (None, "root") else f"rekordbox:{p.ParentID}",
                    kind=kind,
                    position=p.Seq,
                    track_ids=[cid for _, cid in sorted(songs_by_list.get(str(p.ID), []))],
                )
            )
        # Rekordbox stores created_at in UTC ("... +00:00"); pyrekordbox hands it back as local
        # time without a zone (checked on the copy 2026-12-02), so plays are stored as local time.
        histories = {str(h.ID): h for h in db.get_history().all()}
        for hs in db.get_history_songs().all():
            h = histories.get(str(hs.HistoryID))
            when = hs.created_at or (h.created_at if h else None)
            if when is None and h is not None and h.DateCreated:
                when = h.DateCreated
            if when is None:
                continue
            lib.plays.append(
                RbPlay(
                    rb_id=str(hs.ContentID),
                    played_at=when.isoformat(timespec="seconds") if hasattr(when, "isoformat") else str(when),
                    set_name=h.Name if h else None,
                    ref=f"rekordbox:history-song:{hs.ID}",
                )
            )
        return lib
    finally:
        db.close()


# --- rekordbox.xml --------------------------------------------------------------------------

_MARK_TYPES = {0: "cue", 1: "fade-in", 2: "fade-out", 3: "load", 4: "loop"}


def _location_to_path(loc: str) -> str:
    # file://localhost/Users/... with percent-encoding
    u = urlparse(loc)
    return nfc(unquote(u.path))


def _f(v: str | None) -> float | None:
    try:
        return float(v) if v not in (None, "") else None
    except ValueError:
        return None


def _i(v: str | None) -> int | None:
    try:
        return int(v) if v not in (None, "") else None
    except ValueError:
        return None


def read_xml(xml_path: str | Path) -> RbLibrary:
    """Read File > Export Collection in xml format."""
    root = ET.parse(xml_path).getroot()
    lib = RbLibrary(source="xml")
    location_to_id: dict[str, str] = {}
    for t in root.iterfind("./COLLECTION/TRACK"):
        a = t.attrib
        rb_id = a.get("TrackID", "")
        track = RbTrack(
            rb_id=rb_id,
            path=_location_to_path(a.get("Location", "")),
            title=a.get("Name") or None,
            artist=a.get("Artist") or None,
            album=a.get("Album") or None,
            genre=a.get("Genre") or None,
            bpm=_f(a.get("AverageBpm")) or None,
            musical_key=a.get("Tonality") or None,
            duration_s=_f(a.get("TotalTime")),
            rating=_i(a.get("Rating")),
            play_count=_i(a.get("PlayCount")),
            date_added=a.get("DateAdded") or None,
            last_played=a.get("LastPlayed") or None,
            comment=a.get("Comments") or None,
        )
        lib.tracks.append(track)
        location_to_id[a.get("Location", "")] = rb_id
        for i, m in enumerate(t.iterfind("POSITION_MARK")):
            num = _i(m.get("Num"))
            start = _f(m.get("Start")) or 0.0
            end = _f(m.get("End"))
            color = None
            if m.get("Red") is not None:
                color = "#{:02x}{:02x}{:02x}".format(_i(m.get("Red")) or 0, _i(m.get("Green")) or 0, _i(m.get("Blue")) or 0)
            lib.cues.append(
                RbCue(
                    rb_id=rb_id,
                    kind="hot" if num is not None and num >= 0 else "memory",
                    type=_MARK_TYPES.get(_i(m.get("Type")) or 0, "cue"),
                    num=num if num is not None and num >= 0 else None,
                    start_s=start,
                    end_s=end,
                    name=m.get("Name") or None,
                    color=color,
                    ref=f"xml:cue:{rb_id}:{num}:{start:.3f}:{i}",
                )
            )
        # The XML carries no history list; a play count with a last-played date becomes one play.
        if track.last_played and (track.play_count or 0) > 0:
            lib.plays.append(
                RbPlay(rb_id=rb_id, played_at=track.last_played, set_name=None,
                       ref=f"rekordbox:xml-last-played:{rb_id}:{track.last_played}")
            )

    def walk(node: ET.Element, parent: str | None, trail: str) -> None:
        for pos, child in enumerate(node.iterfind("NODE")):
            name = child.get("Name", "")
            pid = f"xml:{trail}/{name}"
            is_folder = child.get("Type") == "0"
            ids = []
            for tr in child.iterfind("TRACK"):
                key = tr.get("Key", "")
                ids.append(location_to_id.get(key, key) if child.get("KeyType") == "1" else key)
            lib.playlists.append(
                RbPlaylist(id=pid, name=name, parent_id=parent, kind="folder" if is_folder else "playlist",
                           position=pos, track_ids=ids)
            )
            if is_folder:
                walk(child, pid, f"{trail}/{name}")

    root_node = root.find("./PLAYLISTS/NODE")
    if root_node is not None:
        walk(root_node, None, "")
    return lib
