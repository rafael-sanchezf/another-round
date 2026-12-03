# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["pyrekordbox>=0.5,<0.6"]
# ///
"""Gather what the recipe drafts need into one file, data/recipes/inputs.json.

    uv run --script server/recipes/gather.py               # read the API and the copies
    uv run --script server/recipes/gather.py --copy-anlz   # first refresh the analysis copies

Reads, never writes, everything outside data/recipes/:
- the library API on port 8421: songs, his links, mashup lines, each song's files and nearest songs;
- the newest master.db copy in data/rekordbox/ (pyrekordbox): each track's analysis file and key;
- data/library.db, read only: which Rekordbox track is which file (the server's own match);
- copies of Rekordbox's analysis files in data/recipes/anlz/: beat grid (PQTZ), phrases (PSSI),
  cue points (PCO2).

--copy-anlz copies the .DAT and .EXT files out of Rekordbox's share folder, and refuses while
Rekordbox is running. Nothing else here touches ~/Library/Pioneer.

The output is sorted and carries no clock time, so the same library gives the same file.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sqlite3
import statistics
import subprocess
import sys
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
OUT_DIR = DATA / "recipes"
ANLZ = OUT_DIR / "anlz"
PIONEER_SHARE = Path.home() / "Library/Pioneer/rekordbox/share/PIONEER/USBANLZ"
API = "http://localhost:8421"
MUSIC = Path.home() / "Music"

# Phrase names by mood, from Deep Symmetry's "DJ Link Ecosystem Analysis", song structure (PSSI),
# checked 2026-12-02: https://djl-analysis.deepsymmetry.org/rekordbox-export-analysis/anlz.html
# Low mood reuses numbers: Rekordbox makes no distinction between 2, 3 and 4 (all Verse 1).
MOODS = {1: "high", 2: "mid", 3: "low"}
PHRASES = {
    "high": {1: "Intro", 2: "Up", 3: "Down", 5: "Chorus", 6: "Outro"},
    "mid": {1: "Intro", 2: "Verse 1", 3: "Verse 2", 4: "Verse 3", 5: "Verse 4", 6: "Verse 5",
            7: "Verse 6", 8: "Bridge", 9: "Chorus", 10: "Outro"},
    "low": {1: "Intro", 2: "Verse 1", 3: "Verse 1", 4: "Verse 1", 5: "Verse 2", 6: "Verse 2",
            7: "Verse 2", 8: "Bridge", 9: "Chorus", 10: "Outro"},
}
PADS = "ABCDEFGH"


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


def rekordbox_running() -> bool:
    return subprocess.run(["pgrep", "-i", "rekordbox"], capture_output=True).returncode == 0


def copy_anlz() -> int:
    if rekordbox_running():
        sys.exit("Rekordbox is running: quit it, then copy. Nothing copied.")
    n = 0
    for src in sorted(PIONEER_SHARE.rglob("ANLZ0000.*")):
        if src.suffix not in (".DAT", ".EXT"):
            continue
        dest = ANLZ / src.relative_to(PIONEER_SHARE)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        n += 1
    return n


def get(path: str):
    with urllib.request.urlopen(API + path, timeout=10) as r:
        return json.load(r)


def folder_of(path: str) -> str:
    """Where a file sits, said without his home folder: "Rekordbox library", "New, not in Rekordbox/Singles"."""
    p = Path(nfc(path))
    for base in (MUSIC / "DJ", MUSIC):
        try:
            rel = p.parent.relative_to(base)
            return str(rel) if str(rel) != "." else base.name
        except ValueError:
            continue
    return p.parent.name


# --- Rekordbox ------------------------------------------------------------------------------


def newest_master_copy() -> Path:
    copies = sorted((DATA / "rekordbox").glob("master-*.db"))
    if not copies:
        sys.exit("No master.db copy in data/rekordbox/: run `uv run djmap copy-rekordbox` in server/.")
    return copies[-1]


def read_master(copy: Path) -> dict[str, dict]:
    """Rekordbox track id -> analysis file and key, from the copy (never the original)."""
    if "Library/Pioneer" in str(copy.resolve()):
        raise ValueError("read a copy of master.db, never the original")
    import pyrekordbox.masterdb.database as rbdb

    rbdb.get_config = lambda *a, **k: {}  # read nothing outside the copy's folder
    db = rbdb.MasterDatabase(path=str(copy), db_dir=str(copy.parent), unlock=True)
    try:
        out = {}
        for c in db.get_content().all():
            out[str(c.ID)] = {
                "anlz": (c.AnalysisDataPath or "").removeprefix("/PIONEER/USBANLZ/") or None,
                "key": c.Key.ScaleName if c.Key else None,
            }
        return out
    finally:
        db.close()


def read_track_versions() -> dict[str, int]:
    """Rekordbox track id -> version id, as the library server matched them. Read only."""
    conn = sqlite3.connect(f"file:{DATA / 'library.db'}?mode=ro", uri=True)
    try:
        return {rb: vid for rb, vid in conn.execute(
            "SELECT rb_id, version_id FROM rekordbox_track WHERE version_id IS NOT NULL")}
    finally:
        conn.close()


def read_analysis(rel: str) -> dict | None:
    """Beat grid, phrases and cues for one track, from the copies in data/recipes/anlz/."""
    from pyrekordbox.anlz import AnlzFile

    dat = ANLZ / rel
    ext = dat.with_suffix(".EXT")
    if not dat.exists():
        return None
    a = AnlzFile.parse_file(str(dat))
    try:
        nums, bpms, times = a.get("beat_grid")  # beat in bar 1-4, BPM, seconds (pyrekordbox converts)
    except Exception:
        return None
    nums = [int(x) for x in nums]
    times = [float(t) for t in times]
    bpms = [float(b) for b in bpms]
    if not times:
        return None
    downbeats = [i for i, n in enumerate(nums) if n == 1]  # 0-based beat indices
    grid = {
        "bpm": round(statistics.median(bpms), 2),
        "variable": (max(bpms) - min(bpms)) > 0.5,
        "beats": len(times),
        "first_beat_s": round(times[0], 3),
        "last_beat_s": round(times[-1], 3),
        "downbeats_s": [round(times[i], 3) for i in downbeats],
    }

    def bar_of(beat1: int) -> int:
        """1-based bar holding a 1-based grid beat (0 for a pickup before the first downbeat)."""
        return sum(1 for i in downbeats if i <= beat1 - 1)

    def time_of(beat1: int) -> float | None:
        return round(times[beat1 - 1], 3) if 1 <= beat1 <= len(times) else None

    phrases = None
    cues = []
    if ext.exists():
        e = AnlzFile.parse_file(str(ext))
        tags = {t.type: t for t in e.tags}
        if "PSSI" in tags:
            c = tags["PSSI"].content
            mood = MOODS.get(int(c.mood))
            names = PHRASES.get(mood, {})
            entries = sorted(c.entries, key=lambda x: int(x.beat))
            end_beat = int(c.end_beat)
            plist = []
            for i, x in enumerate(entries):
                start = int(x.beat)
                stop = int(entries[i + 1].beat) if i + 1 < len(entries) else end_beat
                plist.append({
                    "name": names.get(int(x.kind), f"Phrase {int(x.kind)}"),
                    "kind": int(x.kind),
                    "beat": start,
                    "bar": bar_of(start),
                    "on_downbeat": (start - 1) in set(downbeats),
                    "time_s": time_of(start),
                    "beats": stop - start,
                    "fill": bool(x.fill),
                })
            phrases = {
                "mood": mood,
                "end_beat": end_beat,
                "end_bar": bar_of(end_beat),
                "end_s": time_of(end_beat),
                "list": plist,
            }
        if "PCO2" in tags:
            for t in e.tags:
                if t.type != "PCO2":
                    continue
                for q in t.content.entries:
                    hot = int(q.hot_cue)
                    cues.append({
                        "kind": "hot" if hot else "memory",
                        "pad": PADS[hot - 1] if 1 <= hot <= len(PADS) else None,
                        "time_s": round(int(q.time) / 1000, 3),
                        "loop_end_s": round(int(q.loop_time) / 1000, 3) if int(q.type) == 2 else None,
                    })
    cues.sort(key=lambda q: (q["time_s"], q["kind"], q["pad"] or ""))
    return {"grid": grid, "phrases": phrases, "cues": cues}


# --- gather ---------------------------------------------------------------------------------


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--copy-anlz", action="store_true", help="refresh data/recipes/anlz first")
    ap.add_argument("--out", type=Path, default=OUT_DIR / "inputs.json")
    args = ap.parse_args()

    if args.copy_anlz:
        print("copied", copy_anlz(), "analysis files")

    health = get("/api/health")
    lib = get("/api/library")
    songs, versions, neighbours = {}, {}, {}
    for s in sorted(lib["songs"], key=lambda s: s["id"]):
        detail = get(f"/api/songs/{s['id']}")
        vids = []
        for group in detail.get("versions_by_kind", []):
            for v in group["versions"]:
                vids.append(v["id"])
                versions[str(v["id"])] = {
                    "id": v["id"],
                    "name": v.get("name"),
                    "kind": v.get("kind"),
                    "made_by": v.get("made_by"),
                    "bpm": v.get("bpm"),
                    "key": v.get("key"),
                    "duration_s": v.get("duration_s"),
                    "in_rekordbox": bool(v.get("in_rekordbox")),
                    "present": bool(v.get("present", True)),
                    "folder": folder_of(v.get("path", "")),
                    "song_ids": [x["id"] for x in v.get("songs", [])],
                    "analysis": None,
                }
        songs[s["id"]] = {
            "title": s["title"], "artists": s.get("artists") or [], "style": s.get("style"),
            "year": s.get("year"), "bpm": s.get("bpm"), "key": s.get("key"),
            "versions": sorted(set(vids)),
        }
        nb = get(f"/api/songs/{s['id']}/neighbours?limit=5")
        neighbours[s["id"]] = [{"id": n["id"], "distance": n["distance"]} for n in nb.get("neighbours", [])]

    copy = newest_master_copy()
    master = read_master(copy)
    track_version = read_track_versions()
    for rb_id, vid in sorted(track_version.items()):
        v = versions.get(str(vid))
        m = master.get(rb_id)
        if v is None or m is None or not m["anlz"]:
            continue
        a = read_analysis(m["anlz"])
        if a is None:
            continue
        a["rb_id"] = rb_id
        a["key"] = m["key"]
        v["analysis"] = a

    out = {
        "schema": "recipe-inputs/1",
        "library_import": health.get("last_import"),
        "rekordbox_copy": copy.name,
        "anlz_copied": (ANLZ / "COPIED_AT.txt").read_text().strip() if (ANLZ / "COPIED_AT.txt").exists() else None,
        "songs": songs,
        "versions": dict(sorted(versions.items(), key=lambda kv: int(kv[0]))),
        "links": sorted(({"id": l["id"], "from_song_id": l["from_song_id"], "to_song_id": l["to_song_id"]}
                         for l in lib.get("links", [])), key=lambda l: l["id"]),
        "implied_links": sorted(({"from_song_id": l["from_song_id"], "to_song_id": l["to_song_id"],
                                  "kind": l["kind"], "version_ids": sorted(l["version_ids"])}
                                 for l in lib.get("implied_links", [])),
                                key=lambda l: (l["from_song_id"], l["to_song_id"])),
        "neighbours": neighbours,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    with_grid = sum(1 for v in versions.values() if v["analysis"])
    with_phr = sum(1 for v in versions.values() if v["analysis"] and v["analysis"]["phrases"])
    print(f"{len(songs)} songs, {len(versions)} files, {with_grid} with a beat grid, "
          f"{with_phr} with phrases -> {args.out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
