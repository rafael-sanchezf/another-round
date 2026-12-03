"""Out to Rekordbox: one XML file he loads himself through the rekordbox xml bridge.

Nothing here touches Rekordbox. The file holds:

- Every prepared set, as a playlist inside an "Another Round" folder, in step order.
- Every accepted recipe's markers as hot cues on the file each marker is on.

Pad plan, per track:
- A (Num 0) = the first in point: where this track comes in from the song before. Green.
- B (Num 1) = the first out point: where he leaves this track for the next song. Red.
- More in or out points on the same track take the next free pad, C to H, in time order.
- A pad Rekordbox already uses on that track (from the database copy) is never taken: the marker
  moves to the next free pad. With no pad free it becomes a memory cue, which overwrites nothing.
- Each track also carries the cues Rekordbox already has, unchanged, so a load that replaces a
  track's cues keeps his.

Track fields come from Rekordbox's own record of the track when there is one, so loading the file
rewrites them with what they already were. Location is the file's real path, NFC, which is how
Rekordbox stores paths (checked on the copy, 2026-12-02).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sqlite3
import urllib.parse
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from .paths import REKORDBOX_COPY_DIR, nfc

FOLDER = "Another Round"
PADS = "ABCDEFGH"
IN_RGB = (40, 226, 20)
OUT_RGB = (230, 40, 40)
SAME_SPOT_S = 0.05  # two cues closer than this are the same cue
KIND_NAMES = {"mp3": "MP3 File", "wav": "WAV File", "m4a": "M4A File", "aif": "AIFF File", "aiff": "AIFF File",
              "flac": "FLAC File"}


@dataclass
class ExportReport:
    path: str | None = None
    tracks: int = 0
    playlists: int = 0
    hot_cues: int = 0
    memory_cues: int = 0
    rekordbox_cues_kept: int = 0
    skipped: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class Marker:
    role: str  # in, out
    time_s: float
    name: str


def location(path: str) -> str:
    return "file://localhost" + urllib.parse.quote(nfc(path), safe="/:")


# --- what goes in ---------------------------------------------------------------------------


def _merged(conn: sqlite3.Connection) -> dict[str, str]:
    return {r["id"]: r["merged_into"] for r in conn.execute("SELECT id, merged_into FROM song WHERE merged_into IS NOT NULL")}


def _songs_in(conn: sqlite3.Connection, vid: int) -> set[str]:
    return {r[0] for r in conn.execute("SELECT song_id FROM version_song WHERE version_id=?", (vid,))}


def _only_version(conn: sqlite3.Connection, song_id: str) -> int | None:
    rows = conn.execute("SELECT v.id FROM version v JOIN version_song vs ON vs.version_id = v.id "
                        "WHERE vs.song_id=? AND v.present=1", (song_id,)).fetchall()
    return rows[0][0] if len(rows) == 1 else None


def _set_playlists(conn: sqlite3.Connection, rep: ExportReport, merged: dict[str, str]) -> list[tuple[str, list[int]]]:
    out, names = [], set()
    for s in conn.execute("SELECT id, name FROM dj_set ORDER BY created_at, id").fetchall():
        ids = []
        for t in conn.execute("SELECT * FROM set_step WHERE set_id=? ORDER BY position, id", (s["id"],)):
            vid = t["version_id"]
            if vid is None and t["song_id"]:
                vid = _only_version(conn, merged.get(t["song_id"], t["song_id"]))
                if vid is None:
                    rep.skipped.append(f"set {s['name']!r}, step {t['position'] + 1}: song {t['song_id']!r} has "
                                       "no single file to put in the playlist; pick one in the set")
                    continue
            if vid is not None:
                ids.append(vid)
        name, n = s["name"], 2
        while name in names:
            name, n = f"{s['name']} ({n})", n + 1
        names.add(name)
        out.append((name, ids))
    return out


def _recipe_markers(conn: sqlite3.Connection, rep: ExportReport, merged: dict[str, str]) -> dict[int, list[Marker]]:
    """Version id to its markers. A marker's file is the recipe's own choice, else the file a set
    puts there, else the song's only file."""
    canon = lambda s: merged.get(s, s)  # noqa: E731
    titles = {r["id"]: r["title"] for r in conn.execute("SELECT id, title FROM song")}
    out: dict[int, list[Marker]] = defaultdict(list)
    for r in conn.execute(
        "SELECT r.*, l.from_song_id, l.to_song_id FROM recipe r JOIN link l ON l.id = r.link_id "
        "WHERE r.status = 'accepted' ORDER BY r.id"
    ).fetchall():
        a, b = canon(r["from_song_id"]), canon(r["to_song_id"])
        out_vid, in_vid = r["out_version_id"], r["in_version_id"]
        for t in conn.execute("SELECT set_id, position, version_id FROM set_step WHERE link_id=?", (r["link_id"],)):
            if in_vid is None and t["version_id"] is not None and b in _songs_in(conn, t["version_id"]):
                in_vid = t["version_id"]
            if out_vid is None:
                prev = conn.execute("SELECT version_id FROM set_step WHERE set_id=? AND position=?",
                                    (t["set_id"], t["position"] - 1)).fetchone()
                if prev and prev[0] is not None and a in _songs_in(conn, prev[0]):
                    out_vid = prev[0]
        out_vid = out_vid or _only_version(conn, a)
        in_vid = in_vid or _only_version(conn, b)
        for role, raw, vid, other in (("out", r["out_marker"], out_vid, b), ("in", r["in_marker"], in_vid, a)):
            if not raw:
                continue
            m = json.loads(raw)
            what = f"recipe on link {r['link_id']} ({titles.get(a, a)} into {titles.get(b, b)}), {role} marker"
            if m.get("time_s") is None:
                rep.skipped.append(f"{what}: {m.get('label')!r} has no time, so no cue")
                continue
            if vid is None:
                rep.skipped.append(f"{what}: which file it is on is unknown; set {role}_version_id on the recipe")
                continue
            label = m.get("label")
            name = f"{'In from' if role == 'in' else 'Out to'} {titles.get(other, other)}" + (f": {label}" if label else "")
            out[vid].append(Marker(role, float(m["time_s"]), name[:80]))
    return out


# --- the file -------------------------------------------------------------------------------


def _rekordbox_record(conn: sqlite3.Connection, vid: int) -> tuple[sqlite3.Row | None, list[sqlite3.Row]]:
    rb = conn.execute("SELECT * FROM rekordbox_track WHERE version_id=? ORDER BY rb_id LIMIT 1", (vid,)).fetchone()
    cues = conn.execute(
        "SELECT DISTINCT c.kind, c.type, c.num, c.start_s, c.end_s, c.name, c.color FROM cue c "
        "JOIN rekordbox_track t ON t.rb_id = c.rb_id WHERE t.version_id=? ORDER BY c.start_s", (vid,)).fetchall()
    return rb, cues


def _mark(parent: ET.Element, name: str, start: float, num: int, rgb: tuple[int, int, int] | None = None,
          end: float | None = None, type_: int = 0) -> None:
    attrs = {"Name": name or "", "Type": str(type_), "Start": f"{start:.3f}", "Num": str(num)}
    if end is not None:
        attrs["End"] = f"{end:.3f}"
    if rgb is not None and num >= 0:
        attrs.update({"Red": str(rgb[0]), "Green": str(rgb[1]), "Blue": str(rgb[2])})
    ET.SubElement(parent, "POSITION_MARK", attrs)


_TYPE_NUM = {"cue": 0, "fade-in": 1, "fade-out": 2, "load": 3, "loop": 4}


def _hex_rgb(color: str | None) -> tuple[int, int, int] | None:
    if color and color.startswith("#") and len(color) == 7:
        return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    return None


def _track(conn: sqlite3.Connection, coll: ET.Element, vid: int, markers: list[Marker], rep: ExportReport) -> None:
    v = conn.execute("SELECT * FROM version WHERE id=?", (vid,)).fetchone()
    rb, cues = _rekordbox_record(conn, vid)
    artists = []
    for r in conn.execute("SELECT s.artists FROM version_song vs JOIN song s ON s.id = vs.song_id "
                          "WHERE vs.version_id=? ORDER BY vs.position", (vid,)):
        artists += [a for a in json.loads(r[0] or "[]") if a not in artists]
    attrs = {
        "TrackID": str(vid),
        "Name": (rb["title"] if rb and rb["title"] else None) or v["name_fixed"] or os.path.splitext(v["file_name"])[0],
        "Artist": (rb["artist"] if rb and rb["artist"] else None) or v["tag_artist"] or ", ".join(artists),
        "Album": (rb["album"] if rb else None) or v["tag_album"] or "",
        "Genre": (rb["genre"] if rb else None) or v["tag_genre"] or "",
        "Kind": KIND_NAMES.get(v["format"], f"{(v['format'] or '').upper()} File"),
        "Size": str(v["size_bytes"] or 0),
        "TotalTime": str(int(round(v["duration_s"] or 0))),
        "AverageBpm": f"{v['bpm']:.2f}" if v["bpm"] else "0.00",
        "Tonality": v["musical_key"] or "",
        "Comments": (rb["comment"] if rb else None) or "",
        "Location": location(v["path"]),
    }
    t = ET.SubElement(coll, "TRACK", attrs)

    used: set[int] = set()
    taken: list[tuple[float, str]] = []
    for c in cues:  # Rekordbox's own cues, unchanged
        num = c["num"] if c["kind"] == "hot" and c["num"] is not None else -1
        _mark(t, c["name"] or "", c["start_s"], num, _hex_rgb(c["color"]), c["end_s"], _TYPE_NUM.get(c["type"], 0))
        if num >= 0:
            used.add(num)
        taken.append((c["start_s"], "any"))
        rep.rekordbox_cues_kept += 1

    first = {"in": 0, "out": 1}
    ins = sorted((m for m in markers if m.role == "in"), key=lambda m: m.time_s)
    outs = sorted((m for m in markers if m.role == "out"), key=lambda m: m.time_s)
    for m in ins[:1] + outs[:1] + sorted(ins[1:] + outs[1:], key=lambda m: m.time_s):
        if any(abs(m.time_s - s) < SAME_SPOT_S for s, _ in taken):
            continue  # a cue already sits there
        want = first.pop(m.role, None)
        num = want if want is not None and want not in used else next((p for p in range(8) if p not in used), -1)
        _mark(t, m.name, m.time_s, num, IN_RGB if m.role == "in" else OUT_RGB)
        taken.append((m.time_s, m.role))
        if num >= 0:
            used.add(num)
            rep.hot_cues += 1
        else:
            rep.memory_cues += 1
            rep.warnings.append(f"{attrs['Name']}: all 8 pads in use, {m.name!r} went in as a memory cue")


def old_path_warning(conn: sqlite3.Connection, exported: set[int] | None = None) -> str | None:
    """Rekordbox adds a second copy of a track it knows under another path. Warn while the copy
    still shows his tracks at their old place."""
    if not conn.execute("SELECT 1 FROM rekordbox_track LIMIT 1").fetchone():
        return ("No Rekordbox database copy has been read, so whether Rekordbox still points at old paths is "
                "unknown. Run `djmap copy-rekordbox` and `djmap import` first.")
    rows = conn.execute("SELECT rb_path, version_id FROM rekordbox_track WHERE is_library=1 AND "
                        "match_method != 'exists'").fetchall()
    if not rows:
        return None
    home = str(Path.home())

    def where(p: str) -> str:
        p = "~" + p[len(home):] if p.startswith(home + "/") else p
        return "/".join(p.split("/")[:3])

    folders = sorted({where(r["rb_path"]) for r in rows})
    hit = len({r["version_id"] for r in rows if exported is None or r["version_id"] in exported})
    copies = sorted(REKORDBOX_COPY_DIR.glob("master-*.db"))
    copy = copies[-1].name if copies else "the database copy"
    return (f"Rekordbox still points {len(rows)} tracks at their old place ({', '.join(folders)}), per {copy}; "
            f"{hit} of them are in this file. Relink them in Rekordbox to ~/Music/DJ/Rekordbox library first, "
            "then run `djmap copy-rekordbox` and `djmap import` again. Loading this file before that can add "
            "those tracks to Rekordbox a second time.")


def build(conn: sqlite3.Connection) -> tuple[ET.ElementTree, ExportReport]:
    rep = ExportReport()
    merged = _merged(conn)
    playlists = _set_playlists(conn, rep, merged)
    markers = _recipe_markers(conn, rep, merged)
    order: list[int] = []
    for _, ids in playlists:
        order += [i for i in ids if i not in order]
    order += [i for i in markers if i not in order]

    root = ET.Element("DJ_PLAYLISTS", {"Version": "1.0.0"})
    ET.SubElement(root, "PRODUCT", {"Name": "Another Round", "Version": "0.1", "Company": "dj-map"})
    coll = ET.SubElement(root, "COLLECTION", {"Entries": str(len(order))})
    for vid in order:
        _track(conn, coll, vid, markers.get(vid, []), rep)
    rep.tracks = len(order)

    pl = ET.SubElement(root, "PLAYLISTS")
    top = ET.SubElement(pl, "NODE", {"Type": "0", "Name": "ROOT", "Count": "1"})
    folder = ET.SubElement(top, "NODE", {"Type": "0", "Name": FOLDER, "Count": str(len(playlists))})
    for name, ids in playlists:
        node = ET.SubElement(folder, "NODE", {"Name": name, "Type": "1", "KeyType": "0", "Entries": str(len(ids))})
        for vid in ids:
            ET.SubElement(node, "TRACK", {"Key": str(vid)})
    rep.playlists = len(playlists)

    warning = old_path_warning(conn, set(order))
    if warning:
        rep.warnings.insert(0, warning)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    return tree, rep


def default_path(export_dir: Path) -> Path:
    return export_dir / f"another-round-{dt.date.today().isoformat()}.xml"


def write(conn: sqlite3.Connection, out_path: str | Path) -> ExportReport:
    tree, rep = build(conn)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    tree.write(out, encoding="UTF-8", xml_declaration=True)
    rep.path = str(out)
    return rep
