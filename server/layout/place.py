# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["numpy>=2"]
# ///
"""Place every song on the map and write data/layout/positions.json and preview.html.

  uv run --script server/layout/place.py            place new songs; every song already placed stays
  uv run --script server/layout/place.py --full     lay out every unpinned song again (after a weight change)
  uv run --script server/layout/place.py pin ID X Y  Rafa's spot for a song (0 to 1); never moved again
  uv run --script server/layout/place.py unpin ID    hand the song back to the model
  add --v2 to any of these for map v2 (config-v2.toml: open genre list, reggaeton as a river),
  which reads and writes only its own -v2 files

  For another program (the inbox): --versions, --scores, --positions, --neighbours, --preview (and
  for v2 --positions-es, --preview-es) point it at other files; --only SONG_ID places one new song
  onto an existing map and moves nothing already there:
  uv run --script server/layout/place.py --only new-song-id --versions V.json --scores S.json --positions P.json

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


NEIGHBOURS = 10
CONFIG_V2 = Path(__file__).resolve().parent / "config-v2.toml"


def paths(cfg: dict, **override: Path | None) -> dict[str, Path]:
    """Where a map version reads and writes: a flag wins, then config [files], then v1's defaults."""
    f = cfg.get("files") or {}
    pick = lambda key, default: L.REPO / f[key] if key in f else default  # noqa: E731
    out = {
        "versions": L.VERSIONS,
        "scores": pick("scores", L.SCORES),
        "positions": pick("positions", L.POSITIONS),
        "neighbours": pick("neighbours", L.LAYOUT_DIR / "neighbours.json"),
        "preview": pick("preview", L.PREVIEW),
        "positions_es": pick("positions_es", L.LAYOUT_DIR / "positions-es.json"),
        "preview_es": pick("preview_es", L.LAYOUT_DIR / "preview-es.html"),
    }
    out.update({k: Path(v) for k, v in override.items() if v is not None})
    return out


def shown(path: Path) -> str:
    try:
        return str(Path(path).resolve().relative_to(L.REPO))
    except ValueError:
        return str(path)


def keep_only(songs: list, prev: dict | None, only: list[str] | None) -> list:
    """One-song mode: the songs already on the map plus the named new ones; any other new song waits."""
    if not only:
        return songs
    if not prev:
        sys.exit("--only places songs onto an existing map: run once without it first")
    known = {s.id for s in songs}
    missing = [o for o in only if o not in known]
    if missing:
        sys.exit(f"not in the songs file: {', '.join(missing)}")
    return [s for s in songs if s.id in prev["songs"] or s.id in only]


def run(full: bool = False, config: Path = L.CONFIG, quiet: bool = False,
        positions_path: Path | None = None, preview_path: Path | None = None,
        neighbours_path: Path | None = None, versions_path: Path | None = None,
        scores_path: Path | None = None, only: list[str] | None = None) -> dict:
    cfg = L.load_config(config)
    fp = paths(cfg, positions=positions_path, preview=preview_path, neighbours=neighbours_path,
               versions=versions_path, scores=scores_path)
    positions_path, preview_path, neighbours_path = fp["positions"], fp["preview"], fp["neighbours"]
    if only and full:
        sys.exit("--only and --full do not go together: --only never moves a song already placed")
    songs, songs_from = L.load_songs(fp["versions"])
    prev = L.load_json(positions_path)
    songs = keep_only(songs, prev, only)
    scores_doc = L.load_json(fp["scores"]) or {}
    scores = scores_doc.get("songs", {})
    feats = L.build_features(songs, scores, cfg, L.load_bpms())
    # His drags in the app are stored in v1's space; another map version keeps its own pins.
    db_pins = L.load_db_pins() if cfg.get("pins_from_library_db", True) else {}
    pins = {k: v for k, v in collect_pins(prev, db_pins).items() if k in feats.index}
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
    near = L.nearest(res.D, NEIGHBOURS)
    neighbours = {
        "model": cfg["model"],
        "about": "each song's nearest songs in the full song space (not on the 2D map), closest "
                 "first, with their distance from 0 (same) to 1. Axes: docs/research/map-layout-2026-12-02.md",
        "scores": shown(fp["scores"]),
        "songs": {sid: [[feats.ids[j], round(float(res.D[i, j]), 4)] for j in near[i]]
                  for i, sid in enumerate(feats.ids)},
    }
    if neighbours_path is not None:
        neighbours_path.write_text(json.dumps(neighbours, ensure_ascii=False, indent=1), encoding="utf-8")
    counts = Counter()
    vpath = fp["versions"]
    if vpath.exists():
        for v in json.loads(vpath.read_text(encoding="utf-8")).get("versions", []):
            for sid in v.get("song_ids") or []:
                counts[sid] += 1
    write_preview(preview_path, out, songs, feats, scores, cfg, counts, date.today().isoformat(),
                  {sid: [feats.ids[j] for j in near[i][:5]] for i, sid in enumerate(feats.ids)})
    if not quiet:
        unscored = len(songs) - int(feats.scored.sum())
        print(f"{len(songs)} songs from {songs_from}: {how}. {len(pins)} pinned by Rafa.")
        if unscored:
            print(f"{unscored} songs have no AI score yet and sit by their file-name guess: "
                  "run server/layout/score.py")
        qk = out["quality"]
        print(f"2D distortion: of each song's 10 nearest songs in the full space, "
              f"{qk['true_10_in_screen_10']['kept']:.0%} are also its 10 nearest on screen "
              f"({qk['true_10_in_screen_10']['by_chance']:.0%} by chance) and "
              f"{qk['true_10_in_screen_30']['kept']:.0%} are within its 30 nearest.")
        for w in out["warnings"]:
            print("Warning:", w)
        if out.get("eras"):
            e = out["eras"]
            print(f"On the river: {e['from_score']} songs at their scored year, {e['blend']} low-confidence "
                  f"years pulled toward their nearest songs, {e['neighbours']} with no year placed by them.")
        print(f"Wrote {shown(positions_path)}, {neighbours_path.name} and {shown(preview_path)}")
    return out


def run_v2(full: bool = False, config: Path = CONFIG_V2, quiet: bool = False, only: list[str] | None = None,
           **override: Path | None) -> dict:
    """Map v2: songs on the wheel the data chose, files as satellites, an English-free map beside it.
    override: versions, scores, positions, neighbours, preview, positions_es, preview_es paths."""
    import copy

    import numpy as np

    base_cfg = L.load_config(config)
    fp = paths(base_cfg, **override)
    if only and full:
        sys.exit("--only and --full do not go together: --only never moves a song already placed")
    songs, songs_from = L.load_songs(fp["versions"])
    songs = keep_only(songs, L.load_json(fp["positions"]), only)
    doc = L.load_json(fp["scores"]) or {}
    sscores, vscores = doc.get("songs", {}), doc.get("versions", {})
    if only:  # files of songs still waiting stay off the map too
        keep_ids = {s.id for s in songs}
        vscores = {k: v for k, v in vscores.items() if set(v.get("song_ids") or []) <= keep_ids}
    bpms, vbpms = L.load_bpms(), L.load_version_bpms()
    counts = Counter(s for v in vscores.values() for s in v.get("song_ids") or [])
    cutoff = base_cfg.get("english", {}).get("cutoff", 0.5)
    report = {}

    def one_map(cfg0: dict, song_list: list, vsc: dict, pos_path: Path, preview_path: Path, tag: str,
                neighbours_path: Path | None) -> dict:
        cfg = copy.deepcopy(cfg0)
        gids = [g["id"] for g in cfg["genres"]]
        sf = L.build_features(song_list, sscores, cfg, bpms)
        vf = L.build_version_features(vsc, sf, cfg, vbpms)
        allf = L.concat_features(sf, vf)
        cfg.setdefault("genre_affinity", {})
        if cfg["genre_affinity"].get("from") == "data":
            cfg["genre_affinity"]["_K"] = L.data_affinity(allf.genre).tolist()
        prev = L.load_json(pos_path)
        if full or not prev:
            cfg = L.resolve_wheel(sf, L.distances(sf, cfg), cfg)
            sf = L.build_features(song_list, sscores, cfg, bpms)  # genre columns in wheel order
            vf = L.build_version_features(vsc, sf, cfg, vbpms)
            allf = L.concat_features(sf, vf)
            if cfg["genre_affinity"].get("from") == "data":
                cfg["genre_affinity"]["_K"] = L.data_affinity(allf.genre).tolist()
            res = L.layout_full(sf, cfg, {})
            how = "full layout"
        else:
            cfg = L.wheel_from_saved(cfg, prev)
            sf = L.build_features(song_list, sscores, cfg, bpms)
            vf = L.build_version_features(vsc, sf, cfg, vbpms)
            allf = L.concat_features(sf, vf)
            if cfg["genre_affinity"].get("from") == "data":
                cfg["genre_affinity"]["_K"] = L.data_affinity(allf.genre).tolist()
            pins = {k: (v["x"], v["y"]) for k, v in prev["songs"].items() if v.get("pinned")}
            res = L.layout_incremental(sf, cfg, prev, pins)
            how = f"{len(res.placed_new)} new songs placed, the rest kept"
        D_all = L.distances(allf, cfg)
        sats = L.place_versions(res, sf, vf, vsc, D_all, cfg)
        if prev and not full:  # a file already drawn keeps its spot, like a song
            for pth, old in (prev.get("versions") or {}).items():
                if pth in sats:
                    sats[pth] = old
        meta = {k: doc.get(k) for k in ("prompt_version", "scored_at", "scored_by", "genre_set")}
        out = L.to_json(res, sf, cfg, {}, songs_from, meta)
        for i, sid in enumerate(sf.ids):
            out["songs"][sid]["english"] = None if np.isnan(sf.english[i]) else round(float(sf.english[i]), 2)
        out["versions"] = sats
        # distortion over songs and files together, files at their satellite spots
        X_all = np.vstack([res.X, np.array([[sats[pth]["x"], sats[pth]["y"]] for pth in vf.ids], dtype=float).reshape(-1, 2)])
        reg_all = copy.copy(res.regions)
        reg_all.first = np.concatenate([res.regions.first, np.argmax(vf.genre, axis=1)])
        out["quality_with_files"] = L.neighbour_quality(D_all, X_all, reg_all)
        pos_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        near = L.nearest(D_all, NEIGHBOURS)
        if neighbours_path is not None:
            neighbours_path.write_text(json.dumps({
                "model": cfg["model"],
                "about": "each song's and file's nearest songs and files in the full space (not the 2D map), "
                         "closest first, distance 0 (same) to 1",
                "items": {x: [[allf.ids[j], round(float(D_all[i, j]), 4)] for j in near[i]]
                          for i, x in enumerate(allf.ids)}}, ensure_ascii=False, indent=1), encoding="utf-8")
        write_preview(preview_path, out, song_list, sf, sscores, cfg, counts, date.today().isoformat(),
                      {sid: [allf.ids[j] for j in near[i][:5] if j < len(sf.ids)] for i, sid in enumerate(sf.ids)},
                      extra=dict(vf=vf, vscores=vsc, D_all=D_all, allf=allf, cutoff=cutoff, tag=tag))
        report[tag] = {"how": how, "songs": len(sf.ids), "files": len(vf.ids), "quality": out["quality"],
                       "quality_with_files": out["quality_with_files"],
                       "order": [g["name"] for g in cfg["genres"]], "order_from": cfg.get("order_from"),
                       "warnings": out["warnings"], "eras": out.get("eras"),
                       "moved": float(np.median([v["moved"] for v in sats.values()])) / max(res.gap, 1e-9)}
        return dict(cfg=cfg, res=res, sf=sf, out=out)

    full_map = one_map(base_cfg, songs, vscores, fp["positions"], fp["preview"], "all", fp["neighbours"])

    # Spanish only: no English songs or files, no English-only genre, laid out on its own
    es_cfg = copy.deepcopy(base_cfg)
    es_cfg["genres"] = [g for g in es_cfg["genres"] if not g.get("english_only")]
    es_cfg["order"] = [g for g in es_cfg.get("order", []) if g in {x["id"] for x in es_cfg["genres"]}]
    es_ids = {sid for sid, sc in sscores.items() if sc.get("english", 0) < cutoff}
    es_songs = [s for s in songs if s.id in es_ids]
    es_files = {pth: v for pth, v in vscores.items() if v.get("english", 0) < cutoff}
    one_map(es_cfg, es_songs, es_files, fp["positions_es"], fp["preview_es"], "spanish", None)

    # Calibration: Rafa's examples, placed as if new on the full map, never saved into it
    cal = doc.get("calibration") or {}
    if cal:
        cfg = full_map["cfg"]
        extra_songs = songs + [L.Song(id=k, title=v["title"], artists=v["artists"]) for k, v in cal.items()]
        sf = L.build_features(extra_songs, {**sscores, **cal}, cfg, bpms)
        res = L.layout_incremental(sf, cfg, full_map["out"], {})
        gids = [g["id"] for g in cfg["genres"]]
        D = res.D
        report["calibration"] = {}
        for k in cal:
            i = sf.index[k]
            kind, a, b = L.classify(sf.genre[i], cfg["map"]["between_min"])
            nearest = [sf.ids[j] for j in np.argsort(D[i], kind="stable")[1:6]]
            report["calibration"][k] = {
                "between": [gids[a], gids[b]] if kind == L.BETWEEN else None, "first": gids[a],
                "x": round(float(res.X[i, 0]), 4), "y": round(float(res.X[i, 1]), 4), "nearest": nearest}
        full_map["out"]["calibration"] = report["calibration"]
        fp["positions"].write_text(json.dumps(full_map["out"], ensure_ascii=False, indent=1), encoding="utf-8")

    if not quiet:
        for tag in ("all", "spanish"):
            r = report[tag]
            q, qf = r["quality"], r["quality_with_files"]
            print(f"[{tag}] {r['songs']} songs, {r['files']} files: {r['how']}. Wheel: {' > '.join(r['order'])} "
                  f"({r['order_from']}).")
            print(f"[{tag}] of each song's 10 nearest, {q['true_10_in_screen_10']['kept']:.0%} stay its 10 nearest on "
                  f"screen and {q['true_10_in_screen_30']['kept']:.0%} within 30 (chance "
                  f"{q['true_10_in_screen_10']['by_chance']:.0%}, {q['true_10_in_screen_30']['by_chance']:.0%}); "
                  f"with files: {qf['true_10_in_screen_10']['kept']:.0%} and {qf['true_10_in_screen_30']['kept']:.0%}. "
                  f"Median file moved {r['moved']:.1f} dot gaps from its song.")
            for w in r["warnings"]:
                print(f"[{tag}] Warning:", w)
        for k, c in (report.get("calibration") or {}).items():
            print(f"[calibration] {k}: between {c['between']}, nearest {', '.join(c['nearest'][:3])}")
        print(f"Wrote {shown(fp['positions'])}, {fp['neighbours'].name}, {fp['preview'].name}, "
              f"{fp['positions_es'].name}, {fp['preview_es'].name}")
    return report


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
    ap.add_argument("--v2", action="store_true", help="map v2: open genre list, reggaeton as a river")
    ap.add_argument("--only", action="append", metavar="SONG_ID",
                    help="place just this new song (repeatable); every song already on the map stays put "
                         "and other new songs wait")
    for name, what in (("versions", "the songs file (versions.json) to read"),
                       ("scores", "the scores file to read"),
                       ("positions", "the positions file to read and write"),
                       ("neighbours", "the neighbours file to write"),
                       ("preview", "the preview page to write"),
                       ("positions-es", "v2: the Spanish-only positions file"),
                       ("preview-es", "v2: the Spanish-only preview page")):
        ap.add_argument(f"--{name}", type=Path, help=what)
    a = ap.parse_args()
    io = {"versions": a.versions, "scores": a.scores, "positions": a.positions, "neighbours": a.neighbours,
          "preview": a.preview, "positions_es": a.positions_es, "preview_es": a.preview_es}
    config = CONFIG_V2 if a.v2 else L.CONFIG
    positions = paths(L.load_config(config), positions=a.positions)["positions"]
    if a.command == "pin":
        if len(a.args) != 3:
            sys.exit("pin ID X Y")
        pin(a.args[0], float(a.args[1]), float(a.args[2]), positions)
    elif a.command == "unpin":
        if len(a.args) != 1:
            sys.exit("unpin ID")
        unpin(a.args[0], positions)
    elif a.v2:
        run_v2(full=a.full, only=a.only, **io)
    else:
        run(full=a.full, config=config, only=a.only, positions_path=a.positions, preview_path=a.preview,
            neighbours_path=a.neighbours, versions_path=a.versions, scores_path=a.scores)


if __name__ == "__main__":
    main()
