"""Fetch album covers and artist photos for the sketch's songs into data/art/.

Source: Deezer's public search API, which needs no account or key and serves the same official
album artwork as Spotify. Only a song title and artist name are sent per song. Images are saved on
this Mac (data/ is never committed) and served to the iPad by serve.py under /art/.

    python3 apps/web/fetch_art.py            # the real library, from the server on port 8421
    python3 apps/web/fetch_art.py --sample   # the sketch's sample songs in data.js
    python3 apps/web/fetch_art.py --force    # fetch everything again

Covers are keyed by song id: the library's ids (e.g. "me-rehuso--danny-ocean") and the sample's
("merehuso") never collide, so both live in one index. Standard library only.
"""

import json
import pathlib
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA_JS = ROOT / "apps" / "web" / "sketch" / "data.js"
OUT = ROOT / "data" / "art"
UA = {"User-Agent": "dj-map-sketch/0.1"}


def fold(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def slug(s):
    return fold(s).replace(" ", "-") or "x"


LIBRARY = "http://localhost:8421/api/library"


def library_songs():
    """id, title, artists from the library server."""
    with urllib.request.urlopen(urllib.request.Request(LIBRARY, headers=UA), timeout=15) as r:
        for s in json.load(r)["songs"]:
            yield s["id"], s["title"], ", ".join(s.get("artists") or [])


def songs():
    """id, title, artist from the ROWS table in data.js."""
    row = re.compile(r"\[\s*'([^']+)',\s*'((?:[^'\\]|\\.)*)',\s*'((?:[^'\\]|\\.)*)',")
    for m in row.finditer(DATA_JS.read_text(encoding="utf-8")):
        yield m.group(1), m.group(2).replace("\\'", "'"), m.group(3).replace("\\'", "'")


def get_json(url, params):
    q = urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(f"{url}?{q}", headers=UA), timeout=15) as r:
        return json.load(r)


def download(url, path):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        path.write_bytes(r.read())


ALIASES = {"jhay cortez": "jhayco"}  # artists who changed name on the stores


def best_match(title, artists, results):
    """First result whose title starts like ours and whose artist is one of ours. With no artist
    known, only an exact title match counts."""
    t = fold(title)
    names = [fold(a) for a in artists if a] + [ALIASES[fold(a)] for a in artists if fold(a) in ALIASES]
    for r in results:
        rt, ra = fold(r["title"]), fold(r["artist"]["name"])
        if not names:
            if rt == t:
                return r
        elif (rt.startswith(t) or t.startswith(rt)) and any(a in ra or ra in a for a in names):
            return r
    return None


def find(title, artist):
    artists = [a.strip() for a in artist.split(",")]
    first = artists[0]
    plain = re.sub(r"\s*\bremix\b", "", title, flags=re.I).strip()
    bare = re.sub(r"^(la|el|los|las)\s+", "", plain, flags=re.I)  # "La Neverita" is listed as "NEVERITA"
    queries = [f'artist:"{first}" track:"{title}"', f'artist:"{first}" track:"{plain}"', f"{plain} {first}", f"{bare} {first}"]
    for q in queries:
        res = get_json("https://api.deezer.com/search", {"q": q, "limit": 10}).get("data", [])
        time.sleep(0.15)  # well under Deezer's public rate limit
        hit = best_match(title, artists, res) or best_match(plain, artists, res) or best_match(bare, artists, res)
        if hit:
            return hit
    return None


def main(force=False, sample=False):
    OUT.mkdir(parents=True, exist_ok=True)
    index_path = OUT / "index.json"
    index = json.loads(index_path.read_text()) if index_path.exists() and not force else {"songs": {}}
    found = missing = 0
    for sid, title, artist in (songs() if sample else library_songs()):
        if sid in index["songs"] and not force:
            found += 1
            continue
        try:
            hit = find(title, artist)
        except OSError as e:
            print(f"  network error on {title}: {e}")
            continue
        if not hit:
            print(f"  no match: {title} ({artist})")
            missing += 1
            continue
        entry = {
            "title": hit["title"], "artist": hit["artist"]["name"], "album": hit["album"]["title"],
            "seconds": hit.get("duration"), "deezer": hit["id"],
        }
        cover = OUT / f"cover-{sid}.jpg"
        if hit["album"].get("cover_big"):
            download(hit["album"]["cover_big"], cover)
            entry["cover"] = cover.name
        pic = hit["artist"].get("picture_big") or ""
        if pic and "/artist//" not in pic:  # Deezer's grey placeholder has an empty hash
            ap = OUT / f"artist-{slug(hit['artist']['name'])}.jpg"
            if not ap.exists() or force:
                download(pic, ap)
            entry["artistPic"] = ap.name
        index["songs"][sid] = entry
        found += 1
        if found % 25 == 0:
            index_path.write_text(json.dumps(index, indent=1, ensure_ascii=False))
        print(f"  {title}: {entry['album']}")
    index.update(source="Deezer public API", fetched=time.strftime("%Y-%m-%d"))
    index_path.write_text(json.dumps(index, indent=1, ensure_ascii=False))
    print(f"{found} with art, {missing} without. Saved in {OUT}")


if __name__ == "__main__":
    main(force="--force" in sys.argv, sample="--sample" in sys.argv)
