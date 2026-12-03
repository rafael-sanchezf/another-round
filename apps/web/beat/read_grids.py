"""Read Rekordbox's beat grids from copies of its analysis files into one JSON for the harness.

The copies live in data/beat/anlz (copied from ~/Library/Pioneer/rekordbox/share/PIONEER/USBANLZ
while Rekordbox was closed). Never point this at the Pioneer folder itself.

    uv run --python 3.13 --with pyrekordbox python apps/web/beat/read_grids.py
"""
import glob
import json
import pathlib

from pyrekordbox.anlz import AnlzFile

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "data" / "beat" / "anlz"
OUT = ROOT / "data" / "beat" / "grids.json"

out = []
for p in sorted(glob.glob(str(SRC / "**" / "ANLZ0000.DAT"), recursive=True)):
    f = AnlzFile.parse_file(p)
    try:
        path = f.get("path")
        beats, bpms, times = f.get("beat_grid")
    except Exception as e:  # a file with no grid
        print("skip", p, e)
        continue
    out.append({
        "anlz": str(pathlib.Path(p).relative_to(SRC)),
        "path": path,
        "name": path.replace("\\", "/").split("/")[-1],
        "beat": [int(b) for b in beats],
        "bpm": [round(float(b), 2) for b in bpms],
        "t": [round(float(t), 4) for t in times],
    })
OUT.write_text(json.dumps(out))
print(len(out), "grids ->", OUT)
