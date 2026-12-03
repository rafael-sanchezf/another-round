# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["numpy>=2"]
# ///
"""Place every song on the map and write data/layout/positions.json and preview.html.

  uv run --script server/layout/place.py            place new songs; every song already placed stays
  uv run --script server/layout/place.py --full     lay out every unpinned song again (after a weight change)
  uv run --script server/layout/place.py pin ID X Y  Rafa's spot for a song (0 to 1); never moved again
  uv run --script server/layout/place.py unpin ID    hand the song back to the model

Songs come from data/names/versions.json, scores from data/layout/song-scores.json, BPM and
Rafa's own placements from data/library.db (read only). Nothing in data/ is committed.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import layoutlib as L  # noqa: E402
from preview import write_preview  # noqa: E402


def collect_pins(prev: dict | None, db_pins: dict) -> dict[str, tuple[float, float]]:
    pins = {}
    if prev:
        for sid, p in prev.get("songs", {}).items():
            if p.get("pinned"):
                pins[sid] = (p["x"], p["y"])
    pins.update(db_pins)  # his latest drag in the app wins
    return pins


def run(full: bool = False, positions_path: Path = L.POSITIONS, preview_path: Path = L.PREVIEW,
        quiet: bool = False) -> dict:
    cfg = L.load_config()
    songs, songs_from = L.load_songs()
    scores_doc = L.load_json(L.SCORES) or {}
    scores = scores_doc.get("songs", {})
    feats = L.build_features(songs, scores, cfg, L.load_bpms())
    prev = L.load_json(positions_path)
    pins = {k: v for k, v in collect_pins(prev, L.load_db_pins()).items() if k in feats.index}
    if full or not prev:
        res = L.layout_full(feats, cfg, pins)
        how = "full layout"
    else:
        res = L.layout_incremental(feats, cfg, prev, pins)
        how = f"{len(res.placed_new)} new songs placed, the rest kept"
    meta = {k: scores_doc.get(k) for k in ("prompt_version", "scored_at", "scored_by")}
    meta["scored"] = int(feats.scored.sum())
    out = L.to_json(res, feats, cfg, pins, songs_from, meta)
    L.LAYOUT_DIR.mkdir(parents=True, exist_ok=True)
    positions_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    counts = Counter()
    vpath = L.VERSIONS
    if vpath.exists():
        for v in json.loads(vpath.read_text(encoding="utf-8")).get("versions", []):
            for sid in v.get("song_ids") or []:
                counts[sid] += 1
    write_preview(preview_path, out, songs, feats, scores, cfg, counts, date.today().isoformat())
    if not quiet:
        unscored = len(songs) - int(feats.scored.sum())
        print(f"{len(songs)} songs from {songs_from}: {how}. {len(pins)} pinned by Rafa.")
        if unscored:
            print(f"{unscored} songs have no AI score yet and sit by their file-name guess: "
                  "run server/layout/score.py")
        for w in out["warnings"]:
            print("Warning:", w)
        print(f"Wrote {positions_path.relative_to(L.REPO)} and {preview_path.relative_to(L.REPO)}")
    return out


def pin(song_id: str, x: float, y: float, positions_path: Path = L.POSITIONS) -> None:
    prev = L.load_json(positions_path)
    if not prev or song_id not in prev["songs"]:
        sys.exit(f"{song_id} is not on the map yet: run place.py first")
    if not (0 <= x <= 1 and 0 <= y <= 1):
        sys.exit("x and y run from 0 to 1")
    prev["songs"][song_id].update(x=round(x, 5), y=round(y, 5), pinned=True, source="rafa")
    positions_path.write_text(json.dumps(prev, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{song_id} pinned at {x:.3f}, {y:.3f}; the model will never move it.")


def unpin(song_id: str, positions_path: Path = L.POSITIONS) -> None:
    prev = L.load_json(positions_path)
    if not prev or song_id not in prev["songs"]:
        sys.exit(f"{song_id} is not on the map")
    del prev["songs"][song_id]  # placed again by the model on the next run
    positions_path.write_text(json.dumps(prev, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{song_id} unpinned; the next run places it again.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="place", choices=["place", "pin", "unpin"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--full", action="store_true", help="lay out every unpinned song again")
    a = ap.parse_args()
    if a.command == "pin":
        if len(a.args) != 3:
            sys.exit("pin ID X Y")
        pin(a.args[0], float(a.args[1]), float(a.args[2]))
    elif a.command == "unpin":
        if len(a.args) != 1:
            sys.exit("unpin ID")
        unpin(a.args[0])
    else:
        run(full=a.full)


if __name__ == "__main__":
    main()
