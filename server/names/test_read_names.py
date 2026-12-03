# /// script
# requires-python = ">=3.11"
# dependencies = ["mutagen>=1.47"]
# ///
"""Tests for read_names.py --file: one file read exactly as the full run reads it, nothing written.

Run:  uv run --script server/names/test_read_names.py

The fake-library tests build a small folder of empty files with hand-written names and need
nothing else. The last test compares --file with data/names/versions.json for every file on this
Mac, and is skipped where that file or the music folder is missing.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "read_names.py"


def load():
    spec = importlib.util.spec_from_file_location("read_names", SCRIPT)
    rn = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rn)
    return rn


def snapshot(*dirs: Path) -> dict:
    return {str(p): (p.stat().st_size, p.stat().st_mtime_ns)
            for d in dirs if d.exists() for p in sorted(d.rglob("*"))}


def fake_library(base: Path) -> tuple[Path, Path]:
    """Two roots shaped like ~/Music/DJ and the Music app, with hand-written names."""
    dj, app = base / "DJ", base / "Music"
    names = [
        "Rekordbox library/Lucas Cash Remixes/Me Rehusoq Master.wav",
        "New, not in Rekordbox/Some Pack/Me Rehusoq Master.mp3",      # twin of the line above
        "New, not in Rekordbox/Singles/Danny Ocean - Me Reh£so (Lucas Cash Remix) 95 BPM.mp3",
        "Rekordbox library/Tusa x Si Se Da (DJ Kisko Mashup).mp3",
        "Rekordbox library/Cancion Inventada Que No Existe (Extended).mp3",
    ]
    for n in names:
        (dj / n).parent.mkdir(parents=True, exist_ok=True)
        (dj / n).write_bytes(b"")
    app.mkdir()
    return dj, app


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


# ---------------------------------------------------------------- tests

def test_cli_reads_and_writes_nothing():
    rn = load()
    with tempfile.TemporaryDirectory() as tmp:
        dj, _ = fake_library(Path(tmp))
        singles = dj / "New, not in Rekordbox" / "Singles"
        f1 = singles / "Danny Ocean - Me Reh£so (Lucas Cash Remix) 95 BPM.mp3"
        f2 = dj / "Rekordbox library" / "Cancion Inventada Que No Existe (Extended).mp3"
        watched = (Path(tmp), rn.OUT_DIR, HERE)
        before = snapshot(*watched)
        p = run_cli("--file", str(f1), "--file", str(f2), "--file", str(Path(tmp) / "missing.mp3"),
                    "--root", str(dj))
        assert snapshot(*watched) == before, "--file wrote something"
        assert p.returncode == 1, (p.returncode, p.stderr)
        lines = [json.loads(x) for x in p.stdout.splitlines()]
        assert len(lines) == 3, p.stdout

        v = lines[0]["version"]
        assert v["name_fixed"] == "Danny Ocean - Me Rehúso (Lucas Cash Remix) 95 BPM"  # accents repaired
        assert v["song_ids"] == ["me-rehuso--danny-ocean"]
        assert (v["kind"], v["made_by"], v["bpm_in_name"]) == ("remix", "Lucas Cash", 95)
        assert set(v) == {"path", "name_fixed", "kind", "made_by", "song_ids", "bpm_in_name", "pack",
                          "confidence", "review"}

        v, new = lines[1]["version"], lines[1]["new_songs"]
        assert v["kind"] == "extended" and v["review"] == "song not identified"
        assert [s["id"] for s in new] == ["cancion-inventada-que-no-existe"]

        assert "error" in lines[2] and lines[2]["path"].endswith("missing.mp3")


def test_same_as_full_run_on_fake_library():
    rn = load()
    with tempfile.TemporaryDirectory() as tmp:
        dj, app = fake_library(Path(tmp))
        rn.ROOTS[:] = [dj, app]
        # The full run's pipeline, as in main().
        r = rn.Reader()
        files = rn.audio_files()
        full = [r.read(p, root, rn.read_tags(p)) for p, root in files]
        rn.take_twins(full, full)
        full = [r.apply_override(v) for v in full]
        one = [rn.read_file(rn.Reader(), p) for p, _ in files]
        for a, b in zip(full, one):
            assert a == b, (a, b)
        twin = next(v for v in one if "Some Pack" in v["path"])
        assert twin["song_ids"] == ["me-rehuso--danny-ocean"], twin  # took its export's reading
        assert twin["made_by"] == "Lucas Cash" and twin["pack"] == "Some Pack"


def test_same_as_versions_json_on_this_mac():
    rn = load()
    out = rn.OUT_DIR / "versions.json"
    if not out.exists() or not rn.ROOTS[0].exists():
        print("  skipped: no data/names/versions.json or no ~/Music/DJ here")
        return
    want = json.loads(out.read_text())["versions"]
    r, files = rn.Reader(), rn.audio_files()
    bad = [v["path"] for v in want if rn.read_file(r, Path(v["path"]), files=files) != v]
    assert not bad, f"{len(bad)} of {len(want)} differ, first: {bad[0]}"
    # A caller that spells the path NFC (the inbox does) still gets the on-disk spelling back.
    nfd = next((v for v in want if v["path"] != rn.nfc(v["path"])), None)
    if nfd:
        assert rn.read_file(r, Path(rn.nfc(nfd["path"])), files=files) == nfd
    print(f"  {len(want)} files read one at a time match versions.json")


if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"ok    {name}")
            except AssertionError as e:
                failed += 1
                print(f"FAIL  {name}: {e}")
    print(f"{failed} failed" if failed else "all pass")
    sys.exit(1 if failed else 0)
