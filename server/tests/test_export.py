"""Out to Rekordbox: the XML must read back through pyrekordbox's own reader, and never take a pad
Rekordbox already uses."""

import pytest
from fastapi.testclient import TestClient
from pyrekordbox import RekordboxXml

from djmap import rekordbox, rekordbox_export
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
    return connect(api.lib.db_path).execute("SELECT id FROM version WHERE file_name LIKE ?", (file_start + "%",)).fetchone()[0]


def test_empty_library_gives_a_valid_file(tmp_path):
    conn = connect(tmp_path / "empty.db")
    rep = rekordbox_export.write(conn, tmp_path / "out.xml")
    assert (rep.tracks, rep.playlists, rep.hot_cues) == (0, 0, 0)
    assert "No Rekordbox database copy has been read" in rep.warnings[0]
    x = RekordboxXml(tmp_path / "out.xml")
    assert x.num_tracks == 0 and x.get_tracks() == []
    assert x.get_playlist("Another Round").get_playlists() == []
    assert rekordbox.read_xml(tmp_path / "out.xml").tracks == []


def build_night(api):
    """A set and two recipes, on top of the fixture, whose Rekordbox XML gave the Mil Tequilas
    mashup hot cues on pads A and B and a memory cue."""
    mil, yon, tusa = vid(api, "Mil Tequilas"), vid(api, "Yonaguni"), vid(api, "Tusa")
    me_yon = api.post("/api/links", json={"from_song_id": ME, "to_song_id": YONAGUNI}).json()["id"]
    tusa_me = api.post("/api/links", json={"from_song_id": TUSA, "to_song_id": ME}).json()["id"]
    r = api.post(f"/api/links/{me_yon}/recipe", json={
        "out_marker": {"label": "after the hook", "time_s": 60.0}, "in_marker": {"label": "intro", "time_s": 12.5},
        "out_version_id": mil, "in_version_id": yon, "steps": ["Loop 4 bars", "Bass swap"]})
    assert r.status_code == 201
    # its in point sits exactly on a cue Rekordbox already has: no second cue there
    api.post(f"/api/links/{tusa_me}/recipe", json={"in_marker": {"time_s": 32.025}, "out_marker": "hot cue C"})
    api.post("/api/sets", json={"name": "Friday", "steps": [
        {"version_id": tusa}, {"song_id": ME, "link_id": tusa_me}, {"version_id": mil, "link_id": tusa_me}]})
    api.post("/api/sets", json={"name": "Friday", "steps": [{"song_id": TUSA}]})
    # a draft is not his yet: it stays out of Rekordbox
    tusa_yon = api.post("/api/links", json={"from_song_id": TUSA, "to_song_id": YONAGUNI}).json()["id"]
    api.post(f"/api/links/{tusa_yon}/recipe", json={"in_marker": {"time_s": 99.0}, "in_version_id": yon, "status": "draft"})
    return mil, yon, tusa


def test_export_round_trips_through_pyrekordbox(api, tmp_path):
    mil, yon, tusa = build_night(api)
    conn = connect(api.lib.db_path)
    rep = rekordbox_export.write(conn, tmp_path / "another-round.xml")
    assert (rep.tracks, rep.playlists) == (3, 2)
    assert rep.hot_cues == 2 and rep.memory_cues == 0 and rep.rekordbox_cues_kept == 3
    assert any("song 'me-rehuso--danny-ocean' has no single file" in s for s in rep.skipped)
    assert any("'hot cue C' has no time" in s for s in rep.skipped)

    x = RekordboxXml(tmp_path / "another-round.xml")
    tracks = {int(t["TrackID"]): t for t in x.get_tracks()}
    assert set(tracks) == {tusa, mil, yon}
    paths = dict(conn.execute("SELECT id, path FROM version").fetchall())
    for tid, t in tracks.items():
        # pyrekordbox drops the leading slash of a Mac path when it decodes; the rest must match
        assert "/" + t["Location"] == paths[tid]

    marks = {tid: sorted((m["Num"], round(m["Start"], 3)) for m in t.marks) for tid, t in tracks.items()}
    # Mil Tequilas: Rekordbox's own A (32.025), B loop (150.0) and memory cue (0.025) kept; the out
    # point wanted B, found it taken, and went to C
    assert marks[mil] == [(-1, 0.025), (0, 32.025), (1, 150.0), (2, 60.0)]
    assert marks[yon] == [(0, 12.5)]  # the in point on pad A; the draft's 99.0 is not there
    assert marks[tusa] == []
    names = {m["Name"] for m in tracks[mil].marks}
    assert "Out to Yonaguni: after the hook" in names and "drop" in names

    friday = x.get_playlist("Another Round", "Friday")
    assert [int(k) for k in friday.get_tracks()] == [tusa, mil]
    assert [int(k) for k in x.get_playlist("Another Round", "Friday (2)").get_tracks()] == [tusa]

    # and our own reader gets the same paths back, exact
    back = rekordbox.read_xml(tmp_path / "another-round.xml")
    assert {t.path for t in back.tracks} == {paths[i] for i in (tusa, mil, yon)}


def test_rekordbox_fields_are_written_back_as_they_were(api, tmp_path):
    build_night(api)
    x_tracks = {t["Name"]: t for t in RekordboxXml(rekordbox_export.write(connect(api.lib.db_path), tmp_path / "o.xml").path).get_tracks()}
    mil = x_tracks["Mil Tequilas x Me Rehúso"]  # Rekordbox's own title, genre and key for it
    assert (mil["Genre"], mil["Tonality"], mil["AverageBpm"]) == ("Mashup", "8A", 105.0)


def test_full_pads_fall_back_to_a_memory_cue(api, tmp_path):
    mil = vid(api, "Mil Tequilas")
    conn = connect(api.lib.db_path)
    rb_id = conn.execute("SELECT rb_id FROM rekordbox_track WHERE version_id=?", (mil,)).fetchone()[0]
    with conn:
        conn.executemany("INSERT INTO cue (rb_id, kind, type, num, start_s, name, source_ref) VALUES (?,?,?,?,?,?,?)",
                         [(rb_id, "hot", "cue", n, 200.0 + n, f"pad {n}", f"test:{n}") for n in range(2, 8)])
    link = api.post("/api/links", json={"from_song_id": ME, "to_song_id": TUSA}).json()["id"]
    api.post(f"/api/links/{link}/recipe", json={"out_marker": {"time_s": 77.0}, "out_version_id": mil})
    rep = rekordbox_export.write(conn, tmp_path / "o.xml")
    assert rep.memory_cues == 1 and rep.hot_cues == 0
    t = next(t for t in RekordboxXml(tmp_path / "o.xml").get_tracks() if int(t["TrackID"]) == mil)
    assert (-1, 77.0) in [(m["Num"], m["Start"]) for m in t.marks]
    assert sorted(m["Num"] for m in t.marks if m["Num"] >= 0) == list(range(8))  # his eight pads, untouched


def test_warns_while_rekordbox_points_at_old_paths(api, tmp_path):
    build_night(api)
    rep = rekordbox_export.write(connect(api.lib.db_path), tmp_path / "o.xml")
    w = rep.warnings[0]
    assert "Rekordbox still points 6 tracks at their old place" in w  # 4 moved, 1 found by name, 1 missing
    assert "/OLD/Remixes Spotify" in w and "/Volumes/USB" in w
    assert "1 of them are in this file" in w  # Mil Tequilas; Yonaguni and Tusa are not in Rekordbox


def test_recipe_marker_files_must_hold_their_song(api):
    link = api.post("/api/links", json={"from_song_id": ME, "to_song_id": TUSA}).json()["id"]
    r = api.post(f"/api/links/{link}/recipe", json={"out_version_id": vid(api, "Tusa")})
    assert r.status_code == 400 and "does not hold" in r.json()["detail"]
    assert api.post(f"/api/links/{link}/recipe", json={"status": "maybe"}).status_code == 422


def test_library_says_when_each_song_and_file_arrived(api):
    songs = api.get("/api/library").json()["songs"]
    me = next(s for s in songs if s["id"] == ME)
    assert me["added_at"] and all(v["added_at"] for v in me["versions"])
    assert me["added_at"] == min(v["added_at"] for v in me["versions"])


def test_placements_stay_in_the_layout_space(api):
    assert api.put(f"/api/placements/{ME}", json={"x": 412, "y": 300}).status_code == 400
    assert api.put(f"/api/placements/{ME}", json={"x": 1.0, "y": 0.0}).status_code == 200


def test_cli_writes_the_file(api, tmp_path, capsys, monkeypatch):
    from djmap import cli

    out = tmp_path / "export" / "x.xml"
    assert cli.main(["--db", str(api.lib.db_path), "export-rekordbox", "--out", str(out)]) == 0
    printed = capsys.readouterr().out
    assert out.exists() and "WARNING: Rekordbox still points" in printed and "Nothing was loaded" in printed
