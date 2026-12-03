from fastapi.testclient import TestClient

from djmap.api import create_app


def client(lib):
    lib.run()
    return TestClient(create_app(lib.db_path, lib.names_path, inbox_dir=lib.inbox, drafts_path=lib.drafts))


def test_search_me_rehuso_lists_every_version_by_kind(lib):
    r = client(lib).get("/api/search", params={"q": "me rehuso"}).json()
    assert [s["id"] for s in r["songs"]] == ["me-rehuso--danny-ocean"]
    song = r["songs"][0]
    assert song["version_count"] == 4
    kinds = {g["kind"]: len(g["versions"]) for g in song["versions_by_kind"]}
    assert kinds == {"edit": 1, "mashup": 2, "transition": 1}
    assert [g["kind"] for g in song["versions_by_kind"]] == ["edit", "mashup", "transition"]
    assert song["last_played"] == "2026-11-20"
    mashup = next(g for g in song["versions_by_kind"] if g["kind"] == "mashup")["versions"]
    mil = next(v for v in mashup if v["name"].startswith("Mil"))
    assert {s["id"] for s in mil["songs"]} == {"mil-tequilas--el-alfa", "me-rehuso--danny-ocean"}
    assert mil["bpm"] == 105.0 and mil["in_rekordbox"] is True


def test_search_is_accent_case_and_mojibake_insensitive(lib):
    c = client(lib)
    for q in ["Me Rehúso", "ME REHUSO", "Reh£so", "rehus", "Titi Me PreguntÃ³", "tití", "beltran"]:
        r = c.get("/api/search", params={"q": q}).json()
        assert r["songs"] or r["other_versions"], q
    assert c.get("/api/search", params={"q": "Reh£so"}).json()["songs"][0]["id"] == "me-rehuso--danny-ocean"
    assert c.get("/api/search", params={"q": "zzzz"}).json() == {"query": "zzzz", "songs": [], "other_versions": []}


def test_search_shows_files_the_names_step_missed(lib):
    (lib.root / "Singles").mkdir()
    (lib.root / "Singles" / "Me Rehuso (Acapella).mp3").write_bytes(b"")
    r = client(lib).get("/api/search", params={"q": "me rehuso"}).json()
    assert [v["file_name"] for v in r["other_versions"]] == ["Me Rehuso (Acapella).mp3"]


def test_song_endpoint(lib):
    c = client(lib)
    s = c.get("/api/songs/me-rehuso--danny-ocean").json()
    assert s["title"] == "Me Rehúso" and "Me Reh£so" in s["aliases"] and s["placement"] is None
    assert c.get("/api/songs/nope").status_code == 404


def test_library_has_songs_and_mashup_links(lib):
    lib_ = client(lib).get("/api/library").json()
    assert lib_["counts"]["songs"] == 10
    pairs = {(l["from_song_id"], l["to_song_id"]) for l in lib_["implied_links"]}
    assert ("me-rehuso--danny-ocean", "yonaguni--bad-bunny") in pairs
    assert ("mil-tequilas--el-alfa", "me-rehuso--danny-ocean") in pairs
    assert len(pairs) == 5
    me = next(s for s in lib_["songs"] if s["id"] == "me-rehuso--danny-ocean")
    assert me["style"] == "reggaeton" and me["year"] == 2016 and me["artists"] == ["Danny Ocean"]
    assert me["bpm"] == 105  # the commonest BPM across its files when it has no plain original


def test_cors_allows_the_sketch_on_8420(lib):
    c = client(lib)
    ok = c.get("/api/health", headers={"Origin": "http://192.168.1.20:8420"})
    assert ok.headers.get("access-control-allow-origin") == "http://192.168.1.20:8420"
    other = c.get("/api/health", headers={"Origin": "http://evil.example:9999"})
    assert "access-control-allow-origin" not in other.headers
