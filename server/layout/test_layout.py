# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["numpy>=2"]
# ///
"""Tests for the map layout, run on both map versions. Run: uv run --script server/layout/test_layout.py

1. Same input, same positions.
2. Adding 20 songs moves no song already on the map.
3. A pinned song never moves.
4. Every song lands inside its genre's region (a bubble, or in v2 the reggaeton river within its
   stretch of years), except songs scored as truly between two genres, which sit on the stretch
   between those two.
Also: similarity is measured in the full song space and never changes with the drawing; the 2D
map keeps far more of each song's true nearest songs than chance; v2's river runs in time order.
Each runs on a made-up library; the last also runs on Rafa's real songs and scores when present.
"""

from __future__ import annotations

import copy
import random
import sys
import traceback
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layoutlib as L  # noqa: E402

CONFIGS = {
    "v1": L.load_config(),
    "v2": L.load_config(L.HERE / "config-v2.toml"),
}
ARTISTS = [f"artist {i}" for i in range(25)]


def fake_library(cfg: dict, n: int, seed: int, prefix: str = "s") -> tuple[list[L.Song], dict]:
    """n songs, like a real library: each artist has a home genre and an era; some songs feature
    a second artist; some sit between two genres; some years are low-confidence or unknown."""
    gids = [g["id"] for g in cfg["genres"]]
    big = {"open", "new", "reggaeton", "gringada", "edm", "pop"}
    rnd = random.Random(seed)
    home = {a: (gids[k % len(gids)], 2002 + (k * 7) % 22) for k, a in enumerate(ARTISTS)}
    weights = [3 if gids[k % len(gids)] in big else 1 for k in range(len(ARTISTS))]
    songs, scores = [], {}
    for i in range(n):
        sid = f"{prefix}{i:03d}"
        lead = rnd.choices(ARTISTS, weights)[0]
        artists = [lead] + (rnd.sample([a for a in ARTISTS if a != lead], 1) if rnd.random() < 0.3 else [])
        g, era = home[lead]
        mix = {g: 1.0}
        if rnd.random() < 0.2:  # a song between two neighbouring genres
            g2 = gids[(gids.index(g) + rnd.choice([-1, 1])) % len(gids)]
            mix = {g: 0.55, g2: 0.45}
        elif rnd.random() < 0.3:  # a light second genre: still inside its region
            g2 = rnd.choice([x for x in gids if x != g])
            mix = {g: 0.8, g2: 0.2}
        conf = rnd.choice(["high", "high", "high", "medium", "low"])
        songs.append(L.Song(id=sid, title=f"Song {sid}", artists=artists))
        scores[sid] = {
            "genre": mix,
            "year": era + rnd.randint(-2, 2) if rnd.random() > 0.1 else None,
            "energy": round(rnd.random(), 2),
            "mood": round(rnd.random(), 2),
            "scene": rnd.choice(["Puerto Rico", "Colombia", "Spain", None]),
            "confidence": conf,
        }
    return songs, scores


def full(cfg, songs, scores, pins=None):
    feats = L.build_features(songs, scores, cfg)
    return feats, L.layout_full(feats, cfg, pins or {})


def as_prev(cfg, feats, res, pins=None) -> dict:
    return L.to_json(res, feats, cfg, pins or {}, "test", {})


def check_regions(feats, res, pins=(), tol=1e-9) -> None:
    """tol: 1e-4 where positions were read back from the saved file, which rounds to 5 decimals."""
    reg = res.regions
    for i, sid in enumerate(feats.ids):
        if sid in pins:
            continue
        x = res.X[i]
        if reg.kind[i] == L.BETWEEN:
            a, b = reg.p[i], reg.q[i]
            seg = b - a
            t = float((x - a) @ seg / (seg @ seg))
            assert L.T_LO - tol <= t <= L.T_HI + tol, f"{sid} is not between its two genres (t={t:.2f})"
            off = float(np.linalg.norm(x - (a + t * seg)))
            assert off <= reg.rad[i] + tol, f"{sid} strays {off:.4f} off the line between its two genres"
            # and it is not deep inside either genre
            assert np.linalg.norm(x - a) >= 0.2 * np.linalg.norm(seg) - tol
            assert np.linalg.norm(x - b) >= 0.2 * np.linalg.norm(seg) - tol
        else:
            assert L.inside(res.X, reg, i, tol), f"{sid} is outside its region (kind {reg.kind[i]})"
        assert 0 <= x[0] <= 1 and 0 <= x[1] <= 1, f"{sid} is off the map at {x}"


def each_config(fn):
    def run():
        for name, cfg in CONFIGS.items():
            try:
                fn(cfg)
            except AssertionError as e:
                raise AssertionError(f"[{name}] {e}") from e
    run.__name__ = fn.__name__
    return run


# ---------------------------------------------------------------- the four tests


@each_config
def test_same_input_same_positions(cfg):
    songs, scores = fake_library(cfg, 120, seed=1)
    _, a = full(cfg, songs, scores)
    _, b = full(cfg, songs, scores)
    assert np.array_equal(a.X, b.X), "two runs on the same input gave different maps"
    _, c = full(cfg, list(reversed(songs)), scores)
    assert np.array_equal(a.X, c.X), "the same songs in another order gave a different map"


@each_config
def test_adding_20_songs_moves_no_existing_song(cfg):
    songs, scores = fake_library(cfg, 120, seed=2)
    feats, res = full(cfg, songs, scores)
    prev = as_prev(cfg, feats, res)
    more, more_scores = fake_library(cfg, 20, seed=3, prefix="new")
    all_songs = sorted(songs + more, key=lambda s: s.id)
    feats2 = L.build_features(all_songs, {**scores, **more_scores}, cfg)
    res2 = L.layout_incremental(feats2, cfg, prev, {})
    assert len(res2.placed_new) == 20
    for sid, p in prev["songs"].items():
        x = res2.X[feats2.index[sid]]
        assert (x[0], x[1]) == (p["x"], p["y"]), f"{sid} moved from {p['x']},{p['y']} to {x}"
    check_regions(feats2, res2, pins=set(prev["songs"]), tol=1e-4)
    new_idx = [feats2.index[s.id] for s in more]
    d = np.linalg.norm(res2.X[new_idx][:, None, :] - res2.X[None, :, :], axis=2)
    d[np.arange(len(new_idx)), new_idx] = np.inf
    assert d.min() >= res2.gap * 0.5, f"a new song sits on top of another ({d.min():.4f})"


@each_config
def test_pinned_song_never_moves(cfg):
    songs, scores = fake_library(cfg, 120, seed=4)
    pins = {"s005": (0.93, 0.07), "s040": (0.5, 0.5)}  # one far outside any genre
    feats, res = full(cfg, songs, scores, pins)
    for sid, xy in pins.items():
        assert tuple(res.X[feats.index[sid]]) == xy, f"{sid} moved in a full layout"
    prev = as_prev(cfg, feats, res, pins)
    assert prev["songs"]["s005"]["pinned"] and prev["songs"]["s005"]["source"] == "rafa"
    more, more_scores = fake_library(cfg, 20, seed=5, prefix="new")
    feats2 = L.build_features(sorted(songs + more, key=lambda s: s.id), {**scores, **more_scores}, cfg)
    res2 = L.layout_incremental(feats2, cfg, prev, pins)
    for sid, xy in pins.items():
        assert tuple(res2.X[feats2.index[sid]]) == xy, f"{sid} moved when songs were added"
    check_regions(feats, res, pins)


@each_config
def test_every_song_inside_its_region_or_between(cfg):
    songs, scores = fake_library(cfg, 160, seed=6)
    feats, res = full(cfg, songs, scores)
    kinds = list(res.regions.kind)
    assert kinds.count(L.BETWEEN) >= 10, "the made-up library should have songs between genres"
    check_regions(feats, res)


# ---------------------------------------------------------------- more


@each_config
def test_similarity_does_not_depend_on_the_map(cfg):
    """XY is only for drawing: reordering the wheel or resizing it changes no distance."""
    songs, scores = fake_library(cfg, 80, seed=8)
    a = L.distances(L.build_features(songs, scores, cfg), cfg)
    cfg2 = copy.deepcopy(cfg)
    cfg2["genres"] = list(reversed(cfg2["genres"]))
    cfg2["map"]["min_songs"] = 40
    if "river" in cfg2:
        cfg2["river"].update(half_width=0.2, by_rank=0.0, slack=0.1)
    f2 = L.build_features(songs, scores, cfg2)
    b = L.distances(f2, cfg2)
    assert np.allclose(a, b, atol=1e-12), "a distance changed when only the drawing changed"
    res = L.layout_full(f2, cfg2, {})
    assert np.allclose(res.D, a, atol=1e-12)


@each_config
def test_map_keeps_true_neighbours_far_better_than_chance(cfg):
    songs, scores = fake_library(cfg, 160, seed=9)
    feats, res = full(cfg, songs, scores)
    q = L.neighbour_quality(res.D, res.X, res.regions)["true_10_in_screen_10"]
    assert q["kept"] >= 3 * q["by_chance"], f"only {q['kept']:.0%} of true neighbours kept on screen"


def test_river_runs_in_time_order():
    """v2: along the reggaeton river, older songs sit toward the old end, newer toward the new."""
    cfg = CONFIGS["v2"]
    songs, scores = fake_library(cfg, 200, seed=10)
    feats, res = full(cfg, songs, scores)
    reg = res.regions
    on = np.flatnonzero(reg.kind == L.RIVER)
    assert on.size >= 20
    b = res.geom["bubbles"][cfg["river"]["genre"]]
    v = res.X[on] - np.array([b["x"], b["y"]])
    ang = np.arctan2(v[:, 1], v[:, 0])
    ang = ang + 2 * np.pi * np.ceil((b["a_new"] - 1e-9 - ang) / (2 * np.pi))  # onto the river's angles
    along = (b["a_old"] - ang) / (b["a_old"] - b["a_new"])  # 0 old end, 1 new end
    ranks = lambda x: np.argsort(np.argsort(x, kind="stable"), kind="stable")  # noqa: E731
    rho = np.corrcoef(ranks(along), ranks(res.ty[on]))[0, 1]
    assert rho >= 0.9, f"the river is not in time order (rank correlation {rho:.2f})"
    # every river song sits within its slack of the place its year sets
    edge = (res.gap / 2) / b["r"] / (b["a_old"] - b["a_new"])  # the river's ends keep half a dot clear
    assert np.all(np.abs(along - reg.tl[on]) <= cfg["river"]["slack"] + edge + 1e-6)


def test_wheel_order_comes_from_the_data():
    """v2: the order is the same every run, keeps every genre, ends with the river; a config order wins."""
    cfg = CONFIGS["v2"]
    songs, scores = fake_library(cfg, 160, seed=11)
    feats = L.build_features(songs, scores, cfg)
    D = L.distances(feats, cfg)
    a = L.resolve_wheel(feats, D, cfg)
    b = L.resolve_wheel(feats, D, cfg)
    ids = [g["id"] for g in a["genres"]]
    assert ids == [g["id"] for g in b["genres"]], "the wheel order changed between two runs"
    assert sorted(ids) == sorted(g["id"] for g in cfg["genres"])
    assert ids[-1] == cfg["river"]["genre"], "the river should close the list"
    hues = [g["hue"] for g in a["genres"]]
    assert len(set(hues)) == len(hues)
    forced = copy.deepcopy(cfg)
    forced["order"] = [g["id"] for g in reversed(cfg["genres"])]
    c = L.resolve_wheel(feats, D, forced)
    assert [g["id"] for g in c["genres"]][:3] == forced["order"][:3] or c["order_from"] == "config"


def test_files_sit_by_their_songs():
    """v2: a file is drawn near its song (a mashup: between its songs), leaning toward where it truly sits."""
    cfg = CONFIGS["v2"]
    songs, scores = fake_library(cfg, 120, seed=12)
    feats, res = full(cfg, songs, scores)
    rnd = random.Random(13)
    vsc = {}
    for k in range(60):
        a, b = rnd.sample(songs, 2)
        if k % 2:
            vsc[f"remix-{k}"] = {"song_ids": [a.id], "kind": "remix", "genre": {"edm": 0.6, **{g: 0.4 * w for g, w in scores[a.id]["genre"].items()}},
                                 "energy": 0.8, "english": 0.0}
        else:
            mix = {}
            for s in (a, b):
                for g, w in scores[s.id]["genre"].items():
                    mix[g] = mix.get(g, 0) + w / 2
            vsc[f"mashup-{k}"] = {"song_ids": [a.id, b.id], "kind": "mashup", "genre": mix, "energy": 0.7, "english": 0.0}
    vf = L.build_version_features(vsc, feats, cfg)
    allf = L.concat_features(feats, vf)
    sats = L.place_versions(res, feats, vf, vsc, L.distances(allf, cfg), cfg)
    reach = cfg["versions"]["reach"] * res.gap
    for path, sat in sats.items():
        idx = [feats.index[s] for s in vsc[path]["song_ids"]]
        base = res.X[idx].mean(axis=0)
        assert np.allclose(sat["from"], base, atol=1e-5), f"{path} is not anchored on its song(s)"
        d = float(np.hypot(sat["x"] - base[0], sat["y"] - base[1]))
        assert d <= max(reach, 0.9 * res.gap) * 1.6 + 1e-6, f"{path} drifted {d:.3f} from its song"


def test_one_song_mode_moves_nothing():
    """The inbox's path: other files in and out, and --only places one new song and nothing else."""
    import json
    import tempfile

    import place

    for name, cfg in CONFIGS.items():
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            songs, scores = fake_library(cfg, 90, seed=14)
            new, new_scores = fake_library(cfg, 2, seed=15, prefix="zz")

            def write(song_list, sc):
                names = {"songs": [{"id": s.id, "title": s.title, "artists": s.artists} for s in song_list], "versions": []}
                (tmp / "versions.json").write_text(json.dumps(names))
                doc = {"songs": sc}
                if name == "v2":  # two files, one of them for a song that will wait
                    doc["versions"] = {
                        "a.mp3": {"song_ids": [song_list[0].id], "kind": "remix", "genre": {"edm": 1.0}, "energy": 0.8, "english": 0},
                        "b.mp3": {"song_ids": [s.id for s in song_list if s.id == "zz001"], "kind": "remix",
                                  "genre": {"edm": 1.0}, "energy": 0.8, "english": 0}} if any(s.id == "zz001" for s in song_list) \
                        else {"a.mp3": {"song_ids": [song_list[0].id], "kind": "remix", "genre": {"edm": 1.0}, "energy": 0.8, "english": 0}}
                (tmp / "scores.json").write_text(json.dumps(doc))

            io = {"versions": tmp / "versions.json", "scores": tmp / "scores.json", "positions": tmp / "pos.json",
                  "neighbours": tmp / "nn.json", "preview": tmp / "p.html"}
            if name == "v2":
                io.update(positions_es=tmp / "pos-es.json", preview_es=tmp / "p-es.html")
                go = lambda **kw: place.run_v2(quiet=True, **io, **kw)  # noqa: E731
            else:
                go = lambda **kw: place.run(quiet=True, versions_path=io["versions"], scores_path=io["scores"],  # noqa: E731
                                            positions_path=io["positions"], neighbours_path=io["neighbours"],
                                            preview_path=io["preview"], **kw)
            write(songs, scores)
            go(full=True)
            before = json.loads((tmp / "pos.json").read_text())
            write(songs + new, {**scores, **new_scores})
            go(only=["zz000"])
            after = json.loads((tmp / "pos.json").read_text())
            for sid, p in before["songs"].items():
                q = after["songs"][sid]
                assert (q["x"], q["y"]) == (p["x"], p["y"]), f"[{name}] {sid} moved"
            assert "zz000" in after["songs"], f"[{name}] the named song was not placed"
            assert "zz001" not in after["songs"], f"[{name}] a song not named was placed"
            if name == "v2":
                assert after["versions"]["a.mp3"] == before["versions"]["a.mp3"], "[v2] a file already drawn moved"
                assert "b.mp3" not in after["versions"], "[v2] a waiting song's file was drawn"


def test_real_library_if_present():
    if not L.VERSIONS.exists():
        print("    (no data/names/versions.json: skipped)")
        return
    songs, _ = L.load_songs()
    for name, cfg, scores_path in (("v1", CONFIGS["v1"], L.SCORES),
                                   ("v2", CONFIGS["v2"], L.REPO / CONFIGS["v2"]["files"]["scores"])):
        doc = L.load_json(scores_path)
        if not doc:
            print(f"    ({scores_path.name} missing: {name} skipped)")
            continue
        feats = L.build_features(songs, doc["songs"], cfg, L.load_bpms())
        a = L.layout_full(feats, cfg, {})
        b = L.layout_full(feats, cfg, {})
        assert np.array_equal(a.X, b.X), f"[{name}] not the same twice"
        try:
            check_regions(feats, a)
        except AssertionError as e:
            raise AssertionError(f"[{name}] {e}") from e
        q = L.neighbour_quality(a.D, a.X, a.regions)["true_10_in_screen_30"]
        assert q["kept"] >= 5 * q["by_chance"], f"[{name}] only {q['kept']:.0%} of true neighbours kept"
    v2 = L.load_json(L.REPO / CONFIGS["v2"]["files"]["scores"])
    if v2:
        # Rafa's tests: Mon Amour is mostly Pop with some Reggaeton; his two examples sit between them
        mon = v2["songs"]["mon-amour--zzoilo"]["genre"]
        assert max(mon, key=mon.get) == "pop" and mon.get("reggaeton", 0) >= 0.2, f"Mon Amour scored {mon}"
        for k, c in (v2.get("calibration") or {}).items():
            g = sorted(c["genre"].items(), key=lambda kv: -kv[1])
            assert {g[0][0], g[1][0]} == {"pop", "reggaeton"} and g[1][1] >= 0.35, f"{k} is not between Pop and Reggaeton"
    es = L.load_json(L.REPO / CONFIGS["v2"]["files"]["positions_es"])
    if es and v2:
        cut = CONFIGS["v2"]["english"]["cutoff"]
        english = [s for s in es["songs"] if v2["songs"][s].get("english", 0) >= cut]
        assert not english, f"English songs on the Spanish map: {english[:3]}"
        assert "gringada" not in es["bubbles"], "the Spanish map has a Gringada bubble"


# ---------------------------------------------------------------- runner


def main() -> int:
    tests = [(k, v) for k, v in globals().items() if k.startswith("test_") and callable(v)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"pass  {name}")
        except Exception:
            failed += 1
            print(f"FAIL  {name}")
            traceback.print_exc()
    print(f"{len(tests) - failed} of {len(tests)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
