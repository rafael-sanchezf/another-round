"""Map v2 (Rafa's pick, 2026-12-03): genre, English, between and era per song, the map-wide parts at
the top of /api/library, and his drags and style fixes winning over every re-import."""

import copy
import json
import os
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from djmap.api import create_app

ME = "me-rehuso--danny-ocean"
MIL = "mil-tequilas--el-alfa"          # the names file guesses "new school"
YONAGUNI = "yonaguni--bad-bunny"
TUSA = "tusa--karol-g"
PARTY = "party-rock-anthem--lmfao"     # the names file guesses "open format"
NEVERITA = "neverita--bad-bunny"       # left out of the layout below

GENRES = [
    {"id": "gringada", "name": "Gringada", "about": "English-language pop", "english_only": True, "hue": 240.0},
    {"id": "merengueton", "name": "Merengueton", "about": "merengue and reggaeton", "hue": 0.0},
    {"id": "pop", "name": "Pop", "about": "Spanish-language pop", "hue": 40.0},
    {"id": "reggaeton", "name": "Reggaeton", "about": "old school to new school", "hue": 160.0},
]
V2 = {
    "model": "map-layout/2",
    "genres": GENRES,
    "space": "x and y from 0 to 1",
    "wheel": {"x": 0.46, "y": 0.5, "r": 0.35},
    "eras": {"from_score": 3, "blend": 1, "neighbours": 1},
    "bubbles": {"reggaeton": {"name": "Reggaeton", "hue": 160.0, "kind": "river", "x": 0.46, "y": 0.5, "r": 0.35},
                "gringada": {"name": "Gringada", "hue": 240.0, "x": 0.39, "y": 0.85, "r": 0.08}},
    "songs": {
        ME: {"x": 0.40, "y": 0.22, "pinned": False, "source": "map-layout/2", "genre": "reggaeton",
             "between": "pop", "era": 2017.0, "era_from": "score", "english": 0.0},
        MIL: {"x": 0.12, "y": 0.41, "pinned": False, "source": "map-layout/2", "genre": "merengueton",
              "era": 2019.0, "era_from": "score", "english": 0.0},
        YONAGUNI: {"x": 0.50, "y": 0.30, "pinned": False, "source": "map-layout/2", "genre": "reggaeton",
                   "between": "trap", "era": 2021.5, "era_from": "blend", "english": 0.1},
        TUSA: {"x": 0.60, "y": 0.25, "pinned": False, "source": "map-layout/2", "genre": "pop",
               "era": 2019.0, "era_from": "neighbours", "english": 0.0},
        PARTY: {"x": 0.39, "y": 0.86, "pinned": False, "source": "map-layout/2", "genre": "gringada",
                "era": None, "english": 1.0},
    },
    "versions": {},
}


def write(lib, doc):
    lib.positions.parent.mkdir(exist_ok=True)
    lib.positions.write_text(json.dumps(doc), encoding="utf-8")


def api(lib):
    return TestClient(create_app(lib.db_path, lib.names_path, lib.tmp / "layout" / "neighbours.json",
                                 inbox_dir=lib.inbox, drafts_path=lib.drafts))


def by_id(library):
    return {s["id"]: s for s in library["songs"]}


def test_v2_gives_each_song_its_genre_english_between_era_and_the_map(lib):
    write(lib, V2)
    lib.run()
    c = api(lib)
    out = c.get("/api/library").json()

    assert list(out["map"]) == ["model", "genres", "english_cutoff", "wheel", "eras", "bubbles"]
    assert out["map"]["model"] == "map-layout/2"
    assert out["map"]["genres"] == GENRES  # as-is, in wheel order
    assert out["map"]["english_cutoff"] == 0.5
    assert (out["map"]["wheel"], out["map"]["eras"], out["map"]["bubbles"]) == (V2["wheel"], V2["eras"], V2["bubbles"])

    songs = by_id(out)
    assert {k: songs[ME][k] for k in ("style", "english", "between", "era")} == \
        {"style": "reggaeton", "english": 0.0, "between": "pop", "era": 2017}
    assert (songs[MIL]["style"], songs[MIL]["between"]) == ("merengueton", None)  # not the names file's "new school"
    assert songs[YONAGUNI]["era"] == 2021.5  # a blended era keeps its half year
    assert (songs[PARTY]["style"], songs[PARTY]["english"], songs[PARTY]["era"]) == ("gringada", 1.0, None)
    # a song the layout has not scored keeps the names file's guess and has no map fields
    assert (songs[NEVERITA]["style"], songs[NEVERITA]["english"]) == ("reggaeton", None)
    assert songs[ME]["placement"]["group"] == "reggaeton"

    one = c.get(f"/api/songs/{MIL}").json()
    assert (one["style"], one["english"], one["between"], one["era"]) == ("merengueton", 0.0, None, 2019)
    hit = c.get("/api/search", params={"q": "party rock"}).json()["songs"][0]
    assert (hit["id"], hit["style"], hit["english"]) == (PARTY, "gringada", 1.0)


def test_no_layout_yet_means_no_map(lib):
    lib.run()
    out = api(lib).get("/api/library").json()
    assert out["map"] is None
    assert by_id(out)[MIL]["style"] == "new school"


def test_his_drags_and_style_fixes_survive_every_reimport(lib):
    write(lib, V2)
    lib.run()
    c = api(lib)
    assert c.put(f"/api/placements/{ME}", json={"x": 0.9, "y": 0.9}).status_code == 200
    fix = c.post("/api/corrections", json={"type": "set_song", "song_id": MIL, "style": "salsa"})
    assert fix.status_code == 201
    assert by_id(c.get("/api/library").json())[MIL]["style"] == "salsa"

    # the layout is re-run: it moves everything and drops Tusa
    doc = copy.deepcopy(V2)
    for e in doc["songs"].values():
        e["x"], e["y"] = 0.05, 0.05
    del doc["songs"][TUSA]
    write(lib, doc)
    lib.run()
    songs = by_id(c.get("/api/library").json())

    assert songs[ME]["placement"] == {"x": 0.9, "y": 0.9, "group": "reggaeton", "pinned": True, "source": "rafa"}
    assert songs[ME]["style"] == "reggaeton"  # a drag moves the dot; the genre still comes from the layout
    assert songs[MIL]["style"] == "salsa"
    assert songs[YONAGUNI]["placement"]["x"] == 0.05  # songs he never touched follow the layout
    assert songs[TUSA]["placement"] is None and songs[TUSA]["english"] is None  # left out: off the map
    assert songs[TUSA]["style"] == "reggaeton"  # back to the names file's guess

    # undoing his fix hands the style back to the layout
    assert c.delete(f"/api/corrections/{fix.json()['id']}").status_code == 204
    assert by_id(c.get("/api/library").json())[MIL]["style"] == "merengueton"


def test_neighbours_read_the_v2_items_and_skip_files(lib):
    write(lib, V2)
    lib.run()
    (lib.tmp / "layout" / "neighbours.json").write_text(json.dumps({
        "model": "map-layout/2",
        "items": {
            ME: [["Rekordbox library/Some Mashup.mp3", 0.01], [PARTY, 0.1], [YONAGUNI, 0.2]],
            "Rekordbox library/Some Mashup.mp3": [[ME, 0.01]],
        },
    }), encoding="utf-8")
    out = api(lib).get(f"/api/songs/{ME}/neighbours").json()
    assert out["model"] == "map-layout/2"
    assert [(n["id"], n["style"]) for n in out["neighbours"]] == [(PARTY, "gringada"), (YONAGUNI, "reggaeton")]


def test_going_back_to_map_v1_is_one_setting():
    def files(env_value):
        env = {k: v for k, v in os.environ.items() if k != "DJMAP_MAP"}
        if env_value:
            env["DJMAP_MAP"] = env_value
        out = subprocess.run([sys.executable, "-c", "from djmap import paths; "
                              "print(paths.POSITIONS_FILE.name, paths.NEIGHBOURS_FILE.name)"],
                             env=env, capture_output=True, text=True, check=True, cwd=Path(__file__).parents[1])
        return out.stdout.split()

    assert files(None) == ["positions-v2.json", "neighbours-v2.json"]
    assert files("v1") == ["positions.json", "neighbours.json"]
