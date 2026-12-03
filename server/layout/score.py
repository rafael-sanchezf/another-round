# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["anthropic>=0.80"]
# ///
"""Score songs for the map once, and cache the scores in data/layout/song-scores.json.

  uv run --script server/layout/score.py             score every song with no score, if a Claude API key is set
  uv run --script server/layout/score.py --dry-run   only list what would be scored
  uv run --script server/layout/score.py --import-table FILE --by "who"
                                                     load a hand-scored table (the first pass)
  Map v2 (its own genre list, songs and files): score_v2.py

A score is kept until PROMPT_VERSION changes: a song is never scored twice for the same prompt.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
VERSIONS = REPO / "data" / "names" / "versions.json"
SCORES = REPO / "data" / "layout" / "song-scores.json"

PROMPT_VERSION = "map-scores/1"
MODEL = "claude-opus-5-5"  # Rafa's call: "claude-haiku-5-5" is about 40 times cheaper per song

GENRES = {
    "open": "Open format: English pop, hip-hop, EDM, house, Spanish and Latin pop or rock, anything a DJ "
            "plays outside the Latin urban block",
    "trap": "Trap: Latin trap, about 2016 to 2021 (early Bad Bunny, Anuel AA, Ley Seca)",
    "new": "New school: Latin urban from about 2021 on (Feid, Quevedo, Un Verano Sin Ti, Mora)",
    "reggaeton": "Reggaeton: mainstream reggaeton, about 2014 to 2020 (J Balvin, Ozuna, Dákiti, Tusa)",
    "old": "Old school: reggaeton from about 2000 to 2013 (Gasolina, Rompe, Danza Kuduro)",
    "salsa": "Salsa",
    "merengue": "Merengue, including mambo and merengue de calle",
}
VERSIONS_OF_SCORES = {
    1: ("map-scores/1", REPO / "data" / "layout" / "song-scores.json", GENRES),
}  # map v2 scores songs and files with its own genre list: score_v2.py
SCENES = ["Puerto Rico", "Colombia", "Spain", "Argentina", "Dominican Republic", "Panama", "Venezuela",
          "Mexico", "Chile", "Brazil", "Caribbean", "US", "UK", "Europe"]

# The song's lasting representation: these AI axes, plus BPM (Rekordbox, via data/library.db) and
# artists (data/names/versions.json). Similarity is measured on all of them, never on the 2D map;
# later features (suggesting lines, ranking next songs) read the same axes.
def build(genres: dict) -> tuple[dict, str, dict]:
    axes = {
        "genre": f"share of each genre, {len(genres)} numbers summing to 1: " + ", ".join(genres),
        "year": "release year of the original song; null when unknown",
        "energy": "0 chill or ballad to 1 peak-time banger",
        "mood": "0 dark or sad to 1 bright or happy",
        "scene": "where the sound comes from, one of: " + ", ".join(SCENES) + "; null when unknown",
        "confidence": "high, medium or low: how well the scorer knows the song",
        "why": "a few words on anything surprising",
        "artists_guess": "artists named by the scorer, only for songs the file names give none",
    }
    system = f"""You score songs for a DJ's map of his own library. The map puts each genre in a bubble around a
color wheel and places songs near related songs. Score the composition (the original song), not a remix
or mashup of it, using what you know about it. Version file names are context only.

Axes:
- genre: share of each genre in the song, summing to 1. Give a second genre 0.35 or more only when the
  song truly sits between two genres. Genres: {json.dumps(genres, ensure_ascii=False)}
- year: release year of the original, or null if you do not know the song.
- energy: 0 (chill, ballad) to 1 (peak-time banger).
- mood: 0 (dark, sad) to 1 (bright, happy).
- scene: where its sound comes from, one of {SCENES}, or null.
- confidence: high if you know the song well, medium if partly, low if you are guessing from the title.
- why: at most 12 words on anything surprising, else empty.
- artists_guess: only if the song has no artists listed and you know who made it, else empty list.
Say "low" rather than invent: a wrong guess moves the song to the wrong part of the map."""
    schema = {
        "type": "object",
        "properties": {
            "genre": {"type": "object", "properties": {g: {"type": "number"} for g in genres},
                      "required": list(genres), "additionalProperties": False},
            "year": {"type": ["integer", "null"]},
            "energy": {"type": "number"},
            "mood": {"type": "number"},
            "scene": {"type": ["string", "null"]},
            "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
            "why": {"type": "string"},
            "artists_guess": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["genre", "year", "energy", "mood", "scene", "confidence", "why", "artists_guess"],
        "additionalProperties": False,
    }
    return axes, system, schema


AXES, SYSTEM, SCHEMA = build(GENRES)


def select(v: int) -> None:
    """Score for map v1 (7 genres) or v2 (5 genres): its own prompt version and score file."""
    global PROMPT_VERSION, SCORES, GENRES, AXES, SYSTEM, SCHEMA
    PROMPT_VERSION, SCORES, GENRES = VERSIONS_OF_SCORES[v]
    AXES, SYSTEM, SCHEMA = build(GENRES)


class NoApiKey(RuntimeError):
    pass


def has_credentials() -> bool:
    """A Claude API key in the environment, or a profile from `ant auth login`."""
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"):
        return True
    return (Path.home() / ".config" / "anthropic").is_dir()


def clean(raw: dict) -> dict:
    """Keep the shape the layout reads: genre shares that sum to 1, numbers in range."""
    genre = {g: max(0.0, float(w)) for g, w in (raw.get("genre") or {}).items() if g in GENRES}
    tot = sum(genre.values())
    genre = {g: round(w / tot, 3) for g, w in genre.items() if w / tot >= 0.05} if tot else {}
    tot = sum(genre.values())
    genre = {g: round(w / tot, 3) for g, w in genre.items()} if tot else {}
    out = {
        "genre": genre,
        "year": int(raw["year"]) if raw.get("year") else None,
        "energy": round(min(1.0, max(0.0, float(raw.get("energy", 0.5)))), 2),
        "mood": round(min(1.0, max(0.0, float(raw.get("mood", 0.5)))), 2),
        "scene": raw.get("scene") if raw.get("scene") in SCENES else None,
        "confidence": raw.get("confidence") if raw.get("confidence") in ("high", "medium", "low") else "low",
        "why": (raw.get("why") or "").strip(),
    }
    if raw.get("artists_guess"):
        out["artists_guess"] = list(raw["artists_guess"])
    return out


def score_song(song: dict, versions: list[str], client=None) -> dict:
    """One Claude API call for one song. Raises NoApiKey, plainly, when there is no key."""
    if client is None:
        if not has_credentials():
            raise NoApiKey("No Claude API key: set ANTHROPIC_API_KEY or run `ant auth login`.")
        import anthropic

        client = anthropic.Anthropic()
    import anthropic

    user = json.dumps({
        "title": song["title"],
        "artists": song.get("artists") or [],
        "other_spellings": song.get("aliases") or [],
        "file_names_guess": {"style": song.get("style_guess"), "year": song.get("year_guess")},
        "versions_he_owns": versions[:8],
    }, ensure_ascii=False)
    try:
        resp = client.beta.messages.create(
            model=MODEL,
            max_tokens=4000,
            system=SYSTEM,
            messages=[{"role": "user", "content": user}],
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except anthropic.AuthenticationError as e:
        raise NoApiKey(f"The Claude API key was refused: {e.message}") from e
    if resp.stop_reason == "refusal":
        raise RuntimeError(f"refused: {getattr(resp.stop_details, 'category', None)}")
    if resp.stop_reason == "max_tokens":
        raise RuntimeError("answer cut off at max_tokens")
    text = next(b.text for b in resp.content if b.type == "text")
    return clean(json.loads(text))


# ---------------------------------------------------------------- cache


def load_cache() -> dict:
    if SCORES.exists():
        return json.loads(SCORES.read_text(encoding="utf-8"))
    return {"prompt_version": PROMPT_VERSION, "songs": {}}


def save_cache(doc: dict) -> None:
    SCORES.parent.mkdir(parents=True, exist_ok=True)
    doc["axes"] = AXES
    doc["also_used"] = {"bpm": "from data/library.db (Rekordbox)", "artists": "from data/names/versions.json"}
    doc["songs"] = dict(sorted(doc["songs"].items()))
    SCORES.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")


def load_songs() -> tuple[list[dict], dict[str, list[str]]]:
    raw = json.loads(VERSIONS.read_text(encoding="utf-8"))
    names: dict[str, list[str]] = {}
    for v in raw.get("versions", []):
        for sid in v.get("song_ids") or []:
            names.setdefault(sid, []).append(v.get("name_fixed") or Path(v["path"]).stem)
    return raw["songs"], names


def needs_score(song: dict, cache: dict) -> bool:
    s = cache["songs"].get(song["id"])
    return not s or s.get("prompt_version") != PROMPT_VERSION


def score_missing(dry_run: bool = False) -> int:
    songs, names = load_songs()
    cache = load_cache()
    todo = [s for s in songs if needs_score(s, cache)]
    if not todo:
        print(f"All {len(songs)} songs are scored ({PROMPT_VERSION}).")
        return 0
    print(f"{len(todo)} of {len(songs)} songs need a score.")
    if dry_run:
        for s in todo:
            print(" ", s["id"])
        return 0
    if not has_credentials():
        print("No Claude API key found (ANTHROPIC_API_KEY is not set and there is no `ant auth login` "
              "profile), so nothing was scored. Until they are scored, these songs sit on the map by "
              "their file-name guess of style and year.")
        return 0
    done = 0
    for s in todo:
        try:
            sc = score_song(s, names.get(s["id"], []))
        except NoApiKey as e:
            print(e)
            break
        except Exception as e:  # one bad song does not stop the rest
            print(f"  {s['id']}: not scored ({e})")
            continue
        sc.update(title=s["title"], artists=s.get("artists") or [], prompt_version=PROMPT_VERSION,
                  scored_at=date.today().isoformat(), scored_by=MODEL)
        cache["songs"][s["id"]] = sc
        done += 1
        save_cache(cache)  # saved after every song: an interrupted run loses nothing
    print(f"Scored {done} songs with {MODEL}.")
    return done


# ---------------------------------------------------------------- the hand-scored first pass

CODES = {"o": "open", "t": "trap", "n": "new", "r": "reggaeton", "d": "old", "s": "salsa", "m": "merengue"}
SCENE_CODES = {"pr": "Puerto Rico", "co": "Colombia", "es": "Spain", "ar": "Argentina",
               "do": "Dominican Republic", "pa": "Panama", "ve": "Venezuela", "mx": "Mexico",
               "cl": "Chile", "br": "Brazil", "cb": "Caribbean", "us": "US", "uk": "UK", "eu": "Europe"}
CONF = {"h": "high", "m": "medium", "l": "low"}


def parse_mix(s: str) -> dict:
    """'r.6 n.4' -> {'reggaeton': 0.6, 'new': 0.4}; 'r' -> {'reggaeton': 1}."""
    out = {}
    for part in s.split():
        code, _, w = part.partition(".")
        out[CODES[code]] = float("0." + w) if w else 1.0
    return out


def import_table(path: Path, by: str) -> None:
    """Lines of: id|mix|year|energy|mood|scene|confidence|why|artists guess (comma separated)."""
    songs, _ = load_songs()
    known = {s["id"]: s for s in songs}
    cache = load_cache()
    n, unknown = 0, []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        f = (line.split("|") + [""] * 9)[:9]
        sid = f[0].strip()
        if sid not in known:
            unknown.append(sid)
            continue
        raw = {
            "genre": parse_mix(f[1]),
            "year": int(f[2]) if f[2].strip() else None,
            "energy": float(f[3]),
            "mood": float(f[4]),
            "scene": SCENE_CODES.get(f[5].strip()),
            "confidence": CONF.get(f[6].strip(), "low"),
            "why": f[7].strip(),
            "artists_guess": [a.strip() for a in f[8].split(",") if a.strip()],
        }
        sc = clean(raw)
        s = known[sid]
        sc.update(title=s["title"], artists=s.get("artists") or [], prompt_version=PROMPT_VERSION,
                  scored_at=date.today().isoformat(), scored_by=by)
        cache["songs"][sid] = sc
        n += 1
    cache.update(prompt_version=PROMPT_VERSION, scored_at=date.today().isoformat(), scored_by=by)
    save_cache(cache)
    missing = [s for s in known if s not in cache["songs"]]
    print(f"Imported {n} scores. {len(missing)} songs still unscored.")
    if unknown:
        print(f"{len(unknown)} ids in the table are not songs any more: {', '.join(unknown[:10])}")
    if missing:
        print("Unscored:", ", ".join(missing[:20]), "..." if len(missing) > 20 else "")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--import-table", type=Path)
    ap.add_argument("--by", default="hand")
    a = ap.parse_args()
    select(1)
    if a.import_table:
        import_table(a.import_table, a.by)
    else:
        score_missing(a.dry_run)


if __name__ == "__main__":
    sys.exit(main())
