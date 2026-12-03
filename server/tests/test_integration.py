"""What the recipe-drafts and inbox steps need from the library server."""

import json
import os

import pytest
from fastapi.testclient import TestClient

from djmap.api import create_app
from djmap.db import connect

ME = "me-rehuso--danny-ocean"
YONAGUNI = "yonaguni--bad-bunny"
TUSA = "tusa--karol-g"
NEW = "nueva-ola--someone"


def make_api(lib):
    c = TestClient(create_app(lib.db_path, lib.names_path, lib.tmp / "layout" / "neighbours.json",
                              inbox_dir=lib.inbox, drafts_path=lib.drafts))
    c.lib = lib
    return c


def vid(lib, file_start):
    return connect(lib.db_path).execute("SELECT id FROM version WHERE file_name LIKE ?", (file_start + "%",)).fetchone()[0]


# --- recipe drafts --------------------------------------------------------------------------


def draft(a, b, score, way="blend"):
    return {"from_song_id": a, "to_song_id": b, "status": "draft", "way": way,
            "confidence": {"level": "high" if score >= 0.7 else "medium", "score": score, "reasons": []},
            "recipe": {"out_marker": {"label": "outro", "time_s": 180.0, "cue": None},
                       "in_marker": {"label": "intro", "time_s": 0.5, "cue": "A"},
                       "steps": ["BEAT SYNC", "Blend 16 bars", "Swap the LOW"], "note": None, "source_url": None,
                       "status": "draft", "out_version_id": None, "in_version_id": None}}


def write_drafts(lib, drafts):
    lib.drafts.parent.mkdir(exist_ok=True)
    table = {}
    for d in drafts:
        table.setdefault(d["from_song_id"], {})[d["to_song_id"]] = d
    lib.drafts.write_text(json.dumps({"schema": "recipe-drafts/1", "made_from": {"rekordbox_copy": "master-x.db"},
                                      "counts": {"drafts": len(drafts)}, "drafts": table}))
    st = os.stat(lib.drafts)  # make sure the reload sees a new file even within one clock tick
    os.utime(lib.drafts, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000))


def test_drafts_are_served_and_his_recipe_wins(lib):
    lib.run()
    api = make_api(lib)
    assert api.get("/api/drafts", params={"from": ME, "to": TUSA}).status_code == 404  # no file yet
    assert api.get(f"/api/songs/{ME}/drafts").json()["drafts"] == []
    write_drafts(lib, [draft(ME, TUSA, 0.8), draft(ME, YONAGUNI, 0.4), draft(TUSA, ME, 0.6)])

    one = api.get("/api/drafts", params={"from": ME, "to": TUSA}).json()
    assert one["schema"] == "recipe-drafts/1" and one["draft"]["way"] == "blend"
    assert (one["draft"]["link_id"], one["draft"]["superseded"]) == (None, False)
    out = api.get(f"/api/songs/{ME}/drafts").json()
    assert [d["to_song_id"] for d in out["drafts"]] == [TUSA, YONAGUNI]  # by confidence
    assert [d["to_song_id"] for d in api.get(f"/api/songs/{ME}/drafts", params={"min_confidence": 0.5}).json()["drafts"]] == [TUSA]

    # he accepts it, as the drafts README says: the link, then the recipe with status accepted
    link = api.post("/api/links", json={"from_song_id": ME, "to_song_id": TUSA}).json()["id"]
    body = {**one["draft"]["recipe"], "status": "accepted"}
    assert api.post(f"/api/links/{link}/recipe", json=body).status_code == 201
    one = api.get("/api/drafts", params={"from": ME, "to": TUSA}).json()["draft"]
    assert (one["link_id"], one["superseded"], one["superseded_by_recipe_id"]) == (link, True, 1)
    assert [d["to_song_id"] for d in api.get(f"/api/songs/{ME}/drafts").json()["drafts"]] == [YONAGUNI, TUSA]

    # a re-run of the drafts step shows at once
    write_drafts(lib, [draft(ME, YONAGUNI, 0.9, way="transition")])
    assert api.get("/api/drafts", params={"from": ME, "to": YONAGUNI}).json()["draft"]["way"] == "transition"
    assert api.get("/api/drafts", params={"from": ME, "to": TUSA}).status_code == 404
    assert api.get("/api/songs/nope/drafts").status_code == 404


def test_a_saved_draft_status_recipe_does_not_supersede(lib):
    lib.run()
    api = make_api(lib)
    write_drafts(lib, [draft(ME, TUSA, 0.8)])
    link = api.post("/api/links", json={"from_song_id": ME, "to_song_id": TUSA}).json()["id"]
    api.post(f"/api/links/{link}/recipe", json={"steps": ["try"], "status": "draft"})
    assert api.get("/api/drafts", params={"from": ME, "to": TUSA}).json()["draft"]["superseded"] is False


# --- Rekordbox track id per version ---------------------------------------------------------


def test_versions_carry_their_rekordbox_track_id(lib):
    lib.run()
    api = make_api(lib)
    song = api.get(f"/api/songs/{ME}").json()
    by_name = {v["name"]: v for g in song["versions_by_kind"] for v in g["versions"]}
    assert by_name["Mil Tequilas x Me Rehúso"]["rekordbox_id"] == "101"
    assert by_name["Mi Cuarto vs Me Rehúso (Mashup)"]["rekordbox_id"] is None
    titi = api.get("/api/songs/titi-me-pregunto--bad-bunny").json()["versions_by_kind"][0]["versions"][0]
    assert titi["rekordbox_ids"] == ["103", "104"]  # Rekordbox also holds the trashed duplicate
    lib_me = next(s for s in api.get("/api/library").json()["songs"] if s["id"] == ME)
    assert "101" in [v["rekordbox_id"] for v in lib_me["versions"]]


def test_masterdb_analysis_path_is_kept(tmp_path):
    from sqlalchemy import MetaData, create_engine
    from sqlalchemy.orm import Session
    from pyrekordbox.masterdb import models as m

    from djmap import rekordbox

    path = tmp_path / "rekordbox" / "master-test.db"
    path.parent.mkdir()
    engine = create_engine(f"sqlite:///{path}")
    md = MetaData()
    for t in m.Base.metadata.sorted_tables:
        t.to_metadata(md)
    for t in md.sorted_tables:
        for col in t.columns:
            col.nullable = col.nullable or not col.primary_key
    md.create_all(engine)
    with Session(engine) as s:
        s.add(m.DjmdContent(ID="1", Title="x", FolderPath="/a.mp3", FileNameL="a.mp3",
                            AnalysisDataPath="/PIONEER/USBANLZ/1a2/b3c/ANLZ0000.DAT"))
        s.commit()
    assert rekordbox.read_masterdb(path, unlock=False).tracks[0].analysis_path == "/PIONEER/USBANLZ/1a2/b3c/ANLZ0000.DAT"


# --- the inbox's new songs on a plain import -----------------------------------------------


def stage_inbox(lib):
    """A new file the names step has not read yet, as the inbox stages it."""
    new_file = lib.root / "New, not in Rekordbox" / "Singles" / "Nueva Ola.mp3"
    new_file.write_bytes(b"")
    gone = lib.root / "Singles" / "Deleted.mp3"
    already = str(lib.root / "New, not in Rekordbox" / "Singles" / "Yonaguni.mp3")
    lib.inbox.mkdir()
    (lib.inbox / "versions.json").write_text(json.dumps({"about": "x", "versions": [
        {"path": str(new_file), "name_fixed": "Nueva Ola", "kind": "original", "made_by": None, "song_ids": [NEW],
         "bpm_in_name": None, "pack": None, "confidence": "high", "review": None},
        {"path": str(gone), "name_fixed": "Deleted", "kind": "original", "song_ids": ["deleted"]},
        # the names step has since read this file itself, under its own id
        {"path": already, "name_fixed": "Yonaguni", "kind": "original", "song_ids": ["yonaguni"]},
    ], "songs": [
        {"id": NEW, "title": "Nueva Ola", "artists": ["Someone"], "aliases": [], "style_guess": "reggaeton"},
        {"id": "deleted", "title": "Deleted", "artists": []},
        {"id": "yonaguni", "title": "Yonaguni", "artists": ["Bad Bunny"]},
    ]}, ensure_ascii=False))
    (lib.inbox / "placed.json").write_text(json.dumps({"about": "x", "model": "map-layout/1", "songs": {
        NEW: {"x": 0.61, "y": 0.42, "pinned": False, "source": "map-layout/1", "genre": "reggaeton",
              "inbox": True, "placed_at": "2026-12-02T23:50:00"},
        "yonaguni": {"x": 0.9, "y": 0.9, "source": "map-layout/1", "inbox": True},  # alias of the names id
        ME: {"x": 0.1, "y": 0.1, "source": "map-layout/1", "inbox": True},  # the layout placed it: layout wins
    }}))
    lib.positions.parent.mkdir(exist_ok=True)
    lib.positions.write_text(json.dumps({"model": "map-layout/1", "songs": {
        ME: {"x": 0.3, "y": 0.3, "pinned": False, "source": "map-layout/1", "genre": "reggaeton"}}}))
    return new_file


def placement(conn, sid):
    r = conn.execute("SELECT x, y, source FROM placement WHERE song_id=?", (sid,)).fetchone()
    return tuple(r) if r else None


def test_a_plain_import_keeps_the_inbox_songs_on_the_map(lib):
    stage_inbox(lib)
    conn, rep = lib.run()
    assert (rep.inbox["versions_added"], rep.inbox["songs_added"], rep.inbox["already_owned"]) == (1, 1, 1)
    assert conn.execute("SELECT title FROM song WHERE id=?", (NEW,)).fetchone()[0] == "Nueva Ola"
    v = conn.execute("SELECT id, kind FROM version WHERE file_name='Nueva Ola.mp3'").fetchone()
    assert v["kind"] == "original"
    assert conn.execute("SELECT song_id FROM version_song WHERE version_id=?", (v["id"],)).fetchone()[0] == NEW
    assert not conn.execute("SELECT 1 FROM song WHERE id='deleted'").fetchone()  # its file is gone
    assert placement(conn, NEW) == (0.61, 0.42, "map-layout/1")
    assert placement(conn, ME) == (0.3, 0.3, "map-layout/1")  # the layout's spot wins
    assert placement(conn, YONAGUNI) == (0.9, 0.9, "map-layout/1")  # inbox id mapped to the names id
    # without the inbox, as before this change, the new song drops off
    conn2, rep2 = lib.run(inbox=False)
    assert rep2.inbox["dir"] is None and placement(conn2, NEW) is None
    assert not conn2.execute("SELECT 1 FROM version_song vs JOIN version v ON v.id = vs.version_id "
                             "WHERE v.file_name='Nueva Ola.mp3'").fetchone()


def test_a_fix_on_the_fix_screen_keeps_the_inbox_songs(lib):
    stage_inbox(lib)
    lib.run()
    api = make_api(lib)
    r = api.post("/api/corrections", json={"type": "set_version", "version_id": vid(lib, "Otra Vez"), "kind": "edit"})
    assert r.status_code == 201
    assert api.get(f"/api/songs/{NEW}").json()["version_count"] == 1


def test_inbox_songs_find_their_neighbours_in_the_inbox_copy(lib):
    stage_inbox(lib)
    lib.run()
    (lib.inbox / "stage").mkdir()
    (lib.inbox / "stage" / "neighbours.json").write_text(json.dumps({"model": "map-layout/1", "songs": {
        NEW: [[ME, 0.1], [TUSA, 0.2]]}}))
    r = make_api(lib).get(f"/api/songs/{NEW}/neighbours").json()
    assert [n["id"] for n in r["neighbours"]] == [ME, TUSA]


def test_cli_plain_import_reads_the_inbox_and_the_inbox_run_does_not(lib, monkeypatch, capsys):
    from djmap import cli, paths

    stage_inbox(lib)
    monkeypatch.setattr(paths, "NAMES_FILE", lib.names_path)
    monkeypatch.setattr(paths, "POSITIONS_FILE", lib.positions)
    monkeypatch.setattr(paths, "INBOX_DIR", lib.inbox)
    monkeypatch.setattr(paths, "MOVE_LOG", lib.move_log)
    monkeypatch.setattr(paths, "MUSIC_ROOTS", [lib.root])
    base = ["--db", str(lib.db_path), "import", "--no-rekordbox", "--json"]
    assert cli.main(base) == 0
    assert json.loads(capsys.readouterr().out)["inbox"]["versions_added"] == 1
    # the inbox's own run hands over its merged files: nothing is layered twice
    assert cli.main(base + ["--names", str(lib.names_path), "--positions", str(lib.tmp / "stage-positions.json")]) == 0
    assert json.loads(capsys.readouterr().out)["inbox"]["dir"] is None
    assert cli.main(base + ["--no-inbox"]) == 0
    assert json.loads(capsys.readouterr().out)["inbox"]["dir"] is None
