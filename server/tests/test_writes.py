"""The write side, through HTTP, the way the sketch will call it."""

import json

import pytest
from fastapi.testclient import TestClient

from djmap.api import create_app
from djmap.db import connect

ME = "me-rehuso--danny-ocean"
YONAGUNI = "yonaguni--bad-bunny"
TUSA = "tusa--karol-g"


@pytest.fixture
def api(lib):
    lib.run()
    c = TestClient(create_app(lib.db_path, lib.names_path, inbox_dir=lib.inbox, drafts_path=lib.drafts))
    c.lib = lib
    return c


def vid(api, file_start):
    conn = connect(api.lib.db_path)
    return conn.execute("SELECT id FROM version WHERE file_name LIKE ?", (file_start + "%",)).fetchone()[0]


def song(api, sid):
    return api.get(f"/api/songs/{sid}").json()


def lib_song(api, sid):
    return next((s for s in api.get("/api/library").json()["songs"] if s["id"] == sid), None)


# --- placements -----------------------------------------------------------------------------


def test_place_a_song_and_a_layout_run_never_moves_it(api):
    r = api.put(f"/api/placements/{ME}", json={"x": 0.4, "y": 0.6})
    assert r.status_code == 200
    assert {k: r.json()[k] for k in ("x", "y", "pinned", "source")} == {"x": 0.4, "y": 0.6, "pinned": True, "source": "rafa"}
    api.lib.positions.parent.mkdir(exist_ok=True)
    api.lib.positions.write_text(json.dumps([{"song_id": ME, "x": 0.1, "y": 0.1, "source": "layout"}]))
    api.lib.run()
    assert lib_song(api, ME)["placement"]["x"] == 0.4
    assert api.put("/api/placements/nope", json={"x": 0, "y": 0}).status_code == 404
    assert api.put(f"/api/placements/{ME}", json={"x": 1}).status_code == 422
    assert api.delete(f"/api/placements/{ME}").status_code == 204
    assert api.delete(f"/api/placements/{ME}").status_code == 404


# --- links ----------------------------------------------------------------------------------


def test_draw_and_delete_a_one_way_line(api):
    r = api.post("/api/links", json={"from_song_id": ME, "to_song_id": TUSA, "note": "same key"})
    assert r.status_code == 201
    link = r.json()
    again = api.post("/api/links", json={"from_song_id": ME, "to_song_id": TUSA})
    assert again.status_code == 200 and again.json()["id"] == link["id"]
    back = api.post("/api/links", json={"from_song_id": TUSA, "to_song_id": ME})
    assert back.status_code == 201 and back.json()["id"] != link["id"]  # one-way: the reverse is its own line
    links = api.get("/api/library").json()["links"]
    assert {(l["from_song_id"], l["to_song_id"]) for l in links} == {(ME, TUSA), (TUSA, ME)}
    assert api.post("/api/links", json={"from_song_id": ME, "to_song_id": ME}).status_code == 400
    assert api.post("/api/links", json={"from_song_id": ME, "to_song_id": "nope"}).status_code == 404
    assert api.delete(f"/api/links/{link['id']}").status_code == 204
    assert api.delete(f"/api/links/{link['id']}").status_code == 404
    lib_ = api.get("/api/library").json()
    assert [(l["from_song_id"], l["to_song_id"]) for l in lib_["links"]] == [(TUSA, ME)]
    assert lib_["counts"]["implied_links"] == 5  # mashup lines are untouched


# --- plays ----------------------------------------------------------------------------------


def test_log_plays_once_each_and_last_played_follows(api):
    v = vid(api, "Danny Ocean Vs M83")
    body = {"version_id": v, "played_at": "2026-12-02T23:10:00", "from_song_id": TUSA, "client_ref": "abc"}
    r = api.post("/api/plays", json=body)
    assert r.status_code == 201 and r.json()["from_song_id"] == TUSA and r.json()["source"] == "tap"
    assert api.post("/api/plays", json=body).status_code == 200  # the browser resent it
    assert song(api, ME)["last_played"] == "2026-12-02T23:10:00"
    # a play logged against the song itself counts too
    assert api.post("/api/plays", json={"song_id": YONAGUNI, "played_at": "2026-12-02T23:20:00"}).status_code == 201
    assert song(api, YONAGUNI)["last_played"] == "2026-12-02T23:20:00"
    assert len([p for p in api.get("/api/plays").json() if p["source"] == "tap"]) == 2
    assert api.post("/api/plays", json={"played_at": "2026-12-02T23:10:00"}).status_code == 400
    wrong = api.post("/api/plays", json={"song_id": TUSA, "played_at": "2026-12-02T23:25:00"}).json()
    assert api.delete(f"/api/plays/{wrong['id']}").status_code == 204
    assert song(api, TUSA)["last_played"] is None
    rekordbox_play = next(p for p in api.get("/api/plays").json() if p["source"] == "rekordbox")
    assert api.delete(f"/api/plays/{rekordbox_play['id']}").status_code == 400
    assert api.post("/api/plays", json={"song_id": ME, "played_at": "late"}).status_code == 400


def test_play_time_with_a_zone_is_stored_as_local(api):
    import datetime as dt

    r = api.post("/api/plays", json={"song_id": ME, "played_at": "2026-12-03T04:10:00Z"})
    want = dt.datetime(2026, 12, 3, 4, 10, tzinfo=dt.timezone.utc).astimezone().replace(tzinfo=None)
    assert r.json()["played_at"] == want.isoformat(timespec="seconds")


# --- corrections ----------------------------------------------------------------------------


def test_set_a_versions_kind_and_undo(api):
    v = vid(api, "Otra Vez x Neverita")
    r = api.post("/api/corrections", json={"type": "set_version", "version_id": v, "kind": "transition"})
    assert r.status_code == 201
    batch = r.json()
    assert batch["type"] == "set_version" and batch["rows"][0]["field"] == "kind"
    kinds = {g["kind"] for g in song(api, "neverita--bad-bunny")["versions_by_kind"]}
    assert kinds == {"transition"}
    assert api.delete(f"/api/corrections/{batch['id']}").status_code == 204
    assert {g["kind"] for g in song(api, "neverita--bad-bunny")["versions_by_kind"]} == {"mashup"}
    assert api.post("/api/corrections", json={"type": "set_version", "version_id": v, "kind": "banger"}).status_code == 400
    assert api.post("/api/corrections", json={"type": "explode"}).status_code == 422


def test_tag_a_mix_tracklist(api):
    mix = vid(api, "Reggaeton Mix 2024")
    r = api.post("/api/corrections", json={"type": "set_songs", "version_id": mix, "song_ids": [TUSA, YONAGUNI, ME]})
    assert r.status_code == 201
    implied = {(l["from_song_id"], l["to_song_id"]): l["kind"] for l in api.get("/api/library").json()["implied_links"]}
    assert implied[(TUSA, YONAGUNI)] == "mix" and implied[(YONAGUNI, ME)] == "mix"
    assert (TUSA, ME) not in implied  # a mix links neighbours only
    api.delete(f"/api/corrections/{r.json()['id']}")
    assert lib_song(api, TUSA)["version_count"] == 1


def test_needs_a_look_lists_unsure_files_until_he_clears_them(api):
    q = api.get("/api/review").json()
    assert [(f["name"], f["reason"]) for f in q["files"]] == [("Reggaeton Mix 2024", "tracklist")]
    assert q["total"] == 1 and [r["id"] for r in q["reasons"]] == ["tracklist", "which", "artist", "check"]
    mix = q["files"][0]["id"]
    # tagging the tracklist alone keeps the note: he says when it is done
    api.post("/api/corrections", json={"type": "set_songs", "version_id": mix, "song_ids": [TUSA, ME]})
    q = api.get("/api/review").json()
    assert q["files"][0]["reason"] == "tracklist" and q["files"][0]["review"] == "full mix with no tracklist"
    done = api.post("/api/corrections", json={"type": "set_version", "version_id": mix, "review": None})
    assert done.status_code == 201 and api.get("/api/review").json()["total"] == 0
    api.lib.run()  # a re-import reads the note from the names file again; his "done" still wins
    assert api.get("/api/review").json()["total"] == 0
    api.delete(f"/api/corrections/{done.json()['id']}")
    assert api.get("/api/review").json()["total"] == 1


def test_merge_two_songs_and_undo(api):
    api.put(f"/api/placements/{YONAGUNI}", json={"x": 0.3, "y": 0.3})
    link = api.post("/api/links", json={"from_song_id": TUSA, "to_song_id": YONAGUNI}).json()
    api.post("/api/plays", json={"song_id": YONAGUNI, "played_at": "2026-12-02T22:00:00"})
    r = api.post("/api/corrections", json={"type": "merge", "song_id": YONAGUNI, "into_song_id": ME})
    assert r.status_code == 201
    me = song(api, ME)
    assert me["version_count"] == 5 and me["merged_from"] == [YONAGUNI]
    # the mashup that held both now holds the merged song once
    mashup = next(v for g in me["versions_by_kind"] for v in g["versions"] if v["name"].startswith("Me Rehúso x Yonaguni"))
    assert [s["id"] for s in mashup["songs"]] == [ME]
    assert lib_song(api, YONAGUNI) is None
    assert song(api, YONAGUNI)["merged_into"] == ME
    assert [s["id"] for s in api.get("/api/search", params={"q": "yonaguni"}).json()["songs"]] == [ME]
    assert [(l["from_song_id"], l["to_song_id"]) for l in api.get("/api/library").json()["links"]] == [(TUSA, ME)]
    assert me["last_played"] == "2026-12-02T22:00:00"
    assert api.post("/api/corrections", json={"type": "merge", "song_id": ME, "into_song_id": YONAGUNI}).status_code == 400
    # undo
    assert api.delete(f"/api/corrections/{r.json()['id']}").status_code == 204
    assert song(api, ME)["version_count"] == 4 and lib_song(api, YONAGUNI)["placement"]["x"] == 0.3
    assert [l["id"] for l in api.get("/api/library").json()["links"]] == [link["id"]]


def test_merge_chain_follows_to_the_end(api):
    api.post("/api/corrections", json={"type": "merge", "song_id": YONAGUNI, "into_song_id": ME})
    api.post("/api/corrections", json={"type": "merge", "song_id": ME, "into_song_id": TUSA})
    assert song(api, YONAGUNI)["merged_into"] == TUSA
    assert lib_song(api, TUSA)["version_count"] == 6  # Tusa 1 + Me Rehúso 4 + Yonaguni's own original 1


def test_split_a_song_and_undo(api):
    mil = vid(api, "Mil Tequilas")
    r = api.post("/api/corrections", json={
        "type": "split", "song_id": ME, "version_ids": [mil],
        "new_song": {"title": "Me Rehúso (Remix)", "artists": ["Danny Ocean"], "style": "reggaeton"}})
    assert r.status_code == 201
    new_id = r.json()["rows"][0]["key"]
    assert new_id == "me-rehuso-remix--danny-ocean"
    assert song(api, ME)["version_count"] == 3
    new = song(api, new_id)
    assert new["version_count"] == 1 and new["origin"] == "correction"
    assert api.delete(f"/api/corrections/{r.json()['id']}").status_code == 204
    assert song(api, ME)["version_count"] == 4
    assert api.get(f"/api/songs/{new_id}").status_code == 404
    bad = api.post("/api/corrections", json={"type": "split", "song_id": TUSA, "version_ids": [mil],
                                             "new_song": {"title": "x"}})
    assert bad.status_code == 400


def test_fixes_stack_and_undo_lets_the_earlier_one_show(api):
    v = vid(api, "Otra Vez x Neverita")
    first = api.post("/api/corrections", json={"type": "set_version", "version_id": v, "kind": "edit"}).json()
    second = api.post("/api/corrections", json={"type": "set_version", "version_id": v, "kind": "remix"}).json()
    assert [b["id"] for b in api.get("/api/corrections").json()] == [second["id"], first["id"]]
    api.delete(f"/api/corrections/{second['id']}")
    assert {g["kind"] for g in song(api, "neverita--bad-bunny")["versions_by_kind"]} == {"edit"}
    assert api.delete("/api/corrections/9999").status_code == 404


# --- the whole session survives an import ----------------------------------------------------


def test_a_reimport_keeps_his_placements_links_plays_and_corrections(api):
    api.put(f"/api/placements/{ME}", json={"x": 0.4, "y": 0.6, "group": "reggaeton"})
    kept = api.post("/api/links", json={"from_song_id": ME, "to_song_id": TUSA}).json()
    gone = api.post("/api/links", json={"from_song_id": TUSA, "to_song_id": ME}).json()
    api.delete(f"/api/links/{gone['id']}")
    api.post("/api/plays", json={"version_id": vid(api, "Mil Tequilas"), "played_at": "2026-12-02T23:30:00"})
    api.post("/api/corrections", json={"type": "merge", "song_id": YONAGUNI, "into_song_id": ME})
    api.post("/api/corrections", json={"type": "set_version", "version_id": vid(api, "Otra Vez"), "kind": "edit"})

    api.lib.run()  # the full import: files, names file, Rekordbox XML, corrections

    me = song(api, ME)
    assert me["placement"] == {"x": 0.4, "y": 0.6, "group": "reggaeton", "pinned": True, "source": "rafa"}
    assert [l["id"] for l in api.get("/api/library").json()["links"]] == [kept["id"]]
    assert me["last_played"] == "2026-12-02T23:30:00"
    assert me["merged_from"] == [YONAGUNI] and me["version_count"] == 5
    assert {g["kind"] for g in song(api, "neverita--bad-bunny")["versions_by_kind"]} == {"edit"}


def test_cors_lets_the_sketch_write(api):
    r = api.options(f"/api/placements/{ME}", headers={
        "Origin": "http://192.168.1.81:8420", "Access-Control-Request-Method": "PUT",
        "Access-Control-Request-Headers": "content-type"})
    assert r.status_code == 200
    assert "PUT" in r.headers["access-control-allow-methods"]
    assert r.headers["access-control-allow-origin"] == "http://192.168.1.81:8420"
    bad = api.options("/api/links", headers={"Origin": "http://evil.example", "Access-Control-Request-Method": "POST"})
    assert bad.status_code == 400
