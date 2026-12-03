"""Write data/names/review.md: what Rafa should look at, ranked, one line each."""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

SHOWN = 15

# Most important first: whether two files hold the same song, then mixes with nothing inside,
# then files whose song is unknown, then everything else.
RANKS = [
    r"two different songs|more than one song|same title as|kept apart|not merged",
    r"no tracklist",
    r"which song this is, is unknown",
    r"English title",
    r"best-known song",
    r"",
]


def rank(reason: str) -> int:
    for n, pat in enumerate(RANKS):
        if re.search(pat, reason, re.I):
            return n
    return len(RANKS)


def short(name: str, n: int = 52) -> str:
    return name if len(name) <= n else name[: n - 1] + "…"


def write_review(versions: list[dict], songs: dict, out: Path, stamp: str,
                 remix_merged: list[str] = ()) -> None:
    by_reason: dict[str, list[str]] = defaultdict(list)
    for v in versions:
        if v["review"]:
            by_reason[v["review"]].append(v["name_fixed"])

    items = []
    for reason, names in by_reason.items():
        names = list(dict.fromkeys(names))
        if len(names) == 1:
            line = f"{short(names[0])}: {reason}"
        else:
            line = f"{len(names)} files, {reason}: {short(names[0], 40)} and {len(names) - 1} more"
        items.append((rank(reason), -len(names), reason, line))

    if remix_merged:
        items.append((0, 0, "remixes", f"Official remixes are filed under the original song "
                      f"({', '.join(remix_merged[:4])}{', …' if len(remix_merged) > 4 else ''}): "
                      f"say if you want any kept as its own song"))

    low_style = sorted(s["title"] for s in songs.values() if s["style_confidence"] == "low")
    if low_style:
        items.append((5, 0, "styles", f"{len(low_style)} of {len(songs)} songs have a low-confidence style "
                      f"guess, so their place on the map is a guess too"))

    # The same version saved twice: a wav in Rekordbox library and an mp3 copy elsewhere.
    twins = defaultdict(list)
    for v in versions:
        key = re.sub(r"\band\b", " ", re.sub(r"[^a-z0-9]+", " ", v["name_fixed"].lower())).split()
        twins[(" ".join(key), tuple(v["song_ids"]))].append(v["path"])
    doubled = [k for k, paths in twins.items() if len(paths) > 1]
    if doubled:
        items.append((5, 0, "twins", f"{len(doubled)} versions have the same name in two or more places (mostly a Lucas Cash wav "
                      f"in Rekordbox library and an mp3 in Singles or compressed): each file has its own entry"))

    items.sort(key=lambda x: (x[0], x[1], x[2]))
    lines = [
        "# File names: what needs your eye",
        "",
        f"From `server/names/read_names.py`, {stamp}. Most important first, one question per line. "
        "Every file named here has the same reason in its `review` field in `data/names/versions.json`.",
        "",
    ]
    for i, (_, _, _, line) in enumerate(items[:SHOWN], 1):
        lines.append(f"{i}. {line}")
    rest = len(items) - SHOWN
    if rest > 0:
        lines += ["", f"{rest} more on request."]
    text = "\n".join(lines) + "\n"
    if not out.exists() or out.read_text() != text:
        out.write_text(text)
