"""Tests for the recipe-draft engine, on hand-written fakes (no files of his, no Rekordbox).

    uv run --with pytest pytest server/recipes -q
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine as E  # noqa: E402

SERVER_RECIPE_FIELDS = {"out_marker", "in_marker", "steps", "note", "source_url", "status",
                        "out_version_id", "in_version_id"}  # djmap/writes.py RECIPE_FIELDS


# --- fakes -----------------------------------------------------------------------------------


def grid(bpm, bars, first=0.0, variable=False):
    bar_s = 240.0 / bpm
    return {"bpm": bpm, "variable": variable, "beats": bars * 4, "first_beat_s": first,
            "last_beat_s": round(first + (bars * 4 - 1) * 60 / bpm, 3),
            "downbeats_s": [round(first + i * bar_s, 3) for i in range(bars)]}


def ph(name, bar, bars, bpm=100.0, on=True):
    return {"name": name, "kind": 0, "beat": (bar - 1) * 4 + 1, "bar": bar, "on_downbeat": on,
            "time_s": round((bar - 1) * 240.0 / bpm, 3), "beats": bars * 4, "fill": False}


def phrases(plist, end_bar):
    return {"mood": "high", "end_beat": (end_bar - 1) * 4 + 1, "end_bar": end_bar, "end_s": None, "list": plist}


def version(vid, songs, kind="original", bpm=100.0, bars=96, plist=None, end_bar=None, in_rb=True,
            analysed=True, key=None, name=None, cues=None, duration=None, made_by=None, variable=False):
    a = None
    if analysed:
        a = {"grid": grid(bpm, bars, variable=variable), "rb_id": str(vid), "key": key, "cues": cues or [],
             "phrases": phrases(plist, end_bar or bars) if plist else None}
    return {"id": vid, "name": name or f"File {vid}", "kind": kind, "made_by": made_by, "bpm": bpm, "key": None,
            "duration_s": duration or round(bars * 240.0 / bpm, 3), "in_rekordbox": in_rb, "present": True,
            "folder": "Rekordbox library" if in_rb else "New, not in Rekordbox/Singles",
            "song_ids": songs, "analysis": a}


def library(versions, songs=None, implied=(), neighbours=None, links=()):
    vs = {str(v["id"]): v for v in versions}
    ids = sorted({s for v in versions for s in v["song_ids"]} | set(songs or {}))
    S = {}
    for sid in ids:
        meta = (songs or {}).get(sid, {})
        S[sid] = {"title": meta.get("title", sid.replace("-", " ").title()), "artists": [], "style": meta.get("style", "reggaeton"),
                  "year": None, "bpm": meta.get("bpm"), "key": meta.get("key"),
                  "versions": sorted(v["id"] for v in versions if sid in v["song_ids"])}
    return {"schema": "recipe-inputs/1", "library_import": "2026-12-02T00:00:00", "rekordbox_copy": "fake.db",
            "anlz_copied": "fake", "songs": S, "versions": vs, "links": list(links),
            "implied_links": list(implied), "neighbours": neighbours or {}}


# --- key and tempo ---------------------------------------------------------------------------


def test_camelot_reads_both_notations():
    assert E.camelot("Am") == "8A"
    assert E.camelot("9a") == "9A"
    assert E.camelot("C#m") == "12A"
    assert E.camelot("Db") == "3B"
    assert E.camelot("Ebm") == "2A"
    assert E.camelot("E minor") == "9A"
    assert E.camelot("C") == "8B"
    assert E.camelot("nonsense") is None and E.camelot(None) is None


def test_key_gap_relations():
    assert E.key_gap("8A", "9A")["relation"] == "adjacent"
    assert E.key_gap("12A", "1A")["relation"] == "adjacent"  # the wheel wraps
    assert E.key_gap("Am", "C")["relation"] == "relative"
    assert E.key_gap("9A", "9a")["relation"] == "same"
    clash = E.key_gap("8A", "3B")
    assert clash["relation"] == "clash" and clash["compatible"] is False
    unknown = E.key_gap(None, "8A")
    assert unknown["relation"] == "unknown" and "first song" in unknown["advice"]


def test_tempo_gap_ways():
    assert E.tempo_gap(100, 103)["way"] == "blend"
    short = E.tempo_gap(100, 107)
    assert short["way"] == "short_blend" and "slower" in short["advice"]
    assert E.tempo_gap(95, 125)["way"] == "cut"
    up = E.tempo_gap(90, 180)
    assert up["way"] == "double_time" and up["relation"] == "double" and up["pct"] == 0.0
    down = E.tempo_gap(174, 90)
    assert down["way"] == "double_time" and down["relation"] == "half"
    assert "not in the FLX4 manual" in down["advice"]
    assert E.tempo_gap(None, 100)["way"] == "cut"


def test_bpm_range_in_name_and_file_bpm():
    assert E.bpm_range_in_name("Me Rehúso x Yonaguni (Luigi Beltrán 105-98 Transition Mashup)") == (105, 98)
    assert E.bpm_range_in_name("El Efecto x Dame (William Garezz Mashup) (90 - 98 Bpm)") == (90, 98)
    assert E.bpm_range_in_name("Remix 2019-2020") is None
    v = version(1, ["a"], bpm=100.0, name="A (100-120 Transition Re-Edit)")
    assert E.file_bpm(v, "in") == 100 and E.file_bpm(v, "out") == 120 and E.file_bpm(v) == 100.0


def test_file_label_is_short_and_findable():
    v = {"name": "Feid, Sech - Normal x 911 (IMATOLOSA Edit)", "made_by": "IMATOLOSA"}
    assert E.file_label(v) == "Normal x 911 (IMATOLOSA)"
    assert E.short_title("Déjala Que Vuelva (Jose Tena Edit)") == "Déjala Que Vuelva"


# --- out and in points -----------------------------------------------------------------------

SONG = [ph("Intro", 1, 8), ph("Up", 9, 8), ph("Chorus", 17, 16), ph("Down", 33, 16), ph("Up", 49, 8),
        ph("Chorus", 57, 16), ph("Chorus", 73, 8), ph("Outro", 81, 16)]


def test_out_point_blends_over_a_long_outro():
    v = version(1, ["a"], bars=96, plist=SONG, end_bar=97)
    out = E.out_point(v, 16, "blend")
    assert (out["phrase"], out["bar"], out["basis"]) == ("Outro", 81, "phrases")
    assert out["time_s"] == round(80 * 2.4, 3) and out["label"] == "Outro, 3:12"


def test_out_point_short_outro_falls_back_to_the_last_phrase_that_fits():
    plist = SONG[:-1] + [ph("Outro", 81, 2)]
    v = version(1, ["a"], bars=96, plist=plist, end_bar=83)
    out = E.out_point(v, 16, "blend")
    assert out["bar"] == 57 and out["phrase"] == "Chorus" and out["runway_bars"] == 26 - 0


def test_out_point_for_a_cut_is_where_the_last_chorus_ends():
    v = version(1, ["a"], bars=96, plist=SONG, end_bar=97)
    out = E.out_point(v, 8, "cut")
    assert out["bar"] == 81 and out["phrase_before"] == "Chorus" and out["label"].startswith("end of the Chorus")


def test_out_point_without_phrases_counts_8_bars_from_bar_1():
    v = version(1, ["a"], bars=100)
    out = E.out_point(v, 16, "blend")
    assert out["basis"] == "grid" and out["bar"] % 8 == 1 and out["runway_bars"] >= 16
    assert out["bar"] == 81


def test_out_point_without_a_grid_uses_the_length():
    v = version(1, ["a"], analysed=False, in_rb=False, duration=200.0, bpm=100.0)
    out = E.out_point(v, 16, "blend")
    assert out["basis"] == "length" and out["time_s"] == round(200 - 20 * 2.4, 1)


def test_in_point_skips_a_pickup_and_measures_the_intro():
    plist = [ph("Intro", 0, 8, on=False), ph("Up", 9, 8), ph("Chorus", 17, 16)]
    v = version(2, ["b"], bars=64, plist=plist, end_bar=64)
    inn = E.in_point(v)
    assert inn["bar"] == 1 and inn["intro_bars"] == 8 and inn["time_s"] == 0.0 and inn["phrase"] == "Intro"


def test_in_point_with_no_intro_says_so():
    v = version(2, ["b"], bars=64, plist=[ph("Chorus", 1, 16), ph("Up", 17, 8)], end_bar=64)
    inn = E.in_point(v)
    assert inn["intro_bars"] == 0 and "no intro" in inn["label"]


def test_his_cue_points_win_over_phrases():
    cues = [{"kind": "hot", "pad": "C", "time_s": 9.6, "loop_end_s": None},
            {"kind": "memory", "pad": None, "time_s": 192.0, "loop_end_s": None}]
    v = version(1, ["a"], bars=96, plist=SONG, end_bar=97, cues=cues)
    assert E.in_point(v)["label"] == "your hot cue C, 0:10"
    assert E.out_point(v, 16, "blend")["label"] == "your memory cue, 3:12"


def test_blend_bars_caps_by_intro_unless_in_the_outro():
    rules = E.RULES
    assert E.blend_bars({"runway_bars": 16, "phrase": "Outro"}, {"intro_bars": 2}, "blend", rules) == 16
    assert E.blend_bars({"runway_bars": 30, "phrase": "Chorus"}, {"intro_bars": 2}, "blend", rules) == 4
    assert E.blend_bars({"runway_bars": 30, "phrase": "Chorus"}, {"intro_bars": None}, "short_blend", rules) == 8
    assert E.blend_bars({"runway_bars": 15, "phrase": "Chorus"}, {"intro_bars": None}, "blend", rules) == 12


# --- choosing files --------------------------------------------------------------------------


def test_choose_files_prefers_a_solo_analysed_file_and_skips_files_with_both():
    lib = library([
        version(1, ["a", "b"], kind="mashup"),                       # holds both: left out
        version(2, ["a"], kind="remix", analysed=False, in_rb=False),  # not in Rekordbox
        version(3, ["a"], kind="extended"),
        version(4, ["b"], kind="intro", bpm=101.0),
        version(5, ["b"], kind="remix", bpm=125.0),                  # too far in tempo
    ])
    va, vb = E.choose_files(lib, "a", "b")
    assert (va["id"], vb["id"]) == (3, 4)


# --- whole drafts ----------------------------------------------------------------------------


def blend_lib():
    return library(
        [version(1, ["a"], bars=96, plist=SONG, end_bar=97),
         version(2, ["b"], bpm=102.0, bars=80, plist=[ph("Intro", 1, 16, 102.0), ph("Chorus", 17, 16, 102.0)], end_bar=80)],
        neighbours={"a": [{"id": "b", "distance": 0.05}]})


def test_blend_draft_is_timed_from_phrases_and_fits_the_server():
    lib = blend_lib()
    d = E.build_draft(lib, "a", "b", [{"kind": "neighbour", "rank": 1, "distance": 0.05}])
    assert d["way"] == "blend" and d["status"] == "draft" and d["data"]["phrases"] == "both"
    steps = d["recipe"]["steps"]
    assert 3 <= len(steps) <= 5
    assert "BEAT SYNC on" in steps[0] and steps[1].startswith("At 3:12 on A (Outro): PLAY B")
    assert any("swap the bass" in s for s in steps)
    assert set(d["recipe"]) == SERVER_RECIPE_FIELDS
    assert set(d["recipe"]["out_marker"]) <= {"label", "time_s", "cue"}
    assert d["recipe"]["in_marker"]["cue"] == "A"
    assert (d["recipe"]["out_version_id"], d["recipe"]["in_version_id"]) == (1, 2)
    assert d["confidence"]["level"] in ("high", "medium") and d["confidence"]["reasons"]


def test_cut_draft_loops_out_and_does_not_sync():
    lib = library([version(1, ["a"], bpm=95.0, bars=96, plist=SONG, end_bar=97),
                   version(2, ["b"], bpm=125.0, bars=96)],
                  songs={"a": {"style": "reggaeton"}, "b": {"style": "open format"}})
    d = E.build_draft(lib, "a", "b", [{"kind": "neighbour", "rank": 1, "distance": 0.1}])
    steps = d["recipe"]["steps"]
    assert d["way"] == "cut" and len(steps) == 4
    assert "BEAT SYNC off" in steps[0] and any("4 BEAT/EXIT" in s for s in steps)
    assert d["blend_bars"] is None
    assert any("too far to blend" in r for r in d["confidence"]["reasons"])
    assert any("Style changes" in r for r in d["confidence"]["reasons"])


def test_cut_suggests_a_transition_edit_that_walks_the_tempo():
    lib = library([version(1, ["a"], bpm=95.0), version(2, ["b"], bpm=125.0),
                   version(3, ["c", "d"], kind="transition", bpm=98.0, name="C x D (Luigi Beltrán 96-124 Transition)")])
    d = E.build_draft(lib, "a", "b", [{"kind": "neighbour", "rank": 1, "distance": 0.1}])
    assert "goes 96 to 124 BPM" in d["recipe"]["note"]


def test_double_time_draft_asks_to_check_sync():
    lib = library([version(1, ["a"], bpm=90.0), version(2, ["b"], bpm=180.0)])
    d = E.build_draft(lib, "a", "b", [{"kind": "neighbour", "rank": 1, "distance": 0.1}])
    assert d["way"] == "double_time" and "Try BEAT SYNC" in d["recipe"]["steps"][1]


def test_mashup_pair_says_play_the_file():
    lib = library([version(1, ["a"]), version(2, ["b"]),
                   version(7, ["a", "b"], kind="mashup", made_by="Luigi Beltrán", name="A x B (Luigi Beltrán Mashup)")],
                  implied=[{"from_song_id": "a", "to_song_id": "b", "kind": "mashup", "version_ids": [7]}])
    d = E.build_draft(lib, "a", "b", [{"kind": "mashup", "version_ids": [7]}])
    r = d["recipe"]
    assert d["way"] == "mashup" and r["steps"][0] == "Skip the blend: play the mashup."
    assert "A x B (Luigi Beltrán)" in r["steps"][1]
    assert (r["out_version_id"], r["in_version_id"]) == (7, 7) and "cue" not in r["in_marker"]
    assert "play that file" in r["note"] and d["gaps"]["bpm"]["into"] == "file"
    assert d["confidence"]["level"] == "high"


def test_mashup_not_in_rekordbox_says_import_first():
    lib = library([version(7, ["a", "b"], kind="mashup", analysed=False, in_rb=False)])
    d = E.build_draft(lib, "a", "b", [{"kind": "mashup", "version_ids": [7]}])
    assert d["recipe"]["steps"][1] == "Import it into Rekordbox first (in New, not in Rekordbox)."
    assert "No other file of A" in d["gaps"]["bpm"]["advice"]
    assert d["recipe"]["steps"][-1] == "A is only in this file: let it play into B."


def test_key_falls_back_to_the_song():
    lib = library([version(1, ["a"]), version(2, ["b"])], songs={"a": {"key": "9a"}, "b": {"key": "Em"}})
    d = E.build_draft(lib, "a", "b", [{"kind": "neighbour", "rank": 1, "distance": 0.1}])
    k = d["gaps"]["key"]
    assert k["relation"] == "same" and "another file of the song" in k["advice"] and d["data"]["key"] is True


def test_a_file_that_walks_the_tempo_ends_at_its_second_number():
    lib = library([version(1, ["a"], bpm=100.0, name="A (Luigi Beltrán 100-120 Transition Re-Edit)"),
                   version(2, ["b"], bpm=120.0)])
    d = E.build_draft(lib, "a", "b", [{"kind": "neighbour", "rank": 1, "distance": 0.1}])
    assert d["way"] == "blend" and d["gaps"]["bpm"]["from"] == 120
    assert any("walks 100 to 120" in r for r in d["confidence"]["reasons"])


def test_steps_name_the_file_when_the_song_only_lives_in_a_mashup():
    lib = library([version(1, ["a", "x"], kind="transition", name="A x X (Luigi Beltrán 100-102 Transition Mashup)"),
                   version(2, ["b"], bpm=102.0)])
    d = E.build_draft(lib, "a", "b", [{"kind": "neighbour", "rank": 1, "distance": 0.1}])
    assert " on A x X" in d["recipe"]["steps"][1]
    assert any("ends in another song" in r for r in d["confidence"]["reasons"])


# --- every pair ------------------------------------------------------------------------------


def full_lib():
    return library(
        [version(1, ["a"], bars=96, plist=SONG, end_bar=97), version(2, ["b"], bpm=102.0),
         version(3, ["c"], bpm=128.0), version(4, ["d"], bpm=64.0, analysed=False),
         version(9, ["a", "c"], kind="mashup")],
        implied=[{"from_song_id": "a", "to_song_id": "c", "kind": "mashup", "version_ids": [9]}],
        neighbours={"a": [{"id": "b", "distance": 0.02}, {"id": "c", "distance": 0.2}],
                    "b": [{"id": "a", "distance": 0.02}, {"id": "d", "distance": 0.3}],
                    "c": [{"id": "d", "distance": 0.1}], "d": [{"id": "c", "distance": 0.1}]},
        links=[{"id": 5, "from_song_id": "b", "to_song_id": "c"}])


def test_pairs_merge_every_source_for_one_pair():
    p = E.pairs(full_lib())
    assert [s["kind"] for s in p[("a", "c")]] == ["mashup", "neighbour"]
    assert p[("b", "c")] == [{"kind": "link", "link_id": 5}]
    assert len(p) == 7


def test_every_draft_is_complete():
    doc = E.build_all(full_lib())
    assert doc["counts"]["drafts"] == 7 and doc["counts"]["from_links"] == 1
    for row in doc["drafts"].values():
        for d in row.values():
            assert 3 <= len(d["recipe"]["steps"]) <= 5
            assert all(isinstance(s, str) and s for s in d["recipe"]["steps"])
            assert d["confidence"]["level"] in ("high", "medium", "low")
            assert set(d["recipe"]) == SERVER_RECIPE_FIELDS
    assert doc["drafts"]["a"]["c"]["way"] == "mashup"
    assert doc["drafts"]["b"]["c"]["confidence"]["reasons"].count("+ You drew this line.") == 1


def test_build_all_is_the_same_whatever_order_the_inputs_come_in():
    lib = full_lib()
    shuffled = json.loads(json.dumps(lib))
    shuffled["versions"] = dict(reversed(list(shuffled["versions"].items())))
    shuffled["songs"] = dict(reversed(list(shuffled["songs"].items())))
    shuffled["neighbours"] = dict(reversed(list(shuffled["neighbours"].items())))
    one = json.dumps(E.build_all(lib), ensure_ascii=False)
    assert one == json.dumps(E.build_all(lib), ensure_ascii=False)
    assert one == json.dumps(E.build_all(shuffled), ensure_ascii=False)
