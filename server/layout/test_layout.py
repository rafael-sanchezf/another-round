# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["numpy>=2"]
# ///
"""Tests for the map layout. Run: uv run --script server/layout/test_layout.py

1. Same input, same positions.
2. Adding 20 songs moves no song already on the map.
3. A pinned song never moves.
4. Every song lands inside its genre's bubble, except songs scored as truly between two genres,
   which sit on the stretch between those two bubbles.
Each runs on a made-up library; the last also runs on Rafa's real songs and scores when present.
"""

from __future__ import annotations

import random
import sys
import traceback
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layoutlib as L  # noqa: E402

CFG = L.load_config()
GIDS = [g["id"] for g in CFG["genres"]]
ARTISTS = [f"artist {i}" for i in range(25)]


def fake_library(n: int, seed: int, prefix: str = "s") -> tuple[list[L.Song], dict]:
    """n songs over the seven genres, some shared artists, some between two genres."""
    rnd = random.Random(seed)
    songs, scores = [], {}
    for i in range(n):
        sid = f"{prefix}{i:03d}"
        g = GIDS[rnd.choice([0, 0, 1, 2, 2, 3, 3, 3, 4, 5, 6])]
        mix = {g: 1.0}
        if rnd.random() < 0.2:  # a song between two neighbouring genres
            g2 = GIDS[(GIDS.index(g) + rnd.choice([-1, 1])) % len(GIDS)]
            mix = {g: 0.55, g2: 0.45}
        elif rnd.random() < 0.3:  # a light second genre: still inside its bubble
            g2 = rnd.choice([x for x in GIDS if x != g])
            mix = {g: 0.8, g2: 0.2}
        artists = rnd.sample(ARTISTS, rnd.choice([1, 1, 2]))
        songs.append(L.Song(id=sid, title=f"Song {sid}", artists=artists))
        scores[sid] = {
            "genre": mix,
            "year": rnd.randint(2000, 2024) if rnd.random() > 0.1 else None,
            "energy": round(rnd.random(), 2),
            "mood": round(rnd.random(), 2),
            "scene": rnd.choice(["Puerto Rico", "Colombia", "Spain", None]),
        }
    return songs, scores


def full(songs, scores, pins=None):
    feats = L.build_features(songs, scores, CFG)
    return feats, L.layout_full(feats, CFG, pins or {})


def as_prev(feats, res, pins=None) -> dict:
    return L.to_json(res, feats, CFG, pins or {}, "test", {})


def check_regions(feats, res, pins=(), tol=1e-9) -> None:
    """tol: 1e-4 where positions were read back from the saved file, which rounds to 5 decimals."""
    A, R = L.anchors(res.geom, CFG)
    for i, sid in enumerate(feats.ids):
        if sid in pins:
            continue
        kind, a, b = L.classify(feats.genre[i], CFG["map"]["between_min"])
        x = res.X[i]
        if kind == L.IN_BUBBLE:
            d = float(np.linalg.norm(x - A[a]))
            assert d <= R[a] + tol, f"{sid} is {d:.4f} from the {GIDS[a]} centre, radius {R[a]:.4f}"
        elif kind == L.BETWEEN:
            seg = A[b] - A[a]
            t = float((x - A[a]) @ seg / (seg @ seg))
            assert L.T_LO - tol <= t <= L.T_HI + tol, f"{sid} is not between {GIDS[a]} and {GIDS[b]} (t={t:.2f})"
            off = float(np.linalg.norm(x - (A[a] + t * seg)))
            assert off <= 0.5 * min(R[a], R[b]) + tol, f"{sid} strays {off:.4f} off the line between {GIDS[a]} and {GIDS[b]}"
            # and it is not deep inside either bubble
            assert np.linalg.norm(x - A[a]) >= 0.2 * np.linalg.norm(seg) - 1e-9
            assert np.linalg.norm(x - A[b]) >= 0.2 * np.linalg.norm(seg) - 1e-9
        assert 0 <= x[0] <= 1 and 0 <= x[1] <= 1, f"{sid} is off the map at {x}"


# ---------------------------------------------------------------- the four tests


def test_same_input_same_positions():
    songs, scores = fake_library(120, seed=1)
    _, a = full(songs, scores)
    _, b = full(songs, scores)
    assert np.array_equal(a.X, b.X), "two runs on the same input gave different maps"
    # and the order songs arrive in does not matter
    _, c = full(list(reversed(songs)), scores)
    assert np.array_equal(a.X, c.X), "the same songs in another order gave a different map"


def test_adding_20_songs_moves_no_existing_song():
    songs, scores = fake_library(120, seed=2)
    feats, res = full(songs, scores)
    prev = as_prev(feats, res)
    more, more_scores = fake_library(20, seed=3, prefix="new")
    all_songs = sorted(songs + more, key=lambda s: s.id)
    feats2 = L.build_features(all_songs, {**scores, **more_scores}, CFG)
    res2 = L.layout_incremental(feats2, CFG, prev, {})
    assert len(res2.placed_new) == 20
    for sid, p in prev["songs"].items():
        x = res2.X[feats2.index[sid]]
        assert (x[0], x[1]) == (p["x"], p["y"]), f"{sid} moved from {p['x']},{p['y']} to {x}"
    check_regions(feats2, res2, tol=1e-4)
    # the new songs keep their distance from the old ones
    new_idx = [feats2.index[s.id] for s in more]
    d = np.linalg.norm(res2.X[new_idx][:, None, :] - res2.X[None, :, :], axis=2)
    d[np.arange(len(new_idx)), new_idx] = np.inf
    assert d.min() >= res2.gap * 0.5, f"a new song sits on top of another ({d.min():.4f})"


def test_pinned_song_never_moves():
    songs, scores = fake_library(120, seed=4)
    pins = {"s005": (0.93, 0.07), "s040": (0.5, 0.5)}  # one far outside any bubble
    feats, res = full(songs, scores, pins)
    for sid, xy in pins.items():
        assert tuple(res.X[feats.index[sid]]) == xy, f"{sid} moved in a full layout"
    # a second full run, and adding songs after it, still leave them alone
    feats, res = full(songs, scores, pins)
    prev = as_prev(feats, res, pins)
    assert prev["songs"]["s005"]["pinned"] and prev["songs"]["s005"]["source"] == "rafa"
    more, more_scores = fake_library(20, seed=5, prefix="new")
    feats2 = L.build_features(sorted(songs + more, key=lambda s: s.id), {**scores, **more_scores}, CFG)
    res2 = L.layout_incremental(feats2, CFG, prev, pins)
    for sid, xy in pins.items():
        assert tuple(res2.X[feats2.index[sid]]) == xy, f"{sid} moved when songs were added"
    check_regions(feats, res, pins)


def test_every_song_inside_its_bubble_or_between():
    songs, scores = fake_library(160, seed=6)
    feats, res = full(songs, scores)
    kinds = [L.classify(r, CFG["map"]["between_min"])[0] for r in feats.genre]
    assert kinds.count(L.BETWEEN) >= 10, "the made-up library should have songs between genres"
    check_regions(feats, res)


def test_real_library_if_present():
    if not L.VERSIONS.exists():
        print("    (no data/names/versions.json: skipped)")
        return
    songs, _ = L.load_songs()
    doc = L.load_json(L.SCORES) or {}
    feats = L.build_features(songs, doc.get("songs", {}), CFG, L.load_bpms())
    a = L.layout_full(feats, CFG, {})
    b = L.layout_full(feats, CFG, {})
    assert np.array_equal(a.X, b.X)
    check_regions(feats, a)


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
