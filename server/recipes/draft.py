# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Draft a recipe for every pair, from data/recipes/inputs.json (gather.py writes it).

    uv run --script server/recipes/draft.py

Writes data/recipes/drafts.json (every draft) and data/recipes/examples.md (ten for Rafa to react
to). Same inputs, same bytes: nothing here reads the clock.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine  # noqa: E402

ROOT = HERE.parents[1]
DIR = ROOT / "data" / "recipes"

# The ten examples, picked by Claude on 2026-12-02 to cover each kind of pair. If a pair is gone
# from a later run, its slot falls back to the first draft that fits the same description.
EXAMPLES = [
    ("me-rehuso--danny-ocean", "dejala-que-vuelva--piso-21", "Reggaeton into reggaeton, same tempo"),
    (None, None, "Reggaeton into reggaeton, phrases on both"),
    (None, None, "Reggaeton into reggaeton, a few BPM apart"),
    (None, None, "Reggaeton into house"),
    (None, None, "House into reggaeton"),
    (None, None, "Big BPM gap, half or double time"),
    (None, None, "A mashup pair"),
    (None, None, "A transition edit"),
    ("tarot--bad-bunny", "dakiti--bad-bunny", "The one pair with a key on both songs"),
    (None, None, "No phrase data on either song"),
]


def _all(doc: dict):
    for a, row in doc["drafts"].items():
        for b, d in row.items():
            yield d


def _style(inputs, sid):
    return inputs["songs"][sid].get("style") or "?"


def _is_reggaeton(inputs, sid, d, side):
    f = d["files"][side]
    bpm = f and f["bpm"]
    return _style(inputs, sid) in ("reggaeton", "new school", "old school") and bpm and bpm < 112


def _is_house(d, side):
    f = d["files"][side]
    return bool(f and f["bpm"] and 118 <= f["bpm"] <= 132)


FITS = {
    "Reggaeton into reggaeton, phrases on both": lambda i, d: d["way"] == "blend" and d["data"]["phrases"] == "both"
        and _is_reggaeton(i, d["from_song_id"], d, "out") and _is_reggaeton(i, d["to_song_id"], d, "in"),
    "Reggaeton into reggaeton, a few BPM apart": lambda i, d: d["way"] == "short_blend"
        and _is_reggaeton(i, d["from_song_id"], d, "out") and _is_reggaeton(i, d["to_song_id"], d, "in")
        and d["data"]["phrases"] != "none",
    "Reggaeton into house": lambda i, d: d["way"] == "cut" and _is_reggaeton(i, d["from_song_id"], d, "out")
        and _is_house(d, "in") and d["data"]["phrases"] != "none",
    "House into reggaeton": lambda i, d: d["way"] == "cut" and _is_house(d, "out")
        and _is_reggaeton(i, d["to_song_id"], d, "in"),
    "Big BPM gap, half or double time": lambda i, d: d["way"] == "double_time",
    "A mashup pair": lambda i, d: d["way"] == "mashup" and d["files"]["out"] and d["files"]["out"]["in_rekordbox"],
    "A transition edit": lambda i, d: d["way"] == "transition" and d["files"]["out"] and d["files"]["out"]["in_rekordbox"],
    "No phrase data on either song": lambda i, d: d["way"] in ("blend", "short_blend") and d["data"]["phrases"] == "none"
        and all(d["data"]["beat_grid"]),
    "Reggaeton into reggaeton, same tempo": lambda i, d: d["way"] == "blend",
    "The one pair with a key on both songs": lambda i, d: d["gaps"]["key"]["relation"] != "unknown",
}


def pick_examples(doc: dict, inputs: dict) -> list[tuple[str, dict]]:
    """Pinned pairs first, then each open slot takes the most trusted draft that fits it, with no
    pair and no first song used twice."""
    every = sorted(_all(doc), key=lambda d: (-d["confidence"]["score"], d["from_song_id"], d["to_song_id"]))
    chosen: list[dict | None] = []
    for a, b, why in EXAMPLES:
        chosen.append(doc["drafts"].get(a, {}).get(b) if a else None)
    used = {(d["from_song_id"], d["to_song_id"]) for d in chosen if d}
    for i, (a, b, why) in enumerate(EXAMPLES):
        if chosen[i] is None:
            froms = {u[0] for u in used}
            d = next((x for x in every if (x["from_song_id"], x["to_song_id"]) not in used
                      and x["from_song_id"] not in froms and FITS[why](inputs, x)), None)
            if d is not None:
                used.add((d["from_song_id"], d["to_song_id"]))
            chosen[i] = d
    return [(why, d) for (_, _, why), d in zip(EXAMPLES, chosen) if d is not None]


def _bpm(x) -> str:
    if not x:
        return "?"
    return f"{x:.0f}" if abs(x - round(x)) < 0.05 else f"{x:.1f}"


def render(i: int, why: str, d: dict, inputs: dict) -> str:
    S = inputs["songs"]
    sa, sb = S[d["from_song_id"]], S[d["to_song_id"]]
    who = lambda s: s["title"] + (f" ({', '.join(s['artists'][:2])})" if s["artists"] else "")
    fo, fi = d["files"]["out"], d["files"]["in"]
    g, k, c, r = d["gaps"]["bpm"], d["gaps"]["key"], d["confidence"], d["recipe"]
    src = ", ".join(
        "your line" if s["kind"] == "link" else
        f"nearest #{s['rank']} on the map" if s["kind"] == "neighbour" else
        f"a {s['kind']} file you own" for s in d["sources"])
    lines = [f"## {i}. {who(sa)} → {who(sb)}", "", f"*{why}.* Paired because: {src}.", ""]
    if d["way"] in engine.FILE_KINDS:
        lines.append(f"- **Play:** {fo['name']} ({_bpm(fo['bpm'])} BPM"
                     f"{'' if fo['in_rekordbox'] else ', not in Rekordbox yet'})")
    else:
        lines.append(f"- **Out of:** {fo['name'] if fo else '?'} ({_bpm(fo and fo['bpm'])} BPM, {_style(inputs, d['from_song_id'])})")
        lines.append(f"- **Into:** {fi['name'] if fi else '?'} ({_bpm(fi and fi['bpm'])} BPM, {_style(inputs, d['to_song_id'])})")
        bar = d['out'].get('bar')
        lines.append(f"- **Out point:** {d['out']['label']}"
                     + (f", bar {bar}" if bar and d['out']['basis'] != 'grid' else "")
                     + f" ({'from ' + d['out']['basis']})")
        lines.append(f"- **In point:** {d['in']['label']}"
                     + (f", {d['in']['intro_bars']}-bar intro" if d['in'].get('intro_bars') else "")
                     + f" ({'from ' + d['in']['basis']})")
    gp = "?" if g["pct"] is None else f"{g['pct']:+.1f}%"
    into = "Tempo into the file" if g.get("into") == "file" else "Tempo"
    rel = "" if g["relation"] in ("same", "unknown") else f", {g['relation']} time"
    lines.append(f"- **{into}:** {_bpm(g['from'])} → {_bpm(g['to'])} BPM ({gp}{rel}): {g['advice']}")
    lines.append(f"- **Key:** " + (f"{k['from']} → {k['to']}, {k['relation']}. {k['advice']}" if k["relation"] != "unknown"
                                  else k["advice"]))
    lines.append(f"- **Phrase data:** {d['data']['phrases']}")
    lines += ["", "Steps:", ""]
    lines += [f"{n}. {s}" for n, s in enumerate(r["steps"], 1)]
    lines += ["", f"Note: {r['note']}", "",
              f"Confidence: **{c['level']}** ({c['score']}).", ""]
    lines += [f"- {x}" for x in c["reasons"]]
    lines.append("")
    return "\n".join(lines)


def examples_md(doc: dict, inputs: dict) -> str:
    picks = pick_examples(doc, inputs)
    c = doc["counts"]
    head = [
        "# Recipe drafts: ten to react to",
        "",
        "Drafts, not recipes: nothing here is yours until you accept or rewrite it. Times are positions",
        "on the playing song's deck. Control names are from Pioneer's DDJ-FLX4 Instruction Manual",
        f"(DRI1804A, {engine.MANUAL['url']}).",
        "",
        f"Made from the library import of {doc['made_from']['library_import']} and Rekordbox's analysis",
        f"copied {doc['made_from']['anlz_copied']}. {c['drafts']} drafts in all, in `drafts.json`.",
        "Regenerate: `uv run --script server/recipes/draft.py`.",
        "",
        "What to tell Claude: for each, does the out point land where you would leave the song,",
        "and would you do these steps in this order?",
        "",
    ]
    body = [render(i, why, d, inputs) for i, (why, d) in enumerate(picks, 1)]
    return "\n".join(head) + "\n" + "\n".join(body)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--inputs", type=Path, default=DIR / "inputs.json")
    ap.add_argument("--out", type=Path, default=DIR / "drafts.json")
    ap.add_argument("--examples", type=Path, default=DIR / "examples.md")
    args = ap.parse_args()
    inputs = json.loads(args.inputs.read_text())
    doc = engine.build_all(inputs)
    args.out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    args.examples.write_text(examples_md(doc, inputs))
    c = doc["counts"]
    print(f"{c['drafts']} drafts -> {args.out.relative_to(ROOT)}; ways {c['by_way']}; "
          f"confidence {c['by_confidence']}; phrases {c['phrases']}; with key {c['with_key']}")


if __name__ == "__main__":
    main()
