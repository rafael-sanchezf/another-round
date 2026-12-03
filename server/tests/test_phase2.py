"""Recipes, worked-or-rough feedback, prepared sets, neighbours, and the library additions."""

import json
import os

import pytest
from fastapi.testclient import TestClient

from djmap.api import create_app
from djmap.db import connect

ME = "me-rehuso--danny-ocean"
YONAGUNI = "yonaguni--bad-bunny"
TUSA = "tusa--karol-g"
MIL = "mil-tequilas--el-alfa"


@pytest.fixture
def api(lib):
    lib.run()
    lib.neighbours = lib.tmp / "layout" / "neighbours.json"
    c = TestClient(create_app(lib.db_path, lib.names_path, lib.neighbours, inbox_dir=lib.inbox, drafts_path=lib.drafts))
    c.lib = lib
    return c


def vid(api, file_start):
    conn = connect(api.lib.db_path)
    return conn.execute("SELECT id FROM version WHERE file_name LIKE ?", (file_start + "%",)).fetchone()[0]


def link(api, a=ME, b=TUSA):
    return api.post("/api/links", json={"from_song_id": a, "to_song_id": b}).json()["id"]


def lib_song(api, sid):
    return next(s for s in api.get("/api/library").json()["songs"] if s["id"] == sid)


# --- library additions ----------------------------------------------------------------------


def test_implied_links_say_who_made_the_mashup(api):
    implied = {(l["from_song_id"], l["to_song_id"]): l for l in api.get("/api/library").json()["implied_links"]}
    lb = implied[(ME, YONAGUNI)]
    assert lb["made_by"] == ["Luigi Beltrán"]
    assert lb["versions"][0]["name"] == "Me Rehúso x Yonaguni (Luigi Beltrán 105-98 Transition Mashup)"
    assert lb["versions"][0]["kind"] == "transition"
    assert implied[(MIL, ME)]["made_by"] == [] and implied[(MIL, ME)]["versions"][0]["made_by"] is None


def test_library_counts_plays_per_song(api):
    # the XML gave one Rekordbox play of the Mil Tequilas x Me Rehúso mashup
    assert (lib_song(api, ME)["plays"], lib_song(api, MIL)["plays"]) == (1, 1)
    api.post("/api/plays", json={"version_id": vid(api, "Mil Tequilas"), "played_at": "2026-12-02T23:00:00"})
    api.post("/api/plays", json={"song_id": ME, "played_at": "2026-12-02T23:30:00"})
    me = lib_song(api, ME)
    assert (me["plays"], me["last_played"]) == (3, "2026-12-02T23:30:00")
    assert lib_song(api, MIL)["plays"] == 2  # a mashup's play counts for both songs in it
    assert lib_song(api, TUSA)["plays"] == 0 and lib_song(api, TUSA)["last_played"] is None
    assert api.get(f"/api/songs/{ME}").json()["plays"] == 3


# --- neighbours -----------------------------------------------------------------------------


def write_neighbours(api, songs):
    api.lib.neighbours.parent.mkdir(exist_ok=True)
    api.lib.neighbours.write_text(json.dumps({"model": "map-layout/1", "about": "x", "songs": songs}))


def test_neighbours_come_from_the_layout_file_and_reload(api):
    assert api.get(f"/api/songs/{ME}/neighbours").json() == {"song_id": ME, "model": None, "neighbours": []}
    write_neighbours(api, {ME: [[TUSA, 0.12], ["not-a-song", 0.2], [YONAGUNI, 0.3]]})
    lid = link(api, ME, TUSA)
    r = api.get(f"/api/songs/{ME}/neighbours").json()
    assert r["model"] == "map-layout/1"
    assert [(n["id"], n["distance"], n["link_id"]) for n in r["neighbours"]] == [(TUSA, 0.12, lid), (YONAGUNI, 0.3, None)]
    assert r["neighbours"][0]["title"] == "Tusa" and r["neighbours"][0]["version_count"] == 1
    assert len(api.get(f"/api/songs/{ME}/neighbours", params={"limit": 1}).json()["neighbours"]) == 1
    # the layout step rewrites the file: the next call sees it
    write_neighbours(api, {ME: [[MIL, 0.05]], TUSA: [[ME, 0.12]]})
    st = os.stat(api.lib.neighbours)
    os.utime(api.lib.neighbours, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000))
    assert [n["id"] for n in api.get(f"/api/songs/{ME}/neighbours").json()["neighbours"]] == [MIL]
    assert api.get("/api/songs/nope/neighbours").status_code == 404


# --- recipes --------------------------------------------------------------------------------


def test_recipe_on_a_link(api):
    lid = link(api)
    assert api.get(f"/api/links/{lid}/recipe").status_code == 404
    body = {"out_marker": "hot cue C", "in_marker": {"label": "drop", "time_s": 32.025, "cue": "A"},
            "steps": ["Loop the last 4 bars of the outro", "Bring Tusa in on the bass fader", "Swap bass at the drop"],
            "note": "same key, easy", "source_url": "https://www.tiktok.com/@dj/video/1"}
    r = api.post(f"/api/links/{lid}/recipe", json=body)
    assert r.status_code == 201
    rec = r.json()
    assert rec["out_marker"] == {"label": "hot cue C"} and rec["in_marker"]["time_s"] == 32.025
    assert rec["steps"][1] == "Bring Tusa in on the bass fader"
    assert api.post(f"/api/links/{lid}/recipe", json=body).status_code == 409
    put = api.put(f"/api/links/{lid}/recipe", json={"steps": ["Cut on the one"]})
    assert put.status_code == 200 and put.json()["steps"] == ["Cut on the one"] and put.json()["note"] == "same key, easy"
    assert api.get("/api/library").json()["links"][0]["has_recipe"] is True
    assert api.put(f"/api/links/{lid}/recipe", json={"steps": "one long string"}).status_code == 422
    assert api.post("/api/links/999/recipe", json=body).status_code == 404
    assert api.delete(f"/api/links/{lid}/recipe").status_code == 204
    assert api.get(f"/api/links/{lid}/recipe").status_code == 404
    # PUT also creates; deleting the link takes its recipe with it
    assert api.put(f"/api/links/{lid}/recipe", json={"note": "try again"}).status_code == 201
    api.delete(f"/api/links/{lid}")
    assert connect(api.lib.db_path).execute("SELECT COUNT(*) FROM recipe").fetchone()[0] == 0


# --- worked or rough ------------------------------------------------------------------------


def test_feedback_gives_a_worked_rate(api):
    lid = link(api)
    r = api.post(f"/api/links/{lid}/feedback", json={"worked": True, "played_at": "2026-12-02T23:00:00", "client_ref": "f1"})
    assert r.status_code == 201 and r.json()["link"]["uses"] == 1
    assert api.post(f"/api/links/{lid}/feedback", json={"worked": True, "played_at": "2026-12-02T23:00:00",
                                                         "client_ref": "f1"}).status_code == 200  # resent
    api.post(f"/api/links/{lid}/feedback", json={"worked": False, "played_at": "2026-12-02T23:40:00"})
    l = api.get("/api/library").json()["links"][0]
    assert (l["uses"], l["worked"], l["worked_rate"], l["last_used"]) == (2, 1, 0.5, "2026-12-02T23:40:00")
    assert api.get(f"/api/songs/{ME}").json()["links"][0]["worked_rate"] == 0.5
    fb = api.get(f"/api/links/{lid}/feedback").json()
    assert [f["worked"] for f in fb["feedback"]] == [False, True]
    assert api.post("/api/links/999/feedback", json={"worked": True, "played_at": "2026-12-02T23:00:00"}).status_code == 404
    assert api.post(f"/api/links/{lid}/feedback", json={"played_at": "2026-12-02T23:00:00"}).status_code == 422


# --- prepared sets --------------------------------------------------------------------------


def test_set_crud(api):
    lid = link(api, ME, TUSA)
    v_me, v_tusa, v_yon = vid(api, "Danny Ocean Vs M83"), vid(api, "Tusa"), vid(api, "Yonaguni")
    r = api.post("/api/sets", json={"name": "Friday warm-up", "purpose": "warm-up", "note": "keep it under 100 BPM",
                                    "steps": [{"version_id": v_me}, {"version_id": v_tusa, "link_id": lid, "note": "bass swap"}]})
    assert r.status_code == 201
    s = r.json()
    assert [(st["position"], st["version"]["id"]) for st in s["steps"]] == [(0, v_me), (1, v_tusa)]
    assert s["steps"][1]["link"]["id"] == lid and s["steps"][1]["version"]["songs"] == [{"id": TUSA, "title": "Tusa"}]
    sid = s["id"]
    # add a song with no file yet, at the top; move it to the end; delete the middle step
    s = api.post(f"/api/sets/{sid}/steps", json={"song_id": YONAGUNI, "position": 0}).json()
    assert [st["song"]["id"] if st["song"] else st["version"]["id"] for st in s["steps"]] == [YONAGUNI, v_me, v_tusa]
    first = s["steps"][0]["id"]
    s = api.put(f"/api/sets/{sid}/steps/{first}", json={"position": 9, "version_id": v_yon, "song_id": None}).json()
    assert [st["version"]["id"] for st in s["steps"]] == [v_me, v_tusa, v_yon]
    s = api.delete(f"/api/sets/{sid}/steps/{s['steps'][1]['id']}").json()
    assert [(st["position"], st["version"]["id"]) for st in s["steps"]] == [(0, v_me), (1, v_yon)]
    # rename; replace the whole order; list; delete
    assert api.put(f"/api/sets/{sid}", json={"name": "Friday opener"}).json()["purpose"] == "warm-up"
    s = api.put(f"/api/sets/{sid}/steps", json=[{"version_id": v_yon}, {"version_id": v_me}]).json()
    assert [st["version"]["id"] for st in s["steps"]] == [v_yon, v_me]
    assert [(x["name"], x["steps"]) for x in api.get("/api/sets").json()] == [("Friday opener", 2)]
    assert api.post("/api/sets", json={"name": "x", "steps": [{"note": "nothing"}]}).status_code == 400
    assert api.post(f"/api/sets/{sid}/steps", json={"version_id": 99999}).status_code == 404
    assert api.post("/api/sets", json={"name": "  "}).status_code == 400
    assert api.delete(f"/api/sets/{sid}").status_code == 204
    assert api.get(f"/api/sets/{sid}").status_code == 404


def test_deleting_a_link_keeps_the_step_without_it(api):
    lid = link(api, ME, TUSA)
    s = api.post("/api/sets", json={"name": "s", "steps": [{"song_id": ME}, {"song_id": TUSA, "link_id": lid}]}).json()
    api.delete(f"/api/links/{lid}")
    steps = api.get(f"/api/sets/{s['id']}").json()["steps"]
    assert len(steps) == 2 and steps[1]["link"] is None


def test_save_tonights_plays_as_a_set(api):
    lid = link(api, ME, TUSA)
    for i, (body) in enumerate([
        {"version_id": vid(api, "Danny Ocean Vs M83"), "played_at": "2026-12-02T22:00:00"},
        {"version_id": vid(api, "Tusa"), "played_at": "2026-12-02T22:04:00"},
        {"song_id": YONAGUNI, "played_at": "2026-12-02T22:08:00", "from_song_id": TUSA},
    ]):
        api.post("/api/plays", json=body)
    r = api.post("/api/sets/from-plays", json={"name": "Tonight", "since": "2026-12-02T21:00:00",
                                               "until": "2026-12-03T03:00:00"})
    assert r.status_code == 201
    s = r.json()
    assert s["origin"] == "play-log" and len(s["steps"]) == 3
    assert [st["link"]["id"] if st["link"] else None for st in s["steps"]] == [None, lid, None]
    assert s["steps"][2]["song"]["id"] == YONAGUNI and s["steps"][2]["version"] is None
    assert api.post("/api/sets/from-plays", json={"since": "2020-01-01T00:00:00", "until": "2020-01-02T00:00:00"}).status_code == 400


# --- the import leaves all of it alone ------------------------------------------------------


def test_a_reimport_keeps_recipes_feedback_and_sets(api):
    lid = link(api)
    api.post(f"/api/links/{lid}/recipe", json={"steps": ["Loop the outro", "Swap bass"], "note": "n"})
    api.post(f"/api/links/{lid}/feedback", json={"worked": True, "played_at": "2026-12-02T23:00:00"})
    s = api.post("/api/sets", json={"name": "Friday", "steps": [{"version_id": vid(api, "Danny Ocean Vs M83")},
                                                                 {"version_id": vid(api, "Tusa"), "link_id": lid}]}).json()
    before = api.get(f"/api/sets/{s['id']}").json()

    api.lib.run()  # the full import

    assert api.get(f"/api/links/{lid}/recipe").json()["steps"] == ["Loop the outro", "Swap bass"]
    assert api.get("/api/library").json()["links"][0]["worked_rate"] == 1.0
    after = api.get(f"/api/sets/{s['id']}").json()
    assert after["steps"] == before["steps"] and after["name"] == "Friday"
