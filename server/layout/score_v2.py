# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["anthropic>=0.80"]
# ///
"""Score songs and files (versions) for map v2, whose genre list lives in config-v2.toml. Cached in
data/layout/song-scores-v2.json: songs keyed by song id, files keyed by their path under ~/Music/DJ.

  uv run --script server/layout/score_v2.py             score what is new, and re-score the genre axis
                                                        wherever the genre list changed (needs a Claude
                                                        API key; says so plainly without one)
  uv run --script server/layout/score_v2.py --dry-run   only list what would be scored
  uv run --script server/layout/score_v2.py --import-tables SONGS FILES --by "who"
                                                        load the hand-scored first pass

Only the genre axis (and a file's energy, a song's English share) is scored here. Year, energy,
mood and scene come from the v1 scores and are never re-scored when genres change.
"""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
import unicodedata
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score as v1  # noqa: E402  (shared: credentials check, model, scenes)

REPO = HERE.parents[1]
CONFIG = HERE / "config-v2.toml"
VERSIONS = REPO / "data" / "names" / "versions.json"
V1_SCORES = REPO / "data" / "layout" / "song-scores.json"
INDEX = REPO / "data" / "layout" / "version-index-2026-12-02.json"
MUSIC = str(Path.home() / "Music" / "DJ") + "/"
PROMPT_VERSION = "map-scores/2"

# Letters used in the hand-scored tables.
CODES = {"r": "reggaeton", "t": "trap", "x": "merengueton", "m": "merengue", "b": "bachata", "s": "salsa",
         "e": "edm", "g": "gringada", "p": "pop"}

# Rafa's examples of Spanish pop with some reggaeton (2026-12-02). Scored to check the scale; never drawn.
CALIBRATION = {
    "superestrella--aitana": {"title": "Superestrella", "artists": ["Aitana"], "year": 2022, "energy": 0.75,
                              "mood": 0.8, "scene": "Spain", "confidence": "high"},
    "gran-via--quevedo": {"title": "Gran Vía", "artists": ["Quevedo", "Aitana"], "year": 2023, "energy": 0.6,
                          "mood": 0.55, "scene": "Spain", "confidence": "high"},
}


def load_config() -> dict:
    with open(CONFIG, "rb") as f:
        return tomllib.load(f)


def genre_set(cfg: dict) -> str:
    """The genre list a mix was scored against; when it changes, the genre axis is re-scored."""
    return ",".join(sorted(g["id"] for g in cfg["genres"]))


def rel(path: str) -> str:
    return unicodedata.normalize("NFC", path).replace(MUSIC, "")


def norm(mix: dict[str, float]) -> dict[str, float]:
    mix = {g: w for g, w in mix.items() if w > 0}
    tot = sum(mix.values())
    mix = {g: w / tot for g, w in mix.items() if w / tot >= 0.04} if tot else {}
    tot = sum(mix.values())
    return {g: round(w / tot, 3) for g, w in sorted(mix.items(), key=lambda kv: -kv[1])} if tot else {}


def parse_mix(spec: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for part in spec.split():
        code, _, w = part.partition(".")
        out[CODES[code]] = float("0." + w) if w else 1.0
    return out


def blend(mixes: list[dict]) -> dict[str, float]:
    out: dict[str, float] = {}
    for m in mixes:
        for g, w in m.items():
            out[g] = out.get(g, 0.0) + w / len(mixes)
    return out


# ---------------------------------------------------------------- the first pass, from tables


def import_tables(song_table: Path, file_table: Path, by: str) -> dict:
    cfg = load_config()
    gs = genre_set(cfg)
    today = date.today().isoformat()
    names = json.loads(VERSIONS.read_text(encoding="utf-8"))
    v1s = json.loads(V1_SCORES.read_text(encoding="utf-8"))["songs"]
    doc = {"prompt_version": PROMPT_VERSION, "genre_set": gs, "scored_at": today, "scored_by": by,
           "songs": {}, "versions": {}, "calibration": {}}

    for line in song_table.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        mix, english, ids = line.split("|")
        for sid in ids.split():
            entry = {"genre": norm(parse_mix(mix)), "english": float(english or 0), "genre_set": gs,
                     "prompt_version": PROMPT_VERSION, "scored_at": today, "scored_by": by}
            if sid.startswith("@"):
                doc["calibration"][sid[1:]] = {**CALIBRATION[sid[1:]], **entry}
                continue
            old = v1s.get(sid, {})
            keep = {k: old[k] for k in ("year", "energy", "mood", "scene", "confidence", "why", "artists_guess",
                                        "title", "artists") if k in old}
            doc["songs"][sid] = {**keep, **entry}
    missing = [s["id"] for s in names["songs"] if s["id"] not in doc["songs"]]

    index = json.loads(INDEX.read_text(encoding="utf-8"))
    by_rel = {rel(v["path"]): v for v in names["versions"]}
    rules, default = {}, None
    for line in file_table.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        mix, energy, english, keys = line.split("|")
        for k in keys.split():
            if k == "*":
                default = (mix, energy, english)
            else:
                rules[k] = (mix, energy, english)
    for key, path in index.items():
        v = by_rel.get(path)
        if v is None:
            continue
        mix, energy, english = rules.get(key, default)
        sids = [s for s in v.get("song_ids") or [] if s in doc["songs"]]
        songs = [doc["songs"][s] for s in sids]
        base = blend([s["genre"] for s in songs]) if songs else {}
        if mix == "=":
            genre = base
        elif mix.startswith("=+"):
            extra = parse_mix(mix[2:])
            share = sum(extra.values())
            genre = {g: w * (1 - share) for g, w in base.items()}
            for g, w in extra.items():
                genre[g] = genre.get(g, 0.0) + w
        else:
            genre = parse_mix(mix)
        e_songs = sum(s.get("energy", 0.6) for s in songs) / len(songs) if songs else 0.7
        if energy == "=":
            e = e_songs
        elif energy.startswith("+"):
            e = e_songs + float(energy[1:])
        else:
            e = float(energy)
        en = float(english) if english else (sum(s["english"] for s in songs) / len(songs) if songs else 0.5)
        doc["versions"][path] = {
            "genre": norm(genre), "energy": round(min(1.0, max(0.0, e)), 3), "english": round(en, 3),
            "kind": v.get("kind"), "made_by": v.get("made_by"), "name": v.get("name_fixed"),
            "song_ids": sids, "how": f"{mix}|{energy}|{english}", "genre_set": gs,
            "prompt_version": PROMPT_VERSION, "scored_at": today, "scored_by": by,
        }
    save(doc)
    print(f"Imported {len(doc['songs'])} songs, {len(doc['versions'])} files and "
          f"{len(doc['calibration'])} calibration songs into {scores_path().relative_to(REPO)}.")
    if missing:
        print(f"{len(missing)} songs have no v2 score: {', '.join(missing[:10])}")
    return doc


# ---------------------------------------------------------------- later songs and files, by the API


def system_prompt(cfg: dict) -> str:
    genres = {g["id"]: g["about"] for g in cfg["genres"]}
    return f"""You score songs and DJ files for a Latin DJ's map of his own library. Give the share of each genre
the song or file adheres to, summing to 1: a song can be stretched between several. Genres:
{json.dumps(genres, ensure_ascii=False)}
Spanish-language pop is "pop"; English-language pop is "gringada"; EDM and house count as "edm" in any language.
For a song, also give english: 0 for Spanish (or other Latin) lyrics, 1 for English lyrics or an
international instrumental. For a file (a remix, mashup, intro, extended mix), score the file itself:
a house remix of a reggaeton song is part reggaeton, part edm; a mashup blends its songs. Also give the
file's energy, 0 (chill) to 1 (peak time). Say what you know; do not invent."""


def schema(cfg: dict, file: bool) -> dict:
    props = {"genre": {"type": "object", "properties": {g["id"]: {"type": "number"} for g in cfg["genres"]},
                       "required": [g["id"] for g in cfg["genres"]], "additionalProperties": False}}
    props["energy" if file else "english"] = {"type": "number"}
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def score_item(cfg: dict, item: dict, file: bool, client=None) -> dict:
    """One Claude API call: the genre axis (plus a file's energy or a song's English share)."""
    if not v1.has_credentials():
        raise v1.NoApiKey("No Claude API key: set ANTHROPIC_API_KEY or run `ant auth login`.")
    import anthropic

    client = client or anthropic.Anthropic()
    try:
        resp = client.beta.messages.create(
            model=v1.MODEL, max_tokens=4000, system=system_prompt(cfg),
            messages=[{"role": "user", "content": json.dumps(item, ensure_ascii=False)}],
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": schema(cfg, file)}},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        )
    except anthropic.AuthenticationError as e:
        raise v1.NoApiKey(f"The Claude API key was refused: {e.message}") from e
    if resp.stop_reason in ("refusal", "max_tokens"):
        raise RuntimeError(f"not scored ({resp.stop_reason})")
    out = json.loads(next(b.text for b in resp.content if b.type == "text"))
    out["genre"] = norm(out["genre"])
    return out


def score_missing(dry_run: bool = False) -> int:
    cfg = load_config()
    gs = genre_set(cfg)
    doc = load()
    names = json.loads(VERSIONS.read_text(encoding="utf-8"))
    v1s = json.loads(V1_SCORES.read_text(encoding="utf-8"))["songs"] if V1_SCORES.exists() else {}
    songs = [s for s in names["songs"] if doc["songs"].get(s["id"], {}).get("genre_set") != gs]
    files = [v for v in names["versions"] if doc["versions"].get(rel(v["path"]), {}).get("genre_set") != gs]
    if not songs and not files:
        print(f"All songs and files are scored for the current genre list ({len(cfg['genres'])} genres).")
        return 0
    print(f"{len(songs)} songs and {len(files)} files need their genre axis scored for: {gs}.")
    if dry_run:
        return 0
    if not v1.has_credentials():
        print("No Claude API key found (ANTHROPIC_API_KEY is not set and there is no `ant auth login` profile), "
              "so nothing was scored. Until they are, these songs and files sit on the map by their old scores "
              "or their file-name guess.")
        return 0
    today, done = date.today().isoformat(), 0
    for s in songs:
        try:
            out = score_item(cfg, {"title": s["title"], "artists": s.get("artists") or []}, file=False)
        except v1.NoApiKey as e:
            print(e)
            return done
        except Exception as e:  # one bad song does not stop the rest
            print(f"  {s['id']}: {e}")
            continue
        old = doc["songs"].get(s["id"]) or {k: v1s.get(s["id"], {}).get(k) for k in ("year", "energy", "mood", "scene")}
        doc["songs"][s["id"]] = {**old, "genre": out["genre"], "english": out["english"], "genre_set": gs,
                                 "prompt_version": PROMPT_VERSION, "scored_at": today, "scored_by": v1.MODEL}
        done += 1
        save(doc)
    for v in files:
        sids = v.get("song_ids") or []
        ctx = {"file": v.get("name_fixed"), "kind": v.get("kind"), "made_by": v.get("made_by"),
               "songs": [{"title": doc["songs"].get(s, {}).get("title", s), "genre": doc["songs"].get(s, {}).get("genre")}
                         for s in sids]}
        try:
            out = score_item(cfg, ctx, file=True)
        except v1.NoApiKey as e:
            print(e)
            return done
        except Exception as e:
            print(f"  {v.get('name_fixed')}: {e}")
            continue
        en = [doc["songs"].get(s, {}).get("english", 0.5) for s in sids]
        doc["versions"][rel(v["path"])] = {
            "genre": out["genre"], "energy": round(out["energy"], 3), "english": round(sum(en) / len(en), 3) if en else 0.5,
            "kind": v.get("kind"), "made_by": v.get("made_by"), "name": v.get("name_fixed"), "song_ids": sids,
            "genre_set": gs, "prompt_version": PROMPT_VERSION, "scored_at": today, "scored_by": v1.MODEL}
        done += 1
        save(doc)
    print(f"Scored {done} songs and files with {v1.MODEL}.")
    return done


# ---------------------------------------------------------------- cache


def scores_path() -> Path:
    return REPO / load_config()["files"]["scores"]


def load() -> dict:
    p = scores_path()
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"prompt_version": PROMPT_VERSION, "songs": {}, "versions": {}, "calibration": {}}


def save(doc: dict) -> None:
    cfg = load_config()
    doc["axes"] = {
        "genre": "share of each genre in config-v2.toml, summing to 1: " + ", ".join(g["id"] for g in cfg["genres"]),
        "english": "0 Spanish (or other Latin) lyrics to 1 English lyrics or an international instrumental",
        "energy": "0 chill to 1 peak time (a file's own; a song's from the v1 scores)",
        "year, mood, scene": "a song's, from the v1 scores (data/layout/song-scores.json)",
        "genre_set": "the genre list a mix was scored against; a different list means re-score the genre axis",
    }
    doc["songs"] = dict(sorted(doc["songs"].items()))
    doc["versions"] = dict(sorted(doc["versions"].items()))
    p = scores_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--import-tables", nargs=2, type=Path, metavar=("SONGS", "FILES"))
    ap.add_argument("--by", default="hand")
    a = ap.parse_args()
    if a.import_tables:
        import_tables(*a.import_tables, a.by)
    else:
        score_missing(a.dry_run)


if __name__ == "__main__":
    main()
