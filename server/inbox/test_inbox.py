# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["pytest>=8", "mutagen>=1.47", "numpy>=2", "anthropic>=0.80"]
# ///
"""Tests for the inbox. Run: uv run --script server/inbox/test_inbox.py

Rafa's real names, scores and positions files and library.db are read and never written: every test
writes into a temporary folder, the end-to-end test imports into a copy of library.db, and the music
is one-second sine tones with realistic names. No model is called: fake_claude.py stands in for
`claude -p`, with hand-written answers.
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import sqlite3
import struct
import sys
import wave
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import inbox as I  # noqa: E402
from claude_cli import ClaudeCLI, NotLoggedIn, clean_env  # noqa: E402

FAKE = str(HERE / "fake_claude.py")
LATIN = "Bad Bunny - DtMF.wav"
MASHUP = "Tití Me Preguntó X Gasolina (DJ Nico Mashup).wav"
HOUSE = "Calvin Harris & Ellie Goulding - Miracle (Extended House Remix).wav"
# Hand-written stand-in answers (not a model call), so the test places songs where they belong.
# Each title or file has one answer per map version; the stand-in picks the one for the schema asked.
ANSWERS = {
    "DtMF": [{"genre": {"new": 0.85, "salsa": 0.15}, "year": 2025, "energy": 0.6, "mood": 0.55,
              "scene": "Puerto Rico", "confidence": "high", "why": "", "artists_guess": ["Bad Bunny"]},
             {"genre": {"reggaeton": 0.85, "salsa": 0.15}, "english": 0.0}],
    "Miracle": [{"genre": {"open": 1.0}, "year": 2023, "energy": 0.85, "mood": 0.7, "scene": "UK",
                 "confidence": "high", "why": "", "artists_guess": []},
                {"genre": {"edm": 1.0}, "english": 1.0}],
    "Bad Bunny - DtMF": [{"genre": {"reggaeton": 0.85, "salsa": 0.15}, "energy": 0.6}],
    "Calvin Harris & Ellie Goulding - Miracle (Extended House Remix)": [{"genre": {"edm": 1.0}, "energy": 0.9}],
    "Tití Me Preguntó X Gasolina (DJ Nico Mashup)": [{"genre": {"reggaeton": 1.0}, "energy": 0.9}],
}


def tone(path: Path, seconds: float = 1.0) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    rate = 22050
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(2 * math.pi * 440 * i / rate)))
                               for i in range(int(rate * seconds))))
    return path


def digest(p: Path) -> str | None:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


THEIRS = [I.NAMES_FILE, I.DATA / "layout" / "song-scores.json", I.DATA / "layout" / "positions.json",
          I.DATA / "layout" / "neighbours.json", I.LIBRARY_DB]


@pytest.fixture
def fake(tmp_path, monkeypatch):
    log = tmp_path / "calls.jsonl"
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps(ANSWERS))
    monkeypatch.setenv("FAKE_CLAUDE_LOG", str(log))
    monkeypatch.setenv("FAKE_CLAUDE_ANSWERS", str(answers))
    monkeypatch.setenv("CLAUDE_CODE_SIMPLE", "1")  # as inside a Claude Code session: must not reach the child
    monkeypatch.setenv("CLAUDECODE", "1")

    def calls() -> list[dict]:
        return [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
    return calls


# ---------------------------------------------------------------- finding files


def test_scan_lists_only_files_the_library_does_not_know(tmp_path):
    music = tmp_path / "music"
    known = tone(music / "Singles" / "Known Song.wav")
    new = tone(music / "Singles" / "New Song.wav")
    (music / "Singles" / "notes.txt").write_text("not music")
    tone(music / "Singles" / "._New Song.wav")  # macOS AppleDouble file
    names = tmp_path / "versions.json"
    names.write_text(json.dumps({"versions": [{"path": str(known), "song_ids": []}], "songs": []}))
    box = I.Inbox(data=tmp_path / "inbox", roots=[music], db=tmp_path / "none.db", names_file=names, settle_s=0)
    ready, settling = box.find_new()
    assert [p for p, _ in ready] == [new] and settling == []
    box.settle_s = 60  # just written: still being copied
    ready, settling = box.find_new()
    assert ready == [] and settling == [new]
    assert not (tmp_path / "inbox").exists(), "scan writes nothing"


def test_dry_run_on_his_real_folder_finds_nothing_new():
    if not I.MUSIC.exists() or not I.NAMES_FILE.exists():
        pytest.skip("no music folder or names file on this machine")
    box = I.Inbox(data=Path("/nonexistent/inbox"))
    ready, settling = box.find_new()
    assert ready == [] and settling == []


# ---------------------------------------------------------------- names


def test_reads_one_file_with_the_names_reader_and_writes_only_its_own_file(tmp_path):
    before = {p: digest(p) for p in THEIRS}
    music = tmp_path / "music"
    files = [(tone(music / MASHUP), music), (tone(music / LATIN), music)]
    box = I.Inbox(data=tmp_path / "inbox", roots=[music])
    versions, songs, errors = box.read_names(files)
    assert errors == {}
    mash, latin = versions
    assert mash["kind"] == "mashup" and mash["made_by"] == "DJ Nico"
    assert mash["song_ids"] == ["titi-me-pregunto--bad-bunny", "gasolina--daddy-yankee"]
    assert latin["song_ids"] == ["dtmf"]  # not in songs.txt: the names step's title-only id
    assert [s["id"] for s in songs] == ["dtmf"], "known songs are not staged again"
    box.stage_names(versions, songs)
    staged = json.loads(box.staged_file.read_text())
    assert {v["path"] for v in staged["versions"]} == {str(music / MASHUP), str(music / LATIN)}
    assert {p: digest(p) for p in THEIRS} == before


# ---------------------------------------------------------------- the scorer


def test_scores_with_the_layouts_own_prompt_through_claude_p(fake):
    S, _ = I.scorer_modules("v1")
    cli = ClaudeCLI(model="haiku", claude=FAKE)
    song = {"title": "DtMF", "artists": [], "aliases": [], "style_guess": None, "year_guess": None}
    sc = S.score_song(song, ["Bad Bunny - DtMF"], client=cli)
    assert sc["genre"] == {"new": 0.85, "salsa": 0.15} and sc["year"] == 2025 and sc["scene"] == "Puerto Rico"
    (call,) = fake()
    argv = call["argv"]
    assert argv[argv.index("--system-prompt") + 1] == S.SYSTEM
    assert json.loads(argv[argv.index("--json-schema") + 1]) == S.SCHEMA
    assert argv[argv.index("--model") + 1] == "haiku" and argv[argv.index("--tools") + 1] == ""
    assert json.loads(call["prompt"])["title"] == "DtMF"
    assert call["env_simple"] is None, "a parent session's CLAUDE_CODE_SIMPLE would skip Rafa's login"
    assert not call["cwd"].startswith(str(I.REPO)), "the repo's CLAUDE.md stays out of the scorer"
    assert cli.calls[0]["ok"]


def test_no_login_says_so(fake, monkeypatch):
    monkeypatch.setenv("FAKE_CLAUDE_FAIL", "auth")
    with pytest.raises(NotLoggedIn, match="claude auth login"):
        ClaudeCLI(claude=FAKE).ask("system", json.dumps({"title": "x"}))


def test_clean_env_drops_only_a_parent_sessions_variables():
    env = clean_env({"CLAUDECODE": "1", "CLAUDE_CODE_SIMPLE": "1", "ANTHROPIC_BASE_URL": "http://proxy",
                     "PATH": "/bin", "HOME": "/Users/x"})
    assert env == {"PATH": "/bin", "HOME": "/Users/x"}
    assert clean_env({"ANTHROPIC_BASE_URL": "https://mine"}) == {"ANTHROPIC_BASE_URL": "https://mine"}


# ---------------------------------------------------------------- end to end


def placements(db: Path) -> dict[str, tuple[float, float]]:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        return {r[0]: (r[1], r[2]) for r in con.execute("SELECT song_id, x, y FROM placement")}
    finally:
        con.close()


def djmap_import(db: Path, music: Path, *flags) -> None:
    """`djmap import` as anyone would run it, scanning his folders plus the test folder."""
    roots = [x for r in [*I.IMPORT_ROOTS, music] for x in ("--root", str(r))]
    r = I.run(["uv", "run", "--quiet", "djmap", "--db", db, "import", *flags, *roots], cwd=I.SERVER)
    assert r.returncode == 0, r.stderr[-500:]


# map: (genre of DtMF, genre of Miracle, claude -p calls). v1 scores each new song once; v2 also
# scores its genre axis and each new file (the mashup included).
MAP_CASES = {"v1": ("new", "open", 2), "v2": ("reggaeton", "edm", 2 + 2 + 3)}


@pytest.mark.parametrize("version", sorted(MAP_CASES))
def test_new_files_go_on_the_map_in_one_cycle_and_nothing_else_moves(tmp_path, fake, version):
    files = I.map_files(version)
    if not (I.LIBRARY_DB.exists() and I.NAMES_FILE.exists() and files["positions"].exists()
            and files["scores"].exists()):
        pytest.skip(f"needs his library.db, names file and map {version}'s files")
    before = {p: digest(p) for p in THEIRS + [files["positions"], files["scores"]]}
    db = tmp_path / "library.db"
    shutil.copy(I.LIBRARY_DB, db)
    # One song he dragged by hand: no import, inbox or plain, may move it back.
    dragged, drag = sorted(json.loads(files["positions"].read_text())["songs"])[0], (0.0123, 0.9876)
    con = sqlite3.connect(db)
    con.execute("INSERT INTO placement (song_id, x, y, source) VALUES (?, ?, ?, 'rafa') ON CONFLICT(song_id) "
                "DO UPDATE SET x = excluded.x, y = excluded.y, source = 'rafa'", (dragged, *drag))
    con.commit()
    con.close()
    old = placements(db)
    music = tmp_path / "music"
    for name in (LATIN, MASHUP, HOUSE):
        tone(music / "New, not in Rekordbox" / "Singles" / name)
    inbox = tmp_path / "inbox"
    box = I.Inbox(data=inbox, roots=[music], db=db, map=version, claude=FAKE, settle_s=0, say=lambda _m: None)
    latin_genre, house_genre, n_calls = MAP_CASES[version]

    entries = box.tick()

    by_name = {Path(e["file"]).name: e for e in entries}
    assert set(by_name) == {LATIN, MASHUP, HOUSE}
    assert by_name[LATIN]["status"] == "on the map"
    assert by_name[HOUSE]["status"] == "on the map"
    assert by_name[MASHUP]["status"] == "in the library; its songs were already on the map"
    assert len(fake()) == n_calls
    latin = by_name[LATIN]["songs"][0]
    assert latin["id"] == "dtmf" and latin["placed"]["genre"] == latin_genre and len(latin["neighbours"]) == 5
    assert by_name[HOUSE]["songs"][0]["placed"]["genre"] == house_genre

    now = placements(db)
    base = json.loads(files["positions"].read_text())["songs"]
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    his = {r[0] for r in con.execute("SELECT song_id FROM placement WHERE source = 'rafa'")}
    con.close()
    assert dragged in his and now[dragged] == drag
    assert {sid: now[sid] for sid in his} == {sid: old[sid] for sid in his}, "his drags stay"
    assert {sid: now[sid] for sid in base if sid not in his} == \
        {sid: (p["x"], p["y"]) for sid, p in base.items() if sid not in his}, "no song on the layout's map moved"
    new_ids = {by_name[LATIN]["songs"][0]["id"], by_name[HOUSE]["songs"][0]["id"]}
    spots = {sid: now[sid] for sid in new_ids}
    assert box.out_of_date() is None
    assert len(box.log_file.read_text().splitlines()) == 3
    assert {p: digest(p) for p in before} == before, "the other steps' files and his database are untouched"

    # Nothing new: the next cycle does nothing and calls no model.
    assert box.tick() == [] and len(fake()) == n_calls

    # A plain `djmap import` folds the inbox in: the new songs stay, in the same spots.
    djmap_import(db, music, "--inbox", inbox, "--positions", files["positions"])
    assert {sid: placements(db).get(sid) for sid in new_ids} == spots
    assert placements(db)[dragged] == drag
    assert box.out_of_date() is None

    # One that leaves the inbox out takes them off the map; the next cycle puts them back, same spots.
    djmap_import(db, music, "--no-inbox", "--positions", files["positions"])
    assert box.out_of_date()  # files detached and songs off the map
    box.tick()
    assert {sid: placements(db).get(sid) for sid in new_ids} == spots and len(fake()) == n_calls
    assert placements(db)[dragged] == drag


def test_a_song_waits_on_the_shelf_when_claude_has_no_login(tmp_path, fake, monkeypatch):
    if not (I.LIBRARY_DB.exists() and I.map_files(I.MAP)["positions"].exists()):
        pytest.skip(f"needs his library.db and map {I.MAP}'s positions file")
    monkeypatch.setenv("FAKE_CLAUDE_FAIL", "auth")
    db = tmp_path / "library.db"
    shutil.copy(I.LIBRARY_DB, db)
    music = tmp_path / "music"
    tone(music / LATIN)
    box = I.Inbox(data=tmp_path / "inbox", roots=[music], db=db, claude=FAKE, settle_s=0, say=lambda _m: None)
    (entry,) = box.tick()
    assert entry["status"] == "in the library, waiting for a score to go on the map"
    assert box.pending_scores() == ["dtmf"]
    assert box.tick() == [], "paused: no call every 30 s"
    monkeypatch.delenv("FAKE_CLAUDE_FAIL")
    state = json.loads(box.state_file.read_text())
    state["score_retry_after"] = 0
    box.state_file.write_text(json.dumps(state))
    box.tick()
    assert box.pending_scores() == [] and "dtmf" in placements(db)


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", *sys.argv[1:]]))
