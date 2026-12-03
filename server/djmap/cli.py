"""djmap import | serve | copy-rekordbox | report"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import paths


def _cmd_copy(args) -> int:
    from .rekordbox import RekordboxRunning, copy_master

    try:
        dest = copy_master(Path(args.dest))
    except RekordboxRunning as e:
        print(e, file=sys.stderr)
        return 1
    print(dest)
    return 0


def _latest_copy() -> Path | None:
    copies = sorted(paths.REKORDBOX_COPY_DIR.glob("master-*.db"))
    return copies[-1] if copies else None


def _cmd_import(args) -> int:
    from . import importer, rekordbox
    from .db import connect

    lib = None
    if args.rekordbox_xml:
        lib = rekordbox.read_xml(args.rekordbox_xml)
    elif not args.no_rekordbox:
        copy = Path(args.rekordbox_db) if args.rekordbox_db else _latest_copy()
        if copy is None:
            print("No copy of master.db in data/rekordbox/. Run `djmap copy-rekordbox` first, "
                  "or pass --rekordbox-xml.", file=sys.stderr)
            return 1
        lib = rekordbox.read_masterdb(copy)
    conn = connect(args.db)
    roots = [Path(r) for r in args.root] if args.root else paths.MUSIC_ROOTS
    report = importer.run(conn, roots=roots, names_path=Path(args.names), move_log_path=Path(args.move_log),
                          rekordbox=lib, positions_path=Path(args.positions))
    d = report.as_dict()
    if args.json:
        print(json.dumps(d, indent=2, ensure_ascii=False, default=str))
        return 0
    print(f"files: {d['files_scanned']} scanned, {d['files_new']} new, {d['files_gone']} gone, "
          f"{len(d['tag_errors'])} unreadable tags")
    print(f"names file: {d['names_file'] or 'not found, files shown under their own names'}")
    if d["names_file"]:
        print(f"  {d['songs']} songs, {d['names_versions_matched']} versions matched, "
              f"{len(d['names_versions_missing_on_disk'])} listed but not on disk, {len(d['names_problems'])} problems")
    if lib is not None:
        print(f"rekordbox ({d['rekordbox_source']}): {d['rekordbox_tracks']} tracks, "
              f"{d['rekordbox_own_sounds']} are its own sampler/demo sounds")
        print(f"  matched: {d['rekordbox_matched']}")
        print(f"  unmatched: {len(d['rekordbox_unmatched'])}; two tracks on one file: {len(d['rekordbox_shared_files'])}")
        print(f"  cues {d['cues']}, playlists {d['playlists']}, plays added {d['plays_added']}")
    print(f"corrections applied: {d['corrections_applied']}")
    pos = d["positions"]
    if pos.get("file"):
        print(f"positions: {pos['written']} written, {pos['kept_his']} of his kept, "
              f"{pos['unknown_songs']} for unknown songs, {len(pos['problems'])} problems")
    else:
        print("positions: no layout file yet")
    return 0


def _cmd_serve(args) -> int:
    import uvicorn

    from .api import create_app

    uvicorn.run(create_app(args.db), host=args.host, port=args.port, log_level="info")
    return 0


def _cmd_report(args) -> int:
    from .db import connect

    conn = connect(args.db)
    rows = conn.execute(
        "SELECT rb_id, title, rb_path, match_method FROM rekordbox_track WHERE is_library=1 AND version_id IS NULL "
        "ORDER BY rb_path").fetchall()
    print(f"{len(rows)} Rekordbox tracks with no file found:")
    for r in rows:
        print(f"  [{r['match_method']}] {r['rb_path']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="djmap")
    ap.add_argument("--db", default=str(paths.LIBRARY_DB), help="library database (default data/library.db)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("copy-rekordbox", help="copy master.db into data/rekordbox/ (Rekordbox must be closed)")
    c.add_argument("--dest", default=str(paths.REKORDBOX_COPY_DIR))
    c.set_defaults(fn=_cmd_copy)

    i = sub.add_parser("import", help="scan files, read names and Rekordbox, apply corrections")
    src = i.add_mutually_exclusive_group()
    src.add_argument("--rekordbox-db", help="a COPY of master.db (default: newest in data/rekordbox/)")
    src.add_argument("--rekordbox-xml", help="rekordbox.xml from File > Export Collection in xml format")
    src.add_argument("--no-rekordbox", action="store_true")
    i.add_argument("--names", default=str(paths.NAMES_FILE))
    i.add_argument("--move-log", default=str(paths.MOVE_LOG))
    i.add_argument("--positions", default=str(paths.POSITIONS_FILE), help="map layout to load into placement")
    i.add_argument("--root", action="append", help="music folder to scan (repeatable)")
    i.add_argument("--json", action="store_true", help="print the full report as JSON")
    i.set_defaults(fn=_cmd_import)

    s = sub.add_parser("serve", help="run the API")
    s.add_argument("--host", default="0.0.0.0")
    s.add_argument("--port", type=int, default=8421)
    s.set_defaults(fn=_cmd_serve)

    r = sub.add_parser("report", help="Rekordbox tracks with no file found")
    r.set_defaults(fn=_cmd_report)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
