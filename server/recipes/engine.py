"""Recipe drafts: a suggested way from one song into the next, from what Rekordbox computed.

Pure functions over the dict gather.py writes (data/recipes/inputs.json); nothing here touches the
disk or the network, so the tests feed it hand-written fakes. draft.py runs it on his library.

A draft is a suggestion. It becomes his recipe only when he accepts it (README, "Accepting").

Control names and what they do are from Pioneer's DDJ-FLX4 Instruction Manual (DRI1804A), read
2026-12-02 (MANUAL below): [CUE] p19, [PLAY/PAUSE] p19, [BEAT SYNC] p17, [4 BEAT/EXIT] p16 and
p54-55, EQ LOW p26, channel faders p28, [SMART FADER] p27 and p71-74, hot cues p56.
"""
from __future__ import annotations

import math
import re

ENGINE = "recipe-drafts/1"
MANUAL = {
    "title": "Pioneer DJ DDJ-FLX4 Instruction Manual (DRI1804A)",
    "url": "https://downloads.support.alphatheta.com/manuals/dj-controllers/DDJ-FLX4/DDJ-FLX4_DRI1804A_manual.pdf",
    "pages": {"CUE, PLAY/PAUSE": 19, "BEAT SYNC": 17, "4 BEAT/EXIT": "16, 54-55", "EQ LOW": 26,
              "channel fader": 28, "SMART FADER": "27, 71-74", "hot cues": 56},
}
PHRASE_DOC = "https://djl-analysis.deepsymmetry.org/rekordbox-export-analysis/anlz.html"

# Claude's defaults, his to change. Percent is the tempo gap after allowing half or double time.
RULES = {
    "sync_pct": 4.0,          # at or under: BEAT SYNC and a full blend
    "short_pct": 8.0,         # at or under: BEAT SYNC, but a short blend
    "half_double_pct": 4.0,   # one tempo within this of twice the other: a double-time blend
    "blend_bars": 16,
    "short_bars": 8,
    "min_bars": 4,
    "smart_fader_max_pct": 12.0,  # SMART FADER offered as the other way up to here (manual p71-74)
}

# Which file of a song to use, other things equal. Out of a song: a full-length cut; into one: a
# DJ intro edit first, since it opens on drums.
KIND_PREF = {
    "out": {"extended": 0.5, "original": 0.4, "edit": 0.3, "intro": 0.2, "remix": 0.1},
    "in": {"intro": 0.5, "extended": 0.4, "original": 0.3, "edit": 0.2, "remix": 0.1},
}
FILE_KINDS = ("mashup", "transition", "intro")  # implied-link kinds: a file that holds both songs

# --- small helpers ---------------------------------------------------------------------------


def fmt_time(s: float | None) -> str:
    if s is None:
        return "?"
    s = max(0, int(round(s)))
    return f"{s // 60}:{s % 60:02d}"


def short_title(title: str, limit: int = 22) -> str:
    """'Déjala Que Vuelva (Jose Tena Edit)' -> 'Déjala Que Vuelva'; long titles cut on a word."""
    t = re.split(r"\s*[\(\[]", title or "?", maxsplit=1)[0].strip() or (title or "?")
    if len(t) <= limit:
        return t
    cut = t[:limit].rsplit(" ", 1)[0]
    return (cut or t[:limit]).rstrip(" ,-x") + "…"


def file_label(v: dict, limit: int = 44) -> str:
    """A file name short enough for a step, still findable in Rekordbox's search:
    'Feid, Sech - Normal x 911 (IMATOLOSA Edit)' -> 'Normal x 911 (IMATOLOSA)'."""
    name = (v.get("name") or "?").strip()
    if " - " in name:
        left, right = name.split(" - ", 1)
        # Drop a leading artist list, keep the side that names the songs.
        name = right if (" x " in right.lower() or "," in left or len(left) < len(right)) else left
    base = re.split(r"\s*[\(\[]", name, maxsplit=1)[0].strip() or name
    who = v.get("made_by")
    label = f"{base} ({who})" if who and who.lower() not in base.lower() else base
    if len(label) <= limit:
        return label
    return label[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,-x(") + "…"


def pct(a: float, b: float) -> float:
    return (b - a) / a * 100.0


# --- key -------------------------------------------------------------------------------------

_CLASSIC = {  # classic key -> Camelot (8A is A minor, 8B is C major)
    "Am": "8A", "Em": "9A", "Bm": "10A", "F#m": "11A", "C#m": "12A", "G#m": "1A", "D#m": "2A",
    "A#m": "3A", "Fm": "4A", "Cm": "5A", "Gm": "6A", "Dm": "7A",
    "C": "8B", "G": "9B", "D": "10B", "A": "11B", "E": "12B", "B": "1B", "F#": "2B", "C#": "3B",
    "G#": "4B", "D#": "5B", "A#": "6B", "F": "7B",
}
_FLATS = {"Db": "C#", "Eb": "D#", "Gb": "F#", "Ab": "G#", "Bb": "A#"}


def camelot(key: str | None) -> str | None:
    """'9a', '9A', 'Em', 'E minor', 'Ebm', 'F# major' -> Camelot code, or None if unreadable.
    Rekordbox's alphanumeric keys use Camelot's numbers (from memory; README says so)."""
    if not key:
        return None
    k = key.strip()
    m = re.fullmatch(r"(1[0-2]|[1-9])\s*([ABab])", k)
    if m:
        return f"{int(m.group(1))}{m.group(2).upper()}"
    m = re.fullmatch(r"([A-Ga-g])([#b♯♭]?)\s*(m|min|minor|maj|major)?", k)
    if not m:
        return None
    note = m.group(1).upper() + m.group(2).replace("♯", "#").replace("♭", "b")
    note = _FLATS.get(note, note)
    minor = (m.group(3) or "").lower() in ("m", "min", "minor")
    return _CLASSIC.get(note + ("m" if minor else ""))


def key_gap(key_a: str | None, key_b: str | None) -> dict:
    ca, cb = camelot(key_a), camelot(key_b)
    if not ca or not cb:
        which = "both songs" if not ca and not cb else "the first song" if not ca else "the next song"
        return {"from": ca, "to": cb, "relation": "unknown", "compatible": None,
                "advice": f"Key unknown on {which}: Rekordbox's key analysis fills it in."}
    na, la, nb, lb = int(ca[:-1]), ca[-1], int(cb[:-1]), cb[-1]
    step = (nb - na) % 12
    if ca == cb:
        rel, ok, adv = "same", True, "Same key: blend the vocals freely."
    elif na == nb:
        rel, ok, adv = "relative", True, "Relative keys: blends cleanly."
    elif la == lb and step in (1, 11):
        rel, ok, adv = "adjacent", True, "Next to each other on the wheel: blends cleanly."
    elif la == lb and step in (2, 10):
        rel, ok, adv = "two steps", None, "Two steps apart: a lift, keep vocals from overlapping."
    else:
        rel, ok, adv = "clash", False, "Keys clash: overlap drums only, or cut."
    return {"from": ca, "to": cb, "relation": rel, "compatible": ok, "advice": adv}


# --- tempo -----------------------------------------------------------------------------------


def tempo_gap(bpm_a: float | None, bpm_b: float | None, rules: dict = RULES) -> dict:
    """How far apart, and the way that follows: blend, short_blend, double_time or cut."""
    if not bpm_a or not bpm_b:
        return {"from": bpm_a, "to": bpm_b, "pct": None, "relation": "unknown", "way": "cut",
                "advice": "BPM unknown: cut on the 1, by ear."}
    direct = pct(bpm_a, bpm_b)
    out = {"from": round(bpm_a, 2), "to": round(bpm_b, 2), "pct": round(direct, 1), "relation": "same"}
    if abs(direct) <= rules["sync_pct"]:
        way, adv = "blend", f"{abs(direct):.1f}% apart: BEAT SYNC and blend."
    elif abs(direct) <= rules["short_pct"]:
        way = "short_blend"
        adv = (f"{abs(direct):.1f}% apart: BEAT SYNC works, but keep the overlap short; the next song plays "
               f"{abs(direct):.0f}% {'slower' if direct > 0 else 'faster'} than normal while synced.")
    else:
        way, adv = "cut", f"{abs(direct):.0f}% apart: too far to blend. Cut on the 1 of a phrase."
        for rel, f in (("double", 2.0), ("half", 0.5)):
            p = pct(bpm_a * f, bpm_b)
            if abs(p) <= rules["half_double_pct"]:
                way, out["relation"], out["pct"] = "double_time", rel, round(p, 1)
                fast, slow = (bpm_b, bpm_a) if rel == "double" else (bpm_a, bpm_b)
                adv = (f"{fast:.0f} is about twice {slow:.0f} ({abs(p):.1f}% off): one beat of the slower song "
                       f"spans two of the faster. Rekordbox may have counted the {fast:.0f} at double time. "
                       "Whether BEAT SYNC matches at that ratio is not in the FLX4 manual: if the tempo jumps, "
                       "sync off and match with the TEMPO slider.")
                break
    out["way"] = way
    out["advice"] = adv
    return out


# --- files -----------------------------------------------------------------------------------


def file_bpm(v: dict, side: str | None = None) -> float | None:
    """The tempo the file starts at (side "in") or ends at (side "out"). A range in the name, such
    as '100-120 Transition', is the edit's own tempo walk: start, then end. Otherwise Rekordbox's
    grid, then the tempo the library server holds for the file."""
    r = bpm_range_in_name(v.get("name"))
    if r and side in ("in", "out"):
        return float(r[0] if side == "in" else r[1])
    a = v.get("analysis")
    if a and a["grid"].get("bpm"):
        return a["grid"]["bpm"]
    return v.get("bpm")


def tempo_walk_off_grid(v: dict | None, side: str) -> tuple[int, int, float] | None:
    """(start, end, grid BPM) when the name says the file changes tempo and Rekordbox's grid does
    not follow on that side, so times there are off."""
    if not v:
        return None
    r = bpm_range_in_name(v.get("name"))
    a = v.get("analysis")
    if not r or not a or a["grid"].get("variable"):
        return None
    g = a["grid"]["bpm"]
    edge = r[1] if side == "out" else r[0]
    return (r[0], r[1], g) if abs(pct(edge, g)) > 4.0 else None


def file_key(v: dict | None, song: dict | None = None) -> tuple[str | None, str | None]:
    """(key, where from): the file's own key, else the song's (read from another of its files)."""
    a = (v or {}).get("analysis")
    k = (a and a.get("key")) or (v or {}).get("key")
    if k:
        return k, "file"
    if song and song.get("key"):
        return song["key"], "song"
    return None, None


def side_score(v: dict, song_id: str, side: str) -> float:
    s = 0.0
    a = v.get("analysis")
    if a:
        s += 4
    elif v.get("in_rekordbox"):
        s += 2
    ids = v.get("song_ids") or []
    if ids == [song_id]:
        s += 3
    elif ids and ((side == "out" and ids[-1] == song_id) or (side == "in" and ids[0] == song_id)):
        s += 1
    if a and a.get("phrases"):
        s += 1
    if not v.get("present", True):
        s -= 10
    return s + KIND_PREF[side].get(v.get("kind"), 0.0)


def candidates(inputs: dict, song_id: str, other_id: str) -> list[dict]:
    vids = inputs["songs"].get(song_id, {}).get("versions", [])
    vs = [inputs["versions"][str(i)] for i in vids if str(i) in inputs["versions"]]
    solo = [v for v in vs if other_id not in (v.get("song_ids") or [])]
    return solo or vs


def choose_files(inputs: dict, a_id: str, b_id: str, rules: dict = RULES) -> tuple[dict | None, dict | None]:
    """The pair of files that makes the best transition: both analysed in Rekordbox, a file with just
    that song, close tempos. Files holding both songs are left out unless there is nothing else."""
    fit = {"blend": 2.0, "short_blend": 1.5, "double_time": 1.0, "cut": 0.0}
    best, best_key = (None, None), None
    for va in candidates(inputs, a_id, b_id):
        for vb in candidates(inputs, b_id, a_id):
            score = side_score(va, a_id, "out") + side_score(vb, b_id, "in")
            score += fit[tempo_gap(file_bpm(va, "out"), file_bpm(vb, "in"), rules)["way"]]
            k = (-score, va["id"], vb["id"])
            if best_key is None or k < best_key:
                best, best_key = (va, vb), k
    if best_key is None:  # one side has no file at all
        ca, cb = candidates(inputs, a_id, b_id), candidates(inputs, b_id, a_id)
        pick = lambda cs, sid, side: min(cs, key=lambda v: (-side_score(v, sid, side), v["id"])) if cs else None
        return pick(ca, a_id, "out"), pick(cb, b_id, "in")
    return best


def file_summary(v: dict | None, side: str) -> dict | None:
    if v is None:
        return None
    a = v.get("analysis")
    return {
        "version_id": v["id"], "name": v.get("name"), "kind": v.get("kind"), "made_by": v.get("made_by"),
        "bpm": file_bpm(v, side), "key": camelot(file_key(v)[0]), "duration_s": v.get("duration_s"),
        "in_rekordbox": bool(v.get("in_rekordbox")), "folder": v.get("folder"),
        "beat_grid": bool(a), "phrases": bool(a and a.get("phrases")),
        "song_ids": v.get("song_ids") or [],
    }


# --- grid and phrases ------------------------------------------------------------------------


def bar_time(v: dict, bar: int) -> float | None:
    """Start of a 1-based bar, from the grid; past its end, extended at the grid's tempo."""
    a = v.get("analysis")
    if not a:
        return None
    db = a["grid"]["downbeats_s"]
    if not db:
        return None
    if 1 <= bar <= len(db):
        return db[bar - 1]
    bar_s = 240.0 / a["grid"]["bpm"]
    return round(db[0] + (bar - 1) * bar_s, 3) if bar < 1 else round(db[-1] + (bar - len(db)) * bar_s, 3)


def phrase_name(name: str | None) -> str:
    """Rekordbox's own phrase labels, readable in a sentence: 'Chorus', 'Up phrase'."""
    if not name:
        return "phrase"
    return name if name in ("Chorus", "Intro", "Outro", "Bridge") or name.startswith("Verse") else f"{name} phrase"


def _phrases(v: dict) -> list[dict]:
    a = v.get("analysis")
    return (a and a.get("phrases") and a["phrases"]["list"]) or []


def _end_bar(v: dict) -> int | None:
    a = v.get("analysis")
    if not a:
        return None
    if a.get("phrases"):
        return a["phrases"]["end_bar"]
    return len(a["grid"]["downbeats_s"])


def _cue_marker(v: dict, lo: float, hi: float, prefer: str) -> dict | None:
    a = v.get("analysis")
    dur = v.get("duration_s")
    if not a or not dur:
        return None
    cs = [c for c in a.get("cues", []) if lo * dur <= c["time_s"] <= hi * dur]
    if not cs:
        return None
    c = cs[-1] if prefer == "last" else cs[0]
    name = f"hot cue {c['pad']}" if c["kind"] == "hot" and c["pad"] else "memory cue"
    return {"time_s": c["time_s"], "name": name}


def out_point(v: dict | None, bars: int, way: str, rules: dict = RULES) -> dict:
    """Where to leave the song playing. For a blend, the phrase where the next song comes in, with
    `bars` of runway before the song ends; for a cut, the 1 where its last chorus ends."""
    if v is None:
        return {"label": "?", "time_s": None, "bar": None, "phrase": None, "basis": "none", "runway_bars": None}
    a = v.get("analysis")
    if not a:
        dur, bpm = v.get("duration_s"), file_bpm(v)
        if dur and bpm:
            t = max(0.0, dur - (bars + 4) * 240.0 / bpm)
            return {"label": f"about {fmt_time(t)}", "time_s": round(t, 1), "bar": None, "phrase": None,
                    "basis": "length", "runway_bars": bars}
        return {"label": "its last phrase, by ear", "time_s": None, "bar": None, "phrase": None,
                "basis": "none", "runway_bars": None}

    end_bar = _end_bar(v)
    cue = _cue_marker(v, 0.6, 1.0, "last")
    if cue:
        bar = sum(1 for t in a["grid"]["downbeats_s"] if t <= cue["time_s"] + 0.05)
        return {"label": f"your {cue['name']}, {fmt_time(cue['time_s'])}", "time_s": cue["time_s"], "bar": bar,
                "phrase": None, "basis": "cue", "runway_bars": end_bar - bar if end_bar else None}

    ps = [p for p in _phrases(v) if p["bar"] >= 1]
    if ps:
        last = ps[-1]
        outro = last if last["name"] == "Outro" else None
        if way == "cut":
            # Cut where the last chorus ends: the start of the outro, else the last phrase with
            # 8 bars still to go.
            if outro and end_bar - outro["bar"] >= 1:
                pick = outro
            else:
                fits = [p for p in ps if end_bar - p["bar"] >= rules["short_bars"]]
                pick = fits[-1] if fits else ps[-1]
        else:
            # Blend over an outro of 8 bars or more; else from the last phrase that leaves about
            # the blend's length (three quarters of it will do) before the song ends.
            if outro and outro["beats"] // 4 >= rules["short_bars"]:
                pick = outro
            else:
                fits = [p for p in ps if end_bar - p["bar"] >= max(rules["min_bars"], (bars * 3) // 4)]
                pick = fits[-1] if fits else ps[0]
        idx = ps.index(pick)
        before = ps[idx - 1]["name"] if idx > 0 else None
        t = bar_time(v, pick["bar"])
        if way == "cut":
            label = f"end of the {phrase_name(before)}, {fmt_time(t)}"
        else:
            label = f"{pick['name']}, {fmt_time(t)}"
        return {"label": label, "time_s": t, "bar": pick["bar"], "phrase": pick["name"], "phrase_before": before,
                "basis": "phrases", "runway_bars": end_bar - pick["bar"]}

    # Grid only: phrases counted in 8 bars from bar 1, the usual length in reggaeton and house.
    need = rules["short_bars"] if way == "cut" else bars
    bar = max(1, 1 + 8 * ((end_bar - need - 1) // 8))
    t = bar_time(v, bar)
    return {"label": f"bar {bar}, {fmt_time(t)}", "time_s": t, "bar": bar, "phrase": None, "basis": "grid",
            "runway_bars": end_bar - bar}


def in_point(v: dict | None) -> dict:
    """Where to start the next song: its first downbeat, at the start of its intro when known."""
    if v is None:
        return {"label": "?", "time_s": None, "bar": None, "phrase": None, "basis": "none", "intro_bars": None}
    a = v.get("analysis")
    if not a or not a["grid"]["downbeats_s"]:
        return {"label": "its first beat, by ear", "time_s": None, "bar": 1, "phrase": None, "basis": "none",
                "intro_bars": None}
    cue = _cue_marker(v, 0.0, 0.25, "first")
    if cue:
        return {"label": f"your {cue['name']}, {fmt_time(cue['time_s'])}", "time_s": cue["time_s"], "bar": None,
                "phrase": None, "basis": "cue", "intro_bars": None}
    ps = _phrases(v)
    if ps:
        first = ps[0]
        bar = max(1, first["bar"] if first["on_downbeat"] else first["bar"] + 1)
        nxt = next((p for p in ps[1:] if p["bar"] > bar), None)
        intro = (nxt["bar"] - bar) if nxt else None
        t = bar_time(v, bar)
        name = first["name"]
        label = f"{name}, first beat, {fmt_time(t)}" if name == "Intro" else f"first beat, {fmt_time(t)} (no intro)"
        return {"label": label, "time_s": t, "bar": bar, "phrase": name, "basis": "phrases",
                "intro_bars": intro if name == "Intro" else 0, "next_phrase": nxt and nxt["name"],
                "next_phrase_s": nxt and bar_time(v, nxt["bar"])}
    t = bar_time(v, 1)
    return {"label": f"first beat, {fmt_time(t)}", "time_s": t, "bar": 1, "phrase": None, "basis": "grid",
            "intro_bars": None}


def blend_bars(out: dict, inn: dict, way: str, rules: dict = RULES) -> int:
    """How long both songs play together. Up to the full blend while the playing song is in its
    outro (drums under the next song's vocals are fine); otherwise no longer than the next song's
    intro, so two vocals do not overlap for long. Whole multiples of 4 bars."""
    want = rules["blend_bars"] if way in ("blend", "double_time") else rules["short_bars"]
    caps = [want]
    if out.get("runway_bars"):
        caps.append(out["runway_bars"])
    if inn.get("intro_bars") is not None and out.get("phrase") != "Outro":
        caps.append(max(inn["intro_bars"], rules["min_bars"]))
    n = min(caps)
    return max(rules["min_bars"], 4 * (n // 4))


# --- the draft -------------------------------------------------------------------------------

_BPM_RANGE = re.compile(r"(\d{2,3})\s*-\s*(\d{2,3})")


def bpm_range_in_name(name: str | None) -> tuple[int, int] | None:
    """'Me Rehúso x Yonaguni (Luigi Beltrán 105-98 Transition Mashup)' -> (105, 98)."""
    m = _BPM_RANGE.search(name or "")
    if not m:
        return None
    a, b = int(m.group(1)), int(m.group(2))
    return (a, b) if 60 <= a <= 200 and 60 <= b <= 200 else None


def _pick_file(inputs: dict, vids: list[int]) -> dict | None:
    vs = [inputs["versions"][str(i)] for i in vids if str(i) in inputs["versions"]]
    order = {"mashup": 0, "transition": 1, "intro": 2}
    vs.sort(key=lambda v: (not v.get("present", True), not v.get("analysis"), not v.get("in_rekordbox"),
                           order.get(v.get("kind"), 3), v["id"]))
    return vs[0] if vs else None


def _bridges(inputs: dict, bpm_a: float | None, bpm_b: float | None, skip: set[int], tol: float = 4.0) -> list[dict]:
    """Transition edits he owns that walk the tempo from about bpm_a to about bpm_b."""
    if not bpm_a or not bpm_b:
        return []
    out = []
    for v in inputs["versions"].values():
        r = bpm_range_in_name(v.get("name"))
        if v["id"] in skip or not r or "transition" not in ((v.get("kind") or "") + (v.get("name") or "")).lower():
            continue
        if abs(pct(bpm_a, r[0])) <= tol and abs(pct(bpm_b, r[1])) <= tol:
            out.append(v)
    out.sort(key=lambda v: (not v.get("in_rekordbox"), v["id"]))
    return out[:2]


_HOW = {"blend": "BEAT SYNC, blend", "short_blend": "BEAT SYNC, short blend", "double_time": "double time",
        "cut": "cut on the 1"}


def _file_steps(kind: str, f: dict, a: str, b: str, into: dict) -> list[str]:
    """Steps for a pair he owns as one file: mostly, play the file."""
    name = file_label(f)
    r = bpm_range_in_name(f.get("name"))
    fb = file_bpm(f, "in")
    what = {"transition": "the transition edit", "intro": "the intro edit"}.get(kind, "the mashup")
    steps = [f"Skip the blend: play {what}."]
    if not f.get("in_rekordbox"):
        top = (f.get("folder") or "").split("/")[0] or "your music folder"
        steps.append(f"Import it into Rekordbox first (in {top}).")
    steps.append(f"Load '{name}'. " + (f"It runs {r[0]} to {r[1]} BPM." if r else f"{fb:.0f} BPM." if fb else "")
                 .strip())
    how = _HOW.get(into.get("way")) if into.get("pct") is not None else None
    if into.get("from") is None and into.get("into") == "file":
        steps.append(f"{a} is only in this file: let it play into {b}.")
    elif kind == "intro":
        steps.append(f"Open with it, or mix in from {a}" + (f" ({how})" if how else "") + f". It carries {b}.")
    else:
        steps.append(f"Mix in from {a}" + (f" ({how})" if how else "") + f". It ends in {b}.")
    return [s.replace(" .", ".") for s in steps]


def _mix_steps(way: str, a: str, b: str, out: dict, va: dict | None, n: int, bpm_gap: dict) -> tuple[list[str], dict]:
    """3 to 5 steps in DDJ-FLX4 words. Times are on the playing song's deck."""
    t_out = fmt_time(out.get("time_s"))
    timed = out.get("time_s") is not None
    if way == "cut":
        bar_s = 240.0 / (bpm_gap.get("from") or 100.0)
        t_loop = round(out["time_s"] - bar_s, 3) if timed else None
        ends = f"the {phrase_name(out['phrase_before'])} ends" if out.get("phrase_before") else "a phrase ends"
        steps = [
            f"Cue {b} on its first beat: CUE. BEAT SYNC off.",
            f"On {a}, {ends} at {t_out}." if timed else f"On {a}, wait for its last chorus to end.",
            (f"At {fmt_time(t_loop)}, its last bar: 4 BEAT/EXIT on {a}." if timed
             else f"On its last bar: 4 BEAT/EXIT on {a}."),
            f"When the loop comes round to its 1: PLAY {b}, fader down on {a}.",
        ]
        return steps, {"loop_s": t_loop, "cut_s": out.get("time_s")}

    swap_bar = (out["bar"] + n // 2) if out.get("bar") else None
    end_bar = (out["bar"] + n) if out.get("bar") else None
    t_swap = bar_time(va, swap_bar) if (va and swap_bar) else None
    t_end = bar_time(va, end_bar) if (va and end_bar) else None
    if t_swap is None and timed and bpm_gap.get("from"):
        t_swap = out["time_s"] + (n // 2) * 240.0 / bpm_gap["from"]
        t_end = out["time_s"] + n * 240.0 / bpm_gap["from"]
    phrase = f" ({out['phrase']})" if out.get("phrase") else ""
    at = f"At {t_out} on {a}{phrase}" if timed else f"On {a}'s last phrase"
    if way == "double_time":
        steps = [
            f"Cue {b} on its first beat: CUE. Its LOW down.",
            "Try BEAT SYNC. If the tempo jumps, sync off; match with TEMPO.",
            f"{at}: PLAY {b}. Fader up over {max(1, n // 2)} bars.",
        ]
    else:
        steps = [
            f"Cue {b} on its first beat: CUE. BEAT SYNC on. Its LOW down.",
            f"{at}: PLAY {b}.",
            f"Fader up on {b} over {max(1, n // 2)} bars.",
        ]
    steps.append(f"At {fmt_time(t_swap)}: swap the bass. {a} LOW down, {b} LOW up." if t_swap is not None
                 else f"After {n // 2} bars: swap the bass. {a} LOW down, {b} LOW up.")
    steps.append(f"By {fmt_time(t_end)}: fader down on {a}." if t_end is not None
                 else f"After {n} bars: fader down on {a}.")
    when = {"start_s": out.get("time_s"), "swap_s": t_swap and round(t_swap, 3), "end_s": t_end and round(t_end, 3)}
    return steps, when


def _confidence(parts: list[tuple[float, str]]) -> dict:
    score = 0.5 + sum(w for w, _ in parts)
    score = round(min(0.95, max(0.05, score)), 2)
    level = "high" if score >= 0.7 else "medium" if score >= 0.45 else "low"
    reasons = [("+ " if w > 0 else "- " if w < 0 else "· ") + text for w, text in
               sorted(parts, key=lambda p: (-abs(p[0]), p[1]))]
    return {"level": level, "score": score, "reasons": reasons}


def deck_name(v: dict | None, title: str, song_id: str) -> str:
    """What the steps call a deck: the song's title, or the file's own name when the file holds
    other songs too, since that is what Rekordbox shows and what is playing at that moment."""
    if v is None or (v.get("song_ids") or []) == [song_id]:
        return title
    return short_title(file_label(v), 28)


def _marker(m: dict, cue: str | None) -> dict:
    """The fields the library server keeps on a recipe marker: {label, time_s, cue}."""
    d = {"label": m.get("label")}
    if m.get("time_s") is not None:
        d["time_s"] = m["time_s"]
    if cue:
        d["cue"] = cue
    return d


def build_draft(inputs: dict, a_id: str, b_id: str, sources: list[dict], rules: dict = RULES) -> dict:
    songs = inputs["songs"]
    sa, sb = songs.get(a_id, {}), songs.get(b_id, {})
    a, b = short_title(sa.get("title", a_id)), short_title(sb.get("title", b_id))
    file_src = next((s for s in sources if s["kind"] in FILE_KINDS), None)
    parts: list[tuple[float, str]] = []
    notes: list[str] = []

    va, vb = choose_files(inputs, a_id, b_id, rules)
    bpm_a = file_bpm(va, "out") if va else sa.get("bpm")
    (ka, ka_from), (kb, kb_from) = file_key(va, sa), file_key(vb, sb)
    kgap = key_gap(ka, kb)
    if "song" in (ka_from, kb_from) and kgap["relation"] != "unknown":
        kgap["advice"] += " (Key read from another file of the song.)"
    both = sorted({v["id"] for v in inputs["versions"].values()
                   if a_id in (v.get("song_ids") or []) and b_id in (v.get("song_ids") or [])})
    ph = [bool(v and v.get("analysis") and v["analysis"].get("phrases")) for v in (va, vb)]
    play, n, when = None, None, {}

    if file_src:
        # He owns a file with both songs: the recipe is to play it.
        way = file_src["kind"]
        play = _pick_file(inputs, file_src["version_ids"])
        if va is None or play is None or va["id"] == play["id"]:
            va = None  # no other file of the first song to mix from
            gap = {"from": None, "to": play and file_bpm(play, "in"), "pct": None, "relation": "unknown",
                   "way": None, "advice": f"No other file of {a}: open with this one."}
        else:
            gap = tempo_gap(bpm_a, file_bpm(play, "in"), rules)
        gap["into"] = "file"
        out = {"label": f"play the {way}: {file_label(play)}" if play else "?", "time_s": None, "bar": None,
               "phrase": None, "basis": "file", "runway_bars": None}
        inn = in_point(play)
        steps = _file_steps(way, play, deck_name(va, a, a_id), b, gap) if play else [
            "Skip the blend: play the file with both songs.", "Find it first: it is missing.", f"Then mix in from {a}."]
        by = play.get("made_by") if play else None
        if play and play.get("in_rekordbox"):
            parts.append((0.3, f"A DJ made this pair{' (' + by + ')' if by else ''}: the file is real."))
        elif play:
            parts.append((0.15, f"A DJ made this pair{' (' + by + ')' if by else ''}; it is not in Rekordbox yet."))
        parts.append((0.0, "How to mix into the file is generic; the pairing is the DJ's."))
        notes.append(f"You own a {way} of both songs, so the recipe is mostly: play that file.")
        if play and play.get("analysis") and inn.get("intro_bars"):
            notes.append(f"It opens with a {inn['intro_bars']}-bar intro.")
        if gap["pct"] is not None and va is not None:
            notes.append(f"Into it from {file_label(va)}: {gap['advice']}")
        phrase_used = "file" if (play and play.get("analysis") and play["analysis"].get("phrases")) else "none"
        out_file = in_file = play
    else:
        bpm_b = file_bpm(vb, "in") if vb else sb.get("bpm")
        gap = tempo_gap(bpm_a, bpm_b, rules)
        gap["into"] = "song"
        way = gap["way"]
        want = rules["blend_bars"] if way in ("blend", "double_time") else rules["short_bars"]
        out = out_point(va, want, way, rules)
        inn = in_point(vb)
        if way != "cut":
            n = blend_bars(out, inn, way, rules)
            if n < want:
                # A shorter blend can start later: take the out point again for that length.
                out = out_point(va, n, way, rules)
                n = blend_bars(out, inn, way, rules)
        steps, when = _mix_steps(way, deck_name(va, a, a_id), deck_name(vb, b, b_id), out, va, n or 0, gap)

        for v, who, sid in ((va, a, a_id), (vb, b, b_id)):
            if v is None:
                parts.append((-0.3, f"No file of {who} found."))
                continue
            if not v.get("analysis"):
                why = "not in Rekordbox" if not v.get("in_rekordbox") else "no analysis found"
                parts.append((-0.2, f"{who}: no beat grid ({why}), so times are guesses."))
            ids = v.get("song_ids") or []
            if ids != [sid]:
                side_ok = (ids[-1] == sid) if v is va else (ids[0] == sid)
                if side_ok:
                    parts.append((-0.1, f"{who} is only in a file with other songs: '{file_label(v)}'."))
                else:
                    parts.append((-0.2, f"{who} is only in '{file_label(v)}', which "
                                        f"{'ends in' if v is va else 'opens with'} another song: the steps follow the file."))
            if v.get("analysis") and v["analysis"]["grid"].get("variable"):
                parts.append((-0.1, f"{who}: its tempo drifts in Rekordbox's grid."))
        walk = tempo_walk_off_grid(va, "out")
        if walk:
            parts.append((-0.15, f"{a}: the file walks {walk[0]} to {walk[1]} BPM but Rekordbox's grid holds "
                                 f"{walk[2]:.0f}, so times near its end are off."))
        if all(ph):
            parts.append((0.1, "Timed from Rekordbox's phrases on both songs."))
        elif any(ph):
            parts.append((0.05, f"Phrases on {a if ph[0] else b} only; the other is counted from its beat grid."))
        elif va and vb and va.get("analysis") and vb.get("analysis"):
            parts.append((-0.05, "No phrase data: bars counted from the beat grid, check by ear."))
        if way == "blend":
            parts.append((0.1, gap["advice"]))
        elif way == "short_blend":
            parts.append((0.0, gap["advice"]))
        elif way == "double_time":
            parts.append((-0.1, "Double-time blend: sync at that ratio is not checked."))
        else:
            parts.append((-0.1, gap["advice"] + " A cut is a judgment call."))

        notes.append(gap["advice"])
        if n:
            if out.get("phrase") == "Outro":
                notes.append(f"Blend over the outro of {a}, {n} bars.")
            elif inn.get("intro_bars"):
                notes.append(f"Blend over the {inn['intro_bars']}-bar intro of {b}.")
            elif out.get("phrase"):
                notes.append(f"Blend for {n} bars from the {phrase_name(out['phrase'])} of {a}.")
            if inn.get("intro_bars") is not None and inn["intro_bars"] < rules["short_bars"]:
                notes.append(f"{b} has {'no' if not inn['intro_bars'] else 'only a ' + str(inn['intro_bars']) + '-bar'} "
                             "intro: its vocals come in fast.")
        if out.get("basis") == "grid":
            notes.append(f"No phrase data on {a}: the out point is counted from its beat grid, 8 bars at a time. "
                         "Listen for the phrase.")
        if gap["relation"] == "same" and gap["pct"] is not None and \
                rules["sync_pct"] < abs(gap["pct"]) <= rules["smart_fader_max_pct"]:
            notes.append("Or SMART FADER: it moves the tempo as you fade (manual p71-74).")
        if way == "cut":
            skip = {v["id"] for v in (va, vb) if v}
            for v in _bridges(inputs, bpm_a, bpm_b, skip):
                r = bpm_range_in_name(v["name"])
                notes.append(f"To walk the tempo instead: '{file_label(v)}' goes {r[0]} to {r[1]} BPM.")
        if both:
            notes.append(f"You also own a file with both: '{file_label(inputs['versions'][str(both[0])])}'.")
        phrase_used = "both" if all(ph) else "from" if ph[0] else "to" if ph[1] else "none"
        out_file, in_file = va, vb

    if kgap["compatible"] is True:
        parts.append((0.1, f"Keys {kgap['from']} and {kgap['to']}: {kgap['relation']}."))
    elif kgap["compatible"] is False:
        parts.append((-0.15, f"Keys {kgap['from']} and {kgap['to']} clash."))
    else:
        parts.append((0.0, kgap["advice"]))
    if kgap["relation"] != "unknown":
        notes.append(kgap["advice"])
    if any(s["kind"] == "link" for s in sources):
        parts.append((0.05, "You drew this line."))
    nb = next((s for s in sources if s["kind"] == "neighbour"), None)
    if nb and not file_src and not any(s["kind"] == "link" for s in sources):
        parts.append((-0.05 if nb["distance"] > 0.15 else 0.0,
                      f"Paired only because the map model puts them close (#{nb['rank']}, distance {nb['distance']:.2f})."))
    if sa.get("style") and sb.get("style") and sa["style"] != sb["style"]:
        parts.append((-0.05, f"Style changes: {sa['style']} to {sb['style']}."))

    return {
        "from_song_id": a_id,
        "to_song_id": b_id,
        "status": "draft",
        "way": way,
        "sources": sources,
        "files": {"out": file_summary(out_file, "out"), "in": file_summary(in_file, "in")},
        "out": out,
        "in": inn,
        "blend_bars": n,
        "times": when,
        "gaps": {"bpm": gap, "key": kgap},
        "data": {"phrases": phrase_used, "key": kgap["relation"] != "unknown",
                 "beat_grid": [bool(out_file and out_file.get("analysis")), bool(in_file and in_file.get("analysis"))]},
        "confidence": _confidence(parts),
        "recipe": {
            "out_marker": _marker(out, None),
            "in_marker": _marker(inn, None if file_src else "A") if in_file else None,
            "steps": steps,
            "note": " ".join(notes),
            "source_url": None,
            "status": "draft",
            "out_version_id": out_file["id"] if out_file else None,
            "in_version_id": in_file["id"] if in_file else None,
        },
    }


# --- every pair ------------------------------------------------------------------------------


def pairs(inputs: dict) -> dict[tuple[str, str], list[dict]]:
    """Every pair to draft, with where each came from: his lines, mashup files, nearest songs."""
    out: dict[tuple[str, str], list[dict]] = {}
    songs = inputs["songs"]

    def add(a, b, src):
        if a == b or a not in songs or b not in songs:
            return
        out.setdefault((a, b), []).append(src)

    for l in inputs.get("links", []):
        add(l["from_song_id"], l["to_song_id"], {"kind": "link", "link_id": l["id"]})
    for l in inputs.get("implied_links", []):
        add(l["from_song_id"], l["to_song_id"], {"kind": l["kind"], "version_ids": sorted(l["version_ids"])})
    for a in sorted(inputs.get("neighbours", {})):
        for i, nb in enumerate(inputs["neighbours"][a][:5], start=1):
            add(a, nb["id"], {"kind": "neighbour", "rank": i, "distance": nb["distance"]})
    order = {"link": 0, "mashup": 1, "transition": 1, "intro": 1, "neighbour": 2}
    return {k: sorted(v, key=lambda s: (order.get(s["kind"], 3), s.get("rank", 0), s["kind"]))
            for k, v in sorted(out.items())}


def build_all(inputs: dict, rules: dict = RULES) -> dict:
    drafts: dict[str, dict[str, dict]] = {}
    counts = {"drafts": 0, "by_way": {}, "by_confidence": {}, "phrases": {}, "with_key": 0,
              "from_links": 0, "from_files": 0, "from_neighbours": 0}
    for (a, b), srcs in pairs(inputs).items():
        d = build_draft(inputs, a, b, srcs, rules)
        drafts.setdefault(a, {})[b] = d
        counts["drafts"] += 1
        counts["by_way"][d["way"]] = counts["by_way"].get(d["way"], 0) + 1
        lv = d["confidence"]["level"]
        counts["by_confidence"][lv] = counts["by_confidence"].get(lv, 0) + 1
        counts["phrases"][d["data"]["phrases"]] = counts["phrases"].get(d["data"]["phrases"], 0) + 1
        counts["with_key"] += int(d["gaps"]["key"]["relation"] != "unknown")
        kinds = {s["kind"] for s in srcs}
        counts["from_links"] += int("link" in kinds)
        counts["from_files"] += int(bool(kinds & set(FILE_KINDS)))
        counts["from_neighbours"] += int("neighbour" in kinds)
    for k in ("by_way", "by_confidence", "phrases"):
        counts[k] = dict(sorted(counts[k].items()))
    return {
        "schema": ENGINE,
        "made_from": {k: inputs.get(k) for k in ("library_import", "rekordbox_copy", "anlz_copied")},
        "rules": rules,
        "manual": MANUAL,
        "phrase_doc": PHRASE_DOC,
        "counts": counts,
        "drafts": drafts,
    }
