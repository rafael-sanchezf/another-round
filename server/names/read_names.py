# /// script
# requires-python = ">=3.11"
# dependencies = ["mutagen>=1.47"]
# ///
"""Read every music file's name and tags into songs and versions.

Run:   uv run --script server/names/read_names.py          (writes data/names/)
Test:  uv run --script server/names/read_names.py --test   (accent repair only)
One:   uv run --script server/names/read_names.py --file PATH [--file PATH ...] [--root DIR]
       Reads only those files and writes nothing: one JSON line per file on stdout,
       {"version": {...}, "new_songs": [...]}, or {"path": ..., "error": ...} with exit status 1.
       The version is what the full run would write for that file; new_songs are the songs it
       points at that data/names/versions.json does not list yet. --root names the music folder
       for a file outside ~/Music/DJ and the Music app (default: the file's own folder).

Read only: music files are opened for their tags and never written, renamed or moved.

Two passes, as in ARCHITECTURE.md "File names to songs":
1. Rules: repair accents, find the kind, the maker, the BPM and the song titles in each name.
2. Model pass: the files beside this script, written by Claude after reading every name.
   songs.txt      every song: title, artists, style and year guesses, other spellings
   makers.txt     one spelling for each remixer or mashup maker
   overrides.txt  per file corrections where the rules read a name wrong
The script joins both, so a re-run reproduces data/names/versions.json exactly.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT_DIR = REPO / "data" / "names"
HOME = Path.home()
ROOTS = [HOME / "Music" / "DJ", HOME / "Music" / "Music" / "Media.localized" / "Music"]
TOP_FOLDERS = {"Rekordbox library", "New, not in Rekordbox"}
AUDIO = {".mp3", ".wav", ".m4a", ".aif", ".aiff", ".flac"}

STYLES = {
    "open": "open format", "trap": "trap", "new": "new school", "reggaeton": "reggaeton",
    "old": "old school", "salsa": "salsa", "merengue": "merengue",
}
CONF = {"h": "high", "m": "medium", "l": "low"}
KINDS = ["original", "remix", "edit", "extended", "mashup", "transition", "intro", "mix", "other"]

# ---------------------------------------------------------------- accents

# Pack names came out of zip files whose names were written in DOS code page 850 and read back
# as Mac Roman, so "Rehúso" became "Reh£so" and "Beltrán" became "Beltr†n". Map every Mac Roman
# character back to the CP850 letter it stood for, but only the letters Spanish uses.
def _build_dos_map() -> dict[str, str]:
    m = {}
    for b in range(0x80, 0x100):
        mac, dos = bytes([b]).decode("mac_roman"), bytes([b]).decode("cp850")
        if dos in "áéíóúüñÁÉÍÓÚÜÑ´":
            m[mac] = dos
    return m


DOS_MAP = _build_dos_map()
# Characters that only appear in his names through that mixup. One of them must be present
# before the map is applied, so a name already in good shape is never touched.
DOS_MARKERS = set("†£¢°§µ‡Ô")
# A few names were saved as UTF-8 and read back as Latin-1: "DÃ¡kiti", "TransiciÃ³n", "DiÌa".
_UTF8_AS_LATIN1 = re.compile(r"[Â-ô][\u0080-¿]+")


def fix_accents(s: str) -> str:
    s = unicodedata.normalize("NFC", s)

    def _utf8(m: re.Match) -> str:
        try:
            return m.group(0).encode("latin-1").decode("utf-8")
        except UnicodeError:
            return m.group(0)

    s = _UTF8_AS_LATIN1.sub(_utf8, s)
    # Ç (é) and È (Ú) right after a letter count too: "QuÇdate", "GATÈBELA".
    if any(c in DOS_MARKERS for c in s) or re.search(r"[A-Za-z][ÇÈ]", s):
        s = "".join(DOS_MAP.get(c, c) for c in s)
    s = unicodedata.normalize("NFC", s)
    # Makers who quote with an acute accent and a backtick: ´Pues Bomba` -> 'Pues Bomba'
    return s.replace("´", "'").replace("`", "'")


def accents_broken(s: str) -> bool:
    return fix_accents(s) != unicodedata.normalize("NFC", s).replace("`", "'")


ACCENT_CASES = {
    "Me Reh£so x Yonaguni (Luigi Beltr†n 105-98 Transition Mashup)":
        "Me Rehúso x Yonaguni (Luigi Beltrán 105-98 Transition Mashup)",
    "Feliz Cumplea§os Ferxxo x Yo Voy": "Feliz Cumpleaños Ferxxo x Yo Voy",
    "If I Lose Myself x QuÇdate en Silencio": "If I Lose Myself x Quédate en Silencio",
    "No Me Conoce x Volv° (Luigi Beltr†n Mashup)": "No Me Conoce x Volví (Luigi Beltrán Mashup)",
    "El Apag¢n": "El Apagón",
    "AUTOMµTICO x PROBLEMA": "AUTOMÁTICO x PROBLEMA",
    "RUMBAT‡N x Lo Que Pas¢ Pas¢": "RUMBATÓN x Lo Que Pasó Pasó",
    "GATÈBELA x LOKERA (Luigi Beltr†n Mashup)": "GATÚBELA x LOKERA (Luigi Beltrán Mashup)",
    "Aprovecha (William Garezz `Sabado RebeldeÔ Intro)": "Aprovecha (William Garezz 'Sabado Rebelde' Intro)",
    "Fumeteo Remix (TRY IT  ÔPues Bomba` Intro Edit)": "Fumeteo Remix (TRY IT  'Pues Bomba' Intro Edit)",
    "DÃ¡kiti x Feel So Close (Oswa CalderÃ³n Mashup)": "Dákiti x Feel So Close (Oswa Calderón Mashup)",
    "Otra Vez x Neverita (Luigi BeltrÃ¡n 98-122 Transition Mashup)":
        "Otra Vez x Neverita (Luigi Beltrán 98-122 Transition Mashup)",
    "Soli" + "aÌ\u0081" + " City": "Soliá City",
    "Un Di" + "Ì\u0081" + "a (One Day)": "Un Día (One Day)",  # i + combining acute, as UTF-8 read as Latin-1
    # Names already in good shape stay exactly as they are.
    "Mil Tequilas x Me Rehúso": "Mil Tequilas x Me Rehúso",
    "Después de la Playa x Club Can't Handle Me": "Después de la Playa x Club Can't Handle Me",
    "Extrañandoteq (Sigo) Remix": "Extrañandoteq (Sigo) Remix",
    "Iñigo Quintero - Si No Estas": "Iñigo Quintero - Si No Estas",
    "Danny Ocean Vs M83 - Me Rehuso (C-Mireles Midnight Edit)¡FREE DOWNLOAD!":
        "Danny Ocean Vs M83 - Me Rehuso (C-Mireles Midnight Edit)¡FREE DOWNLOAD!",
}


def self_test(quiet: bool = False) -> None:
    out = sys.stderr if quiet else sys.stdout
    bad = 0
    for raw, want in ACCENT_CASES.items():
        got = fix_accents(raw)
        if got != unicodedata.normalize("NFC", want):
            bad += 1
            print(f"FAIL {raw!r}\n  got  {got!r}\n  want {want!r}", file=out)
    if bad or not quiet:
        print(f"accent cases: {len(ACCENT_CASES) - bad} of {len(ACCENT_CASES)} pass", file=out)
    if bad:
        sys.exit(1)


# ---------------------------------------------------------------- text helpers

def norm(s: str) -> str:
    """Lookup key: no accents, no case, no punctuation."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace("&", " and ").replace("'", "").replace("’", "")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def slug(s: str) -> str:
    return norm(s).replace(" and ", " ").replace(" ", "-")


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def name_fixed(stem: str) -> str:
    """The display name: the file name without extension, accents repaired, spaces collapsed."""
    return re.sub(r"\s+", " ", fix_accents(nfc(stem))).strip()


def pack_of(path: Path, root: Path) -> str | None:
    """The folder under 'Rekordbox library' or 'New, not in Rekordbox' a file sits in, if any."""
    parts = [fix_accents(p) for p in path.relative_to(root).parts[:-1]]
    return parts[1] if root == ROOTS[0] and len(parts) > 1 else None


# ---------------------------------------------------------------- model pass files

def _fields(line: str) -> list[str]:
    return [f.strip() for f in line.split("|")]


def load_songs() -> tuple[dict, dict]:
    """songs.txt: title | artists | style conf | year conf | other spellings ; separated."""
    songs, keys = {}, {}
    for n, line in enumerate((HERE / "songs.txt").read_text().splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        f = _fields(line) + [""] * 5
        title, artists = f[0], [a.strip() for a in f[1].split(",") if a.strip()]
        style, sconf = (f[2].split() + ["", ""])[:2]
        year, yconf = (f[3].split() + ["", ""])[:2]
        aliases = [a.strip() for a in f[4].split(";") if a.strip()]
        sid = slug(title) + ("--" + slug(artists[0]) if artists else "")
        if sid in songs:
            raise SystemExit(f"songs.txt line {n}: duplicate id {sid}")
        if style not in STYLES or sconf not in CONF or yconf not in CONF:
            raise SystemExit(f"songs.txt line {n}: bad style or confidence: {line}")
        songs[sid] = {
            "id": sid, "title": title, "artists": artists, "aliases": aliases,
            "style_guess": STYLES[style], "style_confidence": CONF[sconf],
            "year_guess": int(year) if year.isdigit() else None, "year_confidence": CONF[yconf],
        }
        for k in {norm(title), *(norm(a) for a in aliases)}:
            keys.setdefault(k, []).append(sid)
    return songs, keys


def load_makers() -> dict[str, str]:
    """makers.txt: canonical name | other spellings ; separated."""
    m = {}
    for line in (HERE / "makers.txt").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        f = _fields(line) + [""]
        for k in [f[0], *[a for a in f[1].split(";") if a.strip()]]:
            m[norm(k)] = f[0]
    return m


def okey(stem: str) -> str:
    return " ".join(unicodedata.normalize("NFC", stem).split())


def load_overrides() -> dict[str, dict]:
    """overrides.txt: file name without extension :: kind | made_by | songs ;; separated | confidence | review
    A field left as - keeps what the rules found. made_by "none" clears it."""
    o = {}
    for n, line in enumerate((HERE / "overrides.txt").read_text().splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        if "::" not in line:
            raise SystemExit(f"overrides.txt line {n}: no '::'")
        stem, rest = line.split("::", 1)
        f = _fields(rest) + ["-"] * 6
        entry = {}
        if f[0] != "-":
            if f[0] not in KINDS:
                raise SystemExit(f"overrides.txt line {n}: bad kind {f[0]}")
            entry["kind"] = f[0]
        if f[1] != "-":
            entry["made_by"] = None if f[1] == "none" else f[1]
        if f[2] == "none":
            entry["songs"] = []
        elif f[2] != "-":
            entry["songs"] = [s.strip() for s in f[2].split(";;") if s.strip()]
        if f[3] != "-":
            entry["confidence"] = CONF.get(f[3], f[3])
        if f[4] != "-":
            entry["review"] = f[4]
        if f[5] != "-":
            entry["bpm_in_name"] = int(f[5])
        o[okey(stem)] = entry
    return o


# ---------------------------------------------------------------- rules pass

JUNK = [
    r"^Y2Mate\.is\s*-\s*", r"-psr03_\w+-160k-\d+$", r"-\[AudioTrimmer\.com\]", r"¡FREE DOWNLOAD!",
    r"[\[(]FREE DOWNLOAD[\])]", r"\(\s*128kbps\s*\)", r"\.mp3$", r"🔥", r"\(Audio official\)",
    r"\blisto$", r"\(completa\)", r"\(adelántenla 5 segs\)", r"\[(?:TIKTOK MASHUP)\]",
    r"\((?:FREE)\)", r"\[MASTER\]",
]
VERSION_TAG = re.compile(r"^(?:v\d+|versi[oó]n \d+|\d+ versiones|\d+|premium)$", re.I)
BPM_PATTERNS = [
    re.compile(r"[\[(]\s*(\d{2,3})\s*-\s*(\d{2,3})\s*BPM\s*[\])]", re.I),
    re.compile(r"[\[(]\s*(\d{2,3})\s*-\s*(\d{2,3})\s*[\])]"),
    re.compile(r"[\[(]\s*(\d{2,3})\s*BPM\s*[\])]", re.I),
    re.compile(r"[\[(]\s*(\d{2,3})\s*[\])]"),
    re.compile(r"\b(\d{2,3})\s*-\s*(\d{2,3})\s*BPM\b", re.I),
    re.compile(r"\b(\d{2,3})\s*BPM\b", re.I),
    re.compile(r"\b(\d{2,3})\s*-\s*(\d{2,3})(?=\s+(?:[\w-]+\s+)?(?:Transition|Mashup|Perreo|Tech))", re.I),
    re.compile(r"\s(\d{2,3})-(\d{2,3})$"),
]
KIND_RE = re.compile(
    r"\b(mash\s?-?up|transition|transici[oó]n|segway|crossover|crosover|intro|open show|"
    r"party starter|quick hit|hype|extended|re-edit|edit|remix|rmx|rework|flip|acapella break|"
    r"bootleg|dj set)\b", re.I)
FILLER = re.compile(
    r"\b(premium|exclusivo|v\d|tiktok|tech house-reggaeton|perreo-tech house|festival|midnight|"
    r"latin house|house|uk garage|housepop|fest|by|break|acapella|intro|hype|the|dj set|(?:19|20)\d\d)\b", re.I)
SPLIT_SONGS = re.compile(r"\s+(?:x|vs\.?)\s+", re.I)
FEAT = re.compile(r"\s+(?:ft\.?|feat\.?)\s+.*$", re.I)


def kind_of(words: list[str], n_songs: int) -> str | None:
    w = " ".join(words).lower()
    if re.search(r"transition|transici|segway", w):
        return "transition"
    if re.search(r"intro|open show|party starter|quick hit|hype", w):
        return "intro"
    if re.search(r"mash|crossover|crosover", w) or (n_songs >= 2 and w):
        return "mashup"
    if "extended" in w:
        return "extended"
    if re.search(r"remix|rmx|rework|flip|bootleg", w):
        return "remix"
    if re.search(r"edit|acapella", w):
        return "edit"
    if re.search(r"dj set", w):
        return "mix"
    return None


class Reader:
    def __init__(self):
        self.songs, self.keys = load_songs()
        self.makers = load_makers()
        self.overrides = load_overrides()
        self.artist_keys = {norm(a) for s in self.songs.values() for a in s["artists"]}
        self.provisional: dict[str, dict] = {}
        self.used_overrides: set[str] = set()
        self.remix_merged: set[str] = set()

    # -- lookups
    def maker(self, text: str) -> str | None:
        t = norm(text)
        if not t:
            return None
        if t in self.makers:
            return self.makers[t]
        return text.strip(" -_.,")

    def is_artists(self, text: str) -> bool:
        parts = [norm(p) for p in re.split(r"\s*(?:,|&|\bx\b|\bvs\.?|\bft\.?|\bfeat\.?|\by\b)\s*", text, flags=re.I)]
        parts = [p for p in parts if p]
        if not parts:
            return False
        known = sum(1 for p in parts if p in self.artist_keys or p in self.makers)
        return known / len(parts) >= 0.5

    def find_song(self, title: str, artist_hint: str = "") -> tuple[str, str | None]:
        """Return (song id, review reason or None)."""
        raw = title.strip(" -_.,'\"")
        if raw.startswith("id:"):
            return raw[3:].strip(), None
        hint = ""
        if " @ " in raw:
            raw, hint = [p.strip() for p in raw.split(" @ ", 1)]
        tries = [raw, re.sub(r"\s*[\[(]?\b(remix|rmx)\b[\])]?\s*$", "", raw, flags=re.I)]
        for n, t in enumerate(tries):
            ids = self.keys.get(norm(t), [])
            if len(ids) == 1:
                if n == 1 and norm(raw) != norm(t):
                    self.remix_merged.add(self.songs[ids[0]]["title"])
                return ids[0], None
            if len(ids) > 1:
                h = norm(hint or artist_hint)
                pick = [i for i in ids if any(norm(a) in h for a in self.songs[i]["artists"])] if h else []
                if len(pick) == 1:
                    return pick[0], None
                names = " / ".join(", ".join(self.songs[i]["artists"]) for i in ids)
                return ids[0], f"'{self.songs[ids[0]]['title']}' is more than one song ({names}), check which"
        # Not in songs.txt: a provisional song, so nothing is dropped. The script lists these.
        sid = slug(raw) or "unknown"
        self.provisional.setdefault(sid, {
            "id": sid, "title": raw, "artists": [], "aliases": [],
            "style_guess": None, "style_confidence": "low", "year_guess": None, "year_confidence": "low",
        })
        return sid, "song not identified"

    # -- one file
    def read(self, path: Path, root: Path, tags: dict) -> dict:
        rel = path.relative_to(root)
        stem = nfc(path.stem)
        fixed = fix_accents(stem)
        pack = pack_of(path, root)
        artist_hint = " ".join(tags.get(k, "") for k in ("artist", "albumartist"))

        kind_words, maker_names, quoted = [], [], []
        s = fixed
        if " " not in s and s.count("-") >= 2:  # "Sueltaq-Conrado-_-Lucas-Cash-_Remix_"
            s = re.sub(r"[-_]+", " ", s)
        for j in JUNK:
            s = re.sub(j, " ", s, flags=re.I)
        producer_file = any(x in str(rel) for x in ("Lucas Cash", "compressed", "Singles")) or root == ROOTS[1]
        if producer_file:
            # Lucas Cash's exports: "Dicenq Master", "Mi Errorv", "Eres Para Miq MIXFINALdrop_mastered"
            s = re.sub(r"_?mastered|\b(master(final)?|final|mix ?final\w*|mix\d?|def|mstr|lc|opcion \d|wav)\b",
                       " ", s, flags=re.I)
            s = re.sub(r"(?<=[a-záéíóúñ0-9])(?:q|vv|v)\b|(?<=[A-HJ-Z])V\b", "", s)  # not the V of "IV"
            if re.search(r"\bremix\b", s, re.I):
                kind_words.append("remix")
            s = re.sub(r"\b(?:latin house |uk garage |housepop |house )?remix(?: house)?\b", " ", s, flags=re.I)
            s = re.sub(r"\s-\d\b|-\d$|\(\d\)", " ", s)
        bpm = None
        for p in BPM_PATTERNS:
            m = p.search(s)
            if m:
                v = int(m.group(1))
                if 60 <= v <= 200:
                    bpm = bpm or v
                    s = s[:m.start()] + " " + s[m.end():]
        extended_prefix = bool(re.match(r"\s*\[EXTENDED\]", s, re.I))
        s = re.sub(r"^\s*\[EXTENDED\]\s*", "", s, flags=re.I)

        if extended_prefix:
            kind_words.append("extended")

        # Bracketed groups: a maker group, a version tag, an artist list, or part of a title.
        def group(m: re.Match) -> str:
            inner = m.group(1).strip()
            if VERSION_TAG.match(inner) or not inner:
                return " "
            if re.fullmatch(r"remix|rmx", inner, re.I):
                return " Remix "
            if KIND_RE.search(inner):
                q = re.findall(r"'([^']+)'?", inner)
                quoted.extend(q)
                rest = re.sub(r"'[^']*'?", " ", inner)
                kind_words.extend(k.lower() for k in KIND_RE.findall(rest))
                who = FILLER.sub(" ", KIND_RE.sub(" ", rest))
                who = re.sub(r"\s+", " ", who).strip(" -_&,")
                if who:
                    maker_names.append(who)
                return " "
            if norm(inner) in self.makers:
                maker_names.append(inner)
                return " "
            if self.is_artists(inner):
                return " "
            return m.group(0)

        for _ in range(2):
            s = re.sub(r"[(\[]([^()\[\]]*)[)\]]?", group, s)
        s = s.replace("(", " ").replace(")", " ").replace("[", " ").replace("]", " ")

        segs = [x.strip() for x in re.split(r"\s+-\s+|\s*\|\s*|-\s+(?=[A-Z])", s) if x.strip(" -")]

        def as_titles(seg: str) -> float:
            parts = [FEAT.sub("", p) for p in SPLIT_SONGS.split(seg) if p.strip()]
            t = sum(1 for p in parts if norm(p) in self.keys or norm(re.sub(r"\bremix\b", "", p, flags=re.I)) in self.keys)
            return t / max(len(parts), 1) - (0.6 if self.is_artists(seg) else 0)

        plain = [x for x in segs if not KIND_RE.search(x) and norm(x) not in self.makers]
        titles_seg = max(plain, key=as_titles) if len(plain) > 1 else None
        for seg in segs:
            if seg is titles_seg:
                continue
            if KIND_RE.search(seg):
                kind_words.extend(k.lower() for k in KIND_RE.findall(seg))
                who = FILLER.sub(" ", KIND_RE.sub(" ", seg)).strip(" -_&,")
                rest_titles = None
                if titles_seg is None and SPLIT_SONGS.search(who) and not self.is_artists(who):
                    rest_titles = who
                if rest_titles:
                    titles_seg = rest_titles
                elif who:
                    maker_names.append(who)
            elif norm(seg) in self.makers:
                maker_names.append(seg)
            elif self.is_artists(seg) and len(segs) > 1:
                artist_hint += " " + seg
            elif titles_seg is None:
                titles_seg = seg
            else:
                artist_hint += " " + seg
        titles_seg = titles_seg or (segs[0] if segs else fixed)
        # A maker's name left at the end with no brackets: "Antidepresivos (UK Garage Remix)  Lucas Cash"
        words = titles_seg.split()
        for n in range(min(5, len(words) - 1), 0, -1):
            tail = norm(" ".join(words[-n:]))
            if tail in self.makers and len(tail) >= 5:
                maker_names.append(self.makers[tail])
                titles_seg = " ".join(words[:-n])
                break

        titles = [FEAT.sub("", t).strip() for t in SPLIT_SONGS.split(titles_seg) if t.strip()]
        titles += [t.strip() for q in quoted for t in SPLIT_SONGS.split(q) if t.strip()]

        song_ids, reviews = [], []
        for t in titles:
            sid, why = self.find_song(t, artist_hint)
            if sid not in song_ids:
                song_ids.append(sid)
            if why:
                reviews.append(why)

        kind = kind_of(kind_words, len(song_ids))
        if pack in ("Lucas Cash Remixes", "compressed"):
            kind = kind if kind not in (None, "original") else "remix"
            maker_names.append("Lucas Cash")
        made_by = self.maker(maker_names[0]) if maker_names else None
        if kind is None:
            kind = "mashup" if len(song_ids) >= 2 else "original"
        if made_by is None and kind != "original" and pack:
            made_by = self.makers.get(norm(re.sub(r"\(|\)|pack.*|remixes.*|rmxs.*|album.*", " ", pack, flags=re.I)))

        confidence = "high"
        if any(r == "song not identified" for r in reviews) or any(
                not self.songs.get(i, {}).get("artists") for i in song_ids):
            confidence = "low"
        elif reviews or (kind != "original" and not made_by):
            confidence = "medium"

        if not reviews and any(not self.songs.get(i, {}).get("artists") for i in song_ids):
            reviews.append("title only: which song this is, is unknown" if len(song_ids) == 1
                           else "a song in it has no known artist")
        v = {
            "path": str(path), "name_fixed": name_fixed(path.stem), "kind": kind,
            "made_by": made_by, "song_ids": song_ids, "bpm_in_name": bpm, "pack": pack,
            "confidence": confidence, "review": ". ".join(dict.fromkeys(reviews)) or None,
        }
        v["_keys"] = (okey(stem), okey(fixed))
        v["_artists"] = artist_hint
        return v

    def apply_override(self, v: dict) -> dict:
        keys, artist_hint = v.pop("_keys"), v.pop("_artists")
        key = next((k for k in keys if k in self.overrides), None)
        if key is not None:
            o = self.overrides[key]
            self.used_overrides.add(key)
            if "songs" in o:
                ids, why = [], []
                for t in o["songs"]:
                    sid, w = self.find_song(t, artist_hint)
                    ids.append(sid)
                    if w:
                        why.append(w)
                v["song_ids"] = list(dict.fromkeys(ids))
                v["review"] = ". ".join(dict.fromkeys(why)) or None
                v["confidence"] = "low" if "song not identified" in why else ("medium" if why else "high")
            for k in ("kind", "made_by", "confidence", "bpm_in_name"):
                if k in o:
                    v[k] = o[k]
            if "review" in o:
                v["review"] = o["review"] if o["review"] != "none" else None
        if v["kind"] == "mix" and not v["song_ids"]:
            v["review"] = v["review"] or "no tracklist"
        return v


# ---------------------------------------------------------------- tags and files

def read_tags(path: Path) -> dict:
    import mutagen
    out = {}
    try:
        f = mutagen.File(path, easy=True)
    except Exception:
        return out
    if f is None or f.tags is None:
        return out
    for k in ("title", "artist", "albumartist", "album"):
        v = f.tags.get(k)
        if v:
            out[k] = fix_accents(v[0] if isinstance(v, list) else str(v))
    return out


def audio_files() -> list[tuple[Path, Path]]:
    files = []
    for root in ROOTS:
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if p.is_file() and p.suffix.lower() in AUDIO and not p.name.startswith("._"):
                files.append((p, root))
    return sorted(files, key=lambda x: str(x[0]))


def write_if_changed(path: Path, text: str) -> bool:
    if path.exists() and path.read_text() == text:
        return False
    path.write_text(text)
    return True


# ---------------------------------------------------------------- twins

TWIN_PACKS = ("Lucas Cash Remixes", "compressed")
TWIN_FIELDS = ("kind", "made_by", "song_ids", "confidence", "review")


def twin_key(name: str) -> str:
    return norm(name).replace(" and ", " ")


def take_twins(versions: list[dict], sources: list[dict]) -> None:
    """A file named like one of Lucas Cash's exports takes that export's reading.

    sources are rules-pass readings in path order; the first one in a twin pack wins. Runs before
    the overrides, so each file still gets its own override afterwards.
    """
    best: dict[str, dict] = {}
    for v in sources:
        if v["pack"] in TWIN_PACKS:
            best.setdefault(twin_key(v["name_fixed"]), v)
    for v in versions:
        src = best.get(twin_key(v["name_fixed"]))
        if src is not None and src is not v:
            for k in TWIN_FIELDS:
                v[k] = src[k]


# ---------------------------------------------------------------- one file

def root_of(path: Path, given: Path | None = None) -> Path:
    for root in ROOTS:
        if path.is_relative_to(root):
            return root
    return given if given is not None and path.is_relative_to(given) else path.parent


def read_file(r: Reader, path: Path, root: Path | None = None,
              files: list[tuple[Path, Path]] | None = None) -> dict:
    """One file, read exactly as the full run reads it: rules, twin rule, then its override.

    files is the library listing (audio_files()); pass it when reading many files in a row.
    """
    path = Path(os.path.abspath(os.path.expanduser(path)))
    files = audio_files() if files is None else files
    v = r.read(path, root_of(path, root), read_tags(path))
    key, me = twin_key(v["name_fixed"]), nfc(str(path))
    sources = [v if nfc(str(p)) == me else r.read(p, rt, read_tags(p))
               for p, rt in files if twin_key(name_fixed(p.stem)) == key]
    take_twins([v], sources)
    v = r.apply_override(v)
    # The path as the full run writes it: spelled as on disk (some names there are decomposed, NFD).
    v["path"] = next((str(p) for p, _ in files if nfc(str(p)) == me), str(path))
    return v


def known_song_ids() -> set[str]:
    out = OUT_DIR / "versions.json"
    if not out.exists():
        return set()
    try:
        return {s["id"] for s in json.loads(out.read_text()).get("songs", [])}
    except (json.JSONDecodeError, KeyError, TypeError):
        return set()


def read_files_cli(paths: list[str], root: str | None) -> int:
    """--file: one JSON line per file on stdout, nothing written anywhere."""
    self_test(quiet=True)
    r = Reader()
    known = known_song_ids()
    files = audio_files()
    base = Path(os.path.abspath(os.path.expanduser(root))) if root else None
    status = 0
    for arg in paths:
        p = Path(os.path.abspath(os.path.expanduser(arg)))
        try:
            if not p.is_file():
                raise FileNotFoundError("no such file")
            if p.suffix.lower() not in AUDIO:
                raise ValueError(f"not a music file ({p.suffix or 'no extension'})")
            v = read_file(r, p, base, files)
            new = [r.songs.get(i) or r.provisional[i] for i in v["song_ids"] if i not in known]
            line = {"version": v, "new_songs": new}
        except Exception as e:  # one bad file does not stop the rest
            line, status = {"path": nfc(str(p)), "error": f"{type(e).__name__}: {e}"}, 1
        print(json.dumps(line, ensure_ascii=False), flush=True)
    return status


def main() -> None:
    ap = argparse.ArgumentParser(description="Read music file names into songs and versions.")
    ap.add_argument("--test", action="store_true", help="accent repair cases only")
    ap.add_argument("--file", action="append", metavar="PATH", help="read only this file, write nothing")
    ap.add_argument("--root", metavar="DIR", help="with --file: music folder of a file outside the library")
    a = ap.parse_args()
    if a.test:
        self_test()
        return
    if a.file:
        sys.exit(read_files_cli(a.file, a.root))
    self_test()
    r = Reader()
    versions = [r.read(p, root, read_tags(p)) for p, root in audio_files()]
    take_twins(versions, versions)
    versions = [r.apply_override(v) for v in versions]

    used = {i for v in versions for i in v["song_ids"]}
    songs = [r.songs[i] for i in sorted(used) if i in r.songs]
    songs += [r.provisional[i] for i in sorted(used) if i not in r.songs]

    # generated_at changes only when the content does, so a re-run leaves the file byte-identical.
    body = {"versions": versions, "songs": songs}
    out = OUT_DIR / "versions.json"
    stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    if out.exists():
        try:
            old = json.loads(out.read_text())
            if {"versions": old.get("versions"), "songs": old.get("songs")} == body:
                stamp = old.get("generated_at", stamp)
        except json.JSONDecodeError:
            pass
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    text = json.dumps({"generated_at": stamp, **body}, ensure_ascii=False, indent=2) + "\n"
    changed = write_if_changed(out, text)

    from review import write_review  # beside this script
    # Official remixes named inside mashups ("Sola Remix") are filed under the original song.
    remix_merged = sorted({
        r.songs[i]["title"] for v in versions if len(v["song_ids"]) >= 2 for i in v["song_ids"]
        if i in r.songs and re.search(rf"\b{re.escape(norm(r.songs[i]['title']))} (remix|rmx)\b", norm(v["name_fixed"]))})
    write_review(versions, {s["id"]: s for s in songs}, OUT_DIR / "review.md", stamp, remix_merged)

    # Report
    from collections import Counter
    print(f"{len(versions)} versions, {len(songs)} songs, versions.json {'written' if changed else 'unchanged'}")
    print("kinds:", dict(Counter(v["kind"] for v in versions).most_common()))
    print("styles:", dict(Counter(s["style_guess"] for s in songs).most_common()))
    print("broken accents repaired:", sum(1 for p, _ in audio_files() if accents_broken(p.stem)))
    prov = {i: s for i, s in r.provisional.items() if i in used and i not in r.songs}
    if prov:
        print(f"\n{len(prov)} titles not in songs.txt:")
        for sid, s in sorted(prov.items()):
            who = [v["name_fixed"] for v in versions if sid in v["song_ids"]][:1]
            print(f"  {s['title']!r:40}  <- {who[0] if who else ''}")
    unused = set(r.overrides) - r.used_overrides
    if unused:
        print(f"\n{len(unused)} overrides matched no file:", *sorted(unused), sep="\n  ")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    main()
