import json
import sqlite3

from djmap.db import connect


def write(lib, data):
    lib.positions.parent.mkdir(exist_ok=True)
    lib.positions.write_text(json.dumps(data), encoding="utf-8")


def placement(conn, sid):
    r = conn.execute("SELECT x, y, pinned, source FROM placement WHERE song_id=?", (sid,)).fetchone()
    return tuple(r) if r else None


def test_layout_positions_load_and_never_overwrite_his(lib):
    conn, rep = lib.run()
    assert rep.positions["file"] is None and rep.positions["written"] == 0  # no layout file yet
    conn.execute("INSERT INTO placement (song_id, x, y) VALUES ('tusa--karol-g', 0.9, 0.9)")  # his drag
    conn.commit()
    write(lib, {"generated_at": "2026-12-02T23:30:00", "positions": [
        {"song_id": "me-rehuso--danny-ocean", "x": 0.2, "y": 0.3, "pinned": False, "source": "layout"},
        {"song_id": "tusa--karol-g", "x": 0.1, "y": 0.1, "pinned": False, "source": "layout"},
        {"song_id": "not-a-song", "x": 0.5, "y": 0.5, "pinned": False, "source": "layout"},
        {"song_id": "yonaguni--bad-bunny", "x": "bad"},
    ]})
    conn, rep = lib.run()
    assert (rep.positions["written"], rep.positions["kept_his"], rep.positions["unknown_songs"]) == (2, 1, 1)
    assert len(rep.positions["problems"]) == 1
    assert placement(conn, "tusa--karol-g") == (0.9, 0.9, 0, "rafa")
    assert placement(conn, "me-rehuso--danny-ocean") == (0.2, 0.3, 0, "layout")

    # the next layout (its real shape) replaces its own rows; his stay
    write(lib, {"model": "map-layout/1", "wheel": {"x": 0.5, "y": 0.5}, "bubbles": {"reggaeton": {"x": 0.6}},
                "songs": {"yonaguni--bad-bunny": {"x": 0.25, "y": 0.35, "pinned": True, "source": "map-layout/1",
                                                  "genre": "reggaeton", "between": None},
                          "tusa--karol-g": {"x": 0.2, "y": 0.2, "pinned": False, "source": "map-layout/1",
                                            "genre": "reggaeton"}},
                "warnings": []})
    conn, rep = lib.run()
    assert rep.positions["model"] == "map-layout/1" and rep.positions["written"] == 1
    assert placement(conn, "yonaguni--bad-bunny") == (0.25, 0.35, 1, "map-layout/1")
    assert conn.execute("SELECT grp FROM placement WHERE song_id='yonaguni--bad-bunny'").fetchone()[0] == "reggaeton"
    assert placement(conn, "me-rehuso--danny-ocean") is None  # the new layout left it out
    assert placement(conn, "wheel") is None
    assert placement(conn, "tusa--karol-g") == (0.9, 0.9, 0, "rafa")


def test_library_reports_placement_source(lib):
    write(lib, [{"id": "me-rehuso--danny-ocean", "x": 0.2, "y": 0.3, "pinned": True, "source": "layout"}])
    lib.run()
    from fastapi.testclient import TestClient

    from djmap.api import create_app

    songs = TestClient(create_app(lib.db_path, lib.names_path, inbox_dir=lib.inbox, drafts_path=lib.drafts)).get("/api/library").json()["songs"]
    me = next(s for s in songs if s["id"] == "me-rehuso--danny-ocean")
    assert me["placement"] == {"x": 0.2, "y": 0.3, "group": None, "pinned": True, "source": "layout"}


def test_older_database_gains_the_new_columns(tmp_path):
    path = tmp_path / "old.db"
    old = sqlite3.connect(path)
    old.execute("CREATE TABLE placement (song_id TEXT PRIMARY KEY, x REAL NOT NULL, y REAL NOT NULL, grp TEXT, "
                "updated_at TEXT NOT NULL DEFAULT (datetime('now')))")
    old.execute("INSERT INTO placement (song_id, x, y) VALUES ('a', 1, 2)")
    old.commit()
    old.close()
    conn = connect(path)
    assert tuple(conn.execute("SELECT x, y, pinned, source FROM placement").fetchone()) == (1, 2, 0, "rafa")
