# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["anthropic>=0.80"]
# ///
"""A new music file puts itself on the map: read, scored, placed and imported, with no step from Rafa.

  uv run --script server/inbox/inbox.py watch    leave this running: looks for new files every 30 s
  uv run --script server/inbox/inbox.py scan     list new files and change nothing (a dry run)
  uv run --script server/inbox/inbox.py once     process what scan finds, then stop
  uv run --script server/inbox/inbox.py status   songs the inbox holds that the names and layout files do not yet

Options: --map v1|v2 (default: MAP below), --root DIR (repeatable; default ~/Music/DJ), --data DIR
(default data/inbox), --db FILE (default data/library.db), --model sonnet|haiku|opus (the scorer),
--every SECONDS, --claude PATH.

Music files are only read: never moved, renamed, retagged or copied. The other steps run through
their own commands (read_names.py --file, place.py --only, djmap import --inbox); their files are
read, never written. README.md beside this file says how.
"""

from __future__ import annotations

import argparse
import copy
import fcntl
import importlib.util
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
import tomllib
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from claude_cli import CLAUDE, ClaudeCLI, NotLoggedIn  # noqa: E402

# The one setting: which map new songs go on, "v1" (seven genre bubbles) or "v2" (open genre list,
# reggaeton as a river). --map overrides it for one run. The importer must load the same map.
MAP = "v2"

REPO = HERE.parents[1]
SERVER = REPO / "server"
READ_NAMES = SERVER / "names" / "read_names.py"
LAYOUT_DIR = SERVER / "layout"
PLACE = LAYOUT_DIR / "place.py"
DATA = REPO / "data"
NAMES_FILE = DATA / "names" / "versions.json"
LIBRARY_DB = DATA / "library.db"
INBOX_DATA = DATA / "inbox"
MUSIC = Path.home() / "Music" / "DJ"
MUSIC_APP = Path.home() / "Music" / "Music" / "Media.localized" / "Music"
IMPORT_ROOTS = [MUSIC, MUSIC_APP]  # what `djmap import` scans when given no --root
AUDIO = {".mp3", ".wav", ".m4a", ".aif", ".aiff", ".flac", ".ogg", ".alac", ".mp4"}
SETTLE_S = 5  # a file written to in the last 5 s is still being copied
SCORE_RETRY_S = 300  # after a failed scorer call, wait this long before calling again
WORKERS = 4  # scorer calls at once when a whole pack arrives

MAPS = {"v1": ("config.toml", []), "v2": ("config-v2.toml", ["--v2"])}
V1_FILES = {"scores": "data/layout/song-scores.json", "positions": "data/layout/positions.json",
            "neighbours": "data/layout/neighbours.json"}


def map_files(version: str) -> dict[str, Path]:
    """The layout's own files for a map version: config [files], else v1's (as place.py reads them)."""
    with open(LAYOUT_DIR / MAPS[version][0], "rb") as f:
        files = {**V1_FILES, **(tomllib.load(f).get("files") or {})}
    return {k: REPO / v for k, v in files.items()}


def now() -> str:
    return datetime.now().astimezone().replace(microsecond=0).isoformat()


def nfc(p) -> str:
    return unicodedata.normalize("NFC", os.fspath(p))


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return copy.deepcopy(default)


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)  # readers (a plain `djmap import`) never see half a file


def run(cmd: list, cwd: Path = REPO, timeout: float = 600) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}  # each script has its own
    return subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)


def scorer_modules(version: str):
    """The layout's scorers, for their prompts and schemas: score.py (v1 axes), score_v2.py (v2 genres)."""
    if str(LAYOUT_DIR) not in sys.path:
        sys.path.insert(0, str(LAYOUT_DIR))

    def load(name: str, path: Path):  # anew each cycle, so a revision made while watch runs is used
        sys.modules.pop(name, None)
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod

    S = load("score", LAYOUT_DIR / "score.py")
    return S, (load("score_v2", LAYOUT_DIR / "score_v2.py") if version == "v2" else None)


class MovedSong(RuntimeError):
    pass


class StepFailed(RuntimeError):
    pass


@dataclass
class Plan:
    """What the inbox adds to the names, scores and positions files, worked out from all of them."""
    overlay_versions: list[dict]  # inbox files the names file does not list yet
    songs: dict[str, dict]  # every song, names file plus inbox
    candidates: list[str]  # inbox songs with no spot in the layout's own positions file
    alias: dict[str, str]  # names file's newer id -> the inbox's older id for the same file
    base: dict | None  # the layout's positions file
    versions_by_song: dict[str, list[str]]


@dataclass
class Inbox:
    data: Path = INBOX_DATA
    roots: list[Path] = field(default_factory=lambda: [MUSIC])
    db: Path = LIBRARY_DB
    names_file: Path = NAMES_FILE
    map: str = MAP
    model: str = "sonnet"
    claude: str = CLAUDE
    settle_s: float = SETTLE_S
    say: Callable[[str], None] = print

    def __post_init__(self):
        d = self.data
        self.staged_file = d / "versions.json"  # the names step's reading of each new file
        self.scores_file = d / "scores.json"  # v1 axes from claude -p (v2 also needs them)
        self.scores_v2_file = d / "scores-v2.json"  # v2 genre axis of songs and files
        self.placed_record = d / f"placed-{self.map}.json"  # every spot the inbox gave, on this map
        self.placed_file = d / "placed.json"  # the current map's spots, which `djmap import` folds in
        self.log_file = d / "log.jsonl"  # one line per file added, for a "new" badge
        self.state_file = d / "state.json"  # unreadable files, scorer pause
        self.stage = d / "stage"  # merged files handed to place.py; neighbours.json is read by the API
        self.files = map_files(self.map)

    # -- finding new files

    def audio_files(self) -> list[tuple[Path, Path]]:
        out = []
        for root in self.roots:
            if root.exists():
                out += [(p, root) for p in root.rglob("*")
                        if p.suffix.lower() in AUDIO and not p.name.startswith(".") and p.is_file()]
        return sorted(out, key=lambda x: nfc(x[0]))

    def query(self, sql: str, args: tuple | list = ()) -> list | None:
        """Rows from the library database, opened read only; None when it cannot be read just now
        (no database yet, or caught between an import's writes)."""
        if not self.db.exists():
            return None
        for _ in range(3):
            try:
                con = sqlite3.connect(f"file:{self.db}?mode=ro", uri=True)
                try:
                    return con.execute(sql, list(args)).fetchall()
                finally:
                    con.close()
            except sqlite3.Error:
                time.sleep(0.3)
        return None

    def db_linked_paths(self) -> set[str] | None:
        """Files the library database has attached to a song (a plain file row is not enough:
        any `djmap import` adds a row for every file on disk, named or not)."""
        rows = self.query("SELECT DISTINCT v.path FROM version v JOIN version_song vs ON vs.version_id = v.id")
        return None if rows is None else {nfc(r[0]) for r in rows}

    def known(self) -> set[str]:
        k = {nfc(v["path"]) for v in read_json(self.names_file, {}).get("versions", [])}
        k |= {nfc(v["path"]) for v in read_json(self.staged_file, {}).get("versions", [])}
        return k | (self.db_linked_paths() or set())

    def find_new(self) -> tuple[list[tuple[Path, Path]], list[Path]]:
        """(ready, still being written). A file that failed to read is skipped until it changes."""
        known = self.known()
        failed = read_json(self.state_file, {}).get("failed", {})
        ready, settling, t = [], [], time.time()
        for p, root in self.audio_files():
            key = nfc(p)
            if key in known:
                continue
            st = p.stat()
            f = failed.get(key)
            if f and f["size"] == st.st_size and f["mtime"] == st.st_mtime:
                continue
            (settling if t - max(st.st_mtime, st.st_ctime) < self.settle_s else ready).append((p, root))
        return ready, [p for p, _ in settling]

    # -- 1. names: read_names.py --file

    def read_names(self, files: list[tuple[Path, Path]]) -> tuple[list[dict], list[dict], dict[str, str]]:
        groups: dict[Path | None, list[Path]] = {}
        for p, root in files:
            inside = p.is_relative_to(MUSIC) or p.is_relative_to(MUSIC_APP)
            groups.setdefault(None if inside else root, []).append(p)
        versions, songs, errors = [], {}, {}
        for root, paths in groups.items():
            cmd = ["uv", "run", "--quiet", "--script", READ_NAMES]
            for p in paths:
                cmd += ["--file", p]
            if root is not None:
                cmd += ["--root", root]
            r = run(cmd)
            lines = [json.loads(x) for x in r.stdout.splitlines() if x.startswith("{")]
            if not lines:
                raise StepFailed(f"read_names.py --file: {(r.stderr or r.stdout)[-300:].strip()}")
            for d in lines:
                if "error" in d:
                    errors[nfc(d["path"])] = d["error"]
                    continue
                v = d["version"]
                v["path"] = nfc(v["path"])
                versions.append(v)
                songs.update({s["id"]: s for s in d.get("new_songs") or []})
        return versions, list(songs.values()), errors

    def stage_names(self, versions: list[dict], songs: list[dict]) -> None:
        doc = read_json(self.staged_file, {"versions": [], "songs": []})
        doc["about"] = ("Files the inbox read with server/names/read_names.py --file and the songs they brought "
                        "in, until data/names/versions.json lists them. `djmap import` folds this in.")
        by_path = {nfc(v["path"]): v for v in doc["versions"]}
        by_path.update({v["path"]: v for v in versions})
        by_id = {s["id"]: s for s in doc["songs"]}
        by_id.update({s["id"]: s for s in songs})
        doc["versions"] = sorted(by_path.values(), key=lambda v: v["path"])
        doc["songs"] = sorted(by_id.values(), key=lambda s: s["id"])
        write_json(self.staged_file, doc)

    # -- the merged picture

    def plan(self) -> Plan:
        """The same rules `djmap import` folds the inbox in with (server/djmap/staging.py): once the
        names file lists a file its reading wins; once the layout places a song its spot wins."""
        theirs = read_json(self.names_file, {"versions": [], "songs": []})
        staged = read_json(self.staged_file, {"versions": [], "songs": []})
        their_v = {nfc(v["path"]): v for v in theirs["versions"]}
        songs = {s["id"]: s for s in theirs["songs"]}
        staged_songs = {s["id"]: s for s in staged["songs"]}
        overlay, inbox_ids, alias = [], [], {}
        for v in staged["versions"]:
            p = nfc(v["path"])
            if p in their_v:
                ids = their_v[p]["song_ids"]
                if len(ids) == len(v["song_ids"]):
                    alias.update({new: old for new, old in zip(ids, v["song_ids"]) if new != old})
            elif Path(p).exists():
                overlay.append(v)
                ids = v["song_ids"]
                for sid in ids:
                    if sid not in songs and sid in staged_songs:
                        songs[sid] = staged_songs[sid]
            else:
                continue  # the file is gone
            inbox_ids += [sid for sid in ids if sid not in inbox_ids and sid in songs]
        base = read_json(self.files["positions"], None)
        on_map = set((base or {}).get("songs", {}))
        by_song: dict[str, list[str]] = {}
        for v in theirs["versions"] + overlay:
            for sid in v.get("song_ids") or []:
                by_song.setdefault(sid, []).append(v.get("name_fixed") or Path(v["path"]).stem)
        return Plan(overlay, songs, [s for s in inbox_ids if s not in on_map], alias, base, by_song)

    def write_stage_versions(self, plan: Plan) -> Path:
        theirs = read_json(self.names_file, {"versions": [], "songs": []})
        their_ids = {s["id"] for s in theirs["songs"]}
        extra = [plan.songs[sid] for sid in sorted(plan.songs) if sid not in their_ids]
        path = self.stage / "versions.json"
        write_json(path, {"generated_at": theirs.get("generated_at"),
                          "about": "data/names/versions.json plus the inbox's new files, for place.py --versions",
                          "versions": theirs["versions"] + plan.overlay_versions,
                          "songs": theirs["songs"] + extra})
        return path

    # -- 2. scores: the layout's own prompts, answered by claude -p

    def mine(self, doc: dict, sid: str, plan: Plan, ok) -> dict | None:
        for k in (sid, plan.alias.get(sid)):
            if k and ok(doc.get(k)):
                return doc[k]
        return None

    def parallel(self, fn, items: list, errors: list[str]) -> list:
        """fn on every item, four at a time. A missing login stops the rest and is said once."""
        out, stop = [], False
        with ThreadPoolExecutor(max_workers=WORKERS) as ex:
            futures = [ex.submit(fn, i) for i in items]
            for fut in futures:
                try:
                    out.append(fut.result())
                except NotLoggedIn as e:
                    if not stop:
                        errors.append(str(e))
                    stop = True
                except Exception as e:  # one bad song does not stop the rest
                    errors.append(f"{type(e).__name__}: {e}")
        return out

    def scores(self, plan: Plan, force: bool) -> tuple[dict, set[str], ClaudeCLI, list[str]]:
        """(merged scores doc for place.py, songs scored for this map, client, errors).
        v1: one call per new song (score_song in server/layout/score.py, the v1 axes). v2 adds one
        call per new song for its genre axis and one per new file (prompts from score_v2.py)."""
        S, S2 = scorer_modules(self.map)
        client = ClaudeCLI(self.model, self.claude)
        errors: list[str] = []
        state = read_json(self.state_file, {})
        paused = not force and time.time() < state.get("score_retry_after", 0)
        today = now()

        # v1 axes: year, energy, mood, scene, and v1's genre mix. Both maps need them.
        theirs1 = read_json(map_files("v1")["scores"], {"songs": {}})
        mine1 = read_json(self.scores_file, {"songs": {}})
        ok1 = lambda sc: bool(sc) and sc.get("prompt_version") == S.PROMPT_VERSION  # noqa: E731
        got1 = {sid: theirs1["songs"].get(sid) if ok1(theirs1["songs"].get(sid)) else self.mine(mine1["songs"], sid, plan, ok1)
                for sid in plan.candidates}
        todo = [sid for sid, sc in got1.items() if not sc]

        def one1(sid: str):
            s = plan.songs[sid]
            sc = S.score_song(s, plan.versions_by_song.get(sid, []), client=client)
            sc.update(title=s["title"], artists=s.get("artists") or [], prompt_version=S.PROMPT_VERSION,
                      scored_at=today, scored_by=client.label)
            return sid, sc

        if todo and not paused:
            for sid, sc in self.parallel(one1, todo, errors):
                got1[sid] = mine1["songs"][sid] = sc
            mine1["about"] = ("v1 scores for songs the inbox brought in, from `claude -p` with the layout's own "
                              "prompt and axes (server/layout/score.py). Keyed by song id like song-scores.json.")
            write_json(self.scores_file, mine1)
        got1 = {k: v for k, v in got1.items() if v}

        if self.map == "v1":
            doc = read_json(self.files["scores"], {"songs": {}})
            doc["songs"] = {**got1, **doc.get("songs", {})}  # the layout's own score wins
            done = set(got1)
        else:
            doc, done = self.scores_v2(plan, S2, client, got1, paused, today, errors)
        todo_left = [sid for sid in plan.candidates if sid not in done]
        if client.calls or (todo_left and not paused):
            state["score_retry_after"] = time.time() + SCORE_RETRY_S if todo_left else 0
            write_json(self.state_file, state)
        if todo_left and paused:
            errors.append(f"scorer paused until {datetime.fromtimestamp(state['score_retry_after']):%H:%M}")
        return doc, done, client, errors

    def scores_v2(self, plan, S2, client, got1, paused, today, errors) -> tuple[dict, set[str]]:
        cfg = S2.load_config()
        gs = S2.genre_set(cfg)
        system = S2.system_prompt(cfg)
        theirs = read_json(self.files["scores"], {"songs": {}, "versions": {}})
        mine = read_json(self.scores_v2_file, {"songs": {}, "versions": {}})
        ok2 = lambda sc: bool(sc) and sc.get("genre_set") == gs  # noqa: E731
        songs = {sid: theirs["songs"].get(sid) if ok2(theirs["songs"].get(sid)) else self.mine(mine["songs"], sid, plan, ok2)
                 for sid in plan.candidates}

        def one_song(sid: str):
            s, v1 = plan.songs[sid], got1[sid]
            out = client.ask(system, json.dumps({"title": s["title"], "artists": s.get("artists") or []},
                                                ensure_ascii=False), S2.schema(cfg, False))
            return sid, {**{k: v1.get(k) for k in ("year", "energy", "mood", "scene")}, "title": s["title"],
                         "artists": s.get("artists") or [], "genre": S2.norm(out["genre"]),
                         "english": out["english"], "genre_set": gs, "prompt_version": S2.PROMPT_VERSION,
                         "scored_at": today, "scored_by": client.label}

        todo = [sid for sid, sc in songs.items() if not sc and sid in got1]
        if todo and not paused:
            for sid, sc in self.parallel(one_song, todo, errors):
                songs[sid] = mine["songs"][sid] = sc
        all_songs = {**mine["songs"], **theirs["songs"]}

        # Each new file is scored too: it sits beside its songs as a satellite on map v2.
        files = {}
        for v in plan.overlay_versions:
            key = S2.rel(v["path"])
            files[key] = theirs["versions"].get(key) if ok2(theirs["versions"].get(key)) else \
                (mine["versions"].get(key) if ok2(mine["versions"].get(key)) else None)

        def one_file(v: dict):
            sids = v.get("song_ids") or []
            ctx = {"file": v.get("name_fixed"), "kind": v.get("kind"), "made_by": v.get("made_by"),
                   "songs": [{"title": all_songs.get(s, {}).get("title", s), "genre": all_songs.get(s, {}).get("genre")}
                             for s in sids]}
            out = client.ask(system, json.dumps(ctx, ensure_ascii=False), S2.schema(cfg, True))
            en = [all_songs.get(s, {}).get("english", 0.5) for s in sids]
            return S2.rel(v["path"]), {
                "genre": S2.norm(out["genre"]), "energy": round(out["energy"], 3),
                "english": round(sum(en) / len(en), 3) if en else 0.5, "kind": v.get("kind"),
                "made_by": v.get("made_by"), "name": v.get("name_fixed"), "song_ids": sids, "genre_set": gs,
                "prompt_version": S2.PROMPT_VERSION, "scored_at": today, "scored_by": client.label}

        ftodo = [v for v in plan.overlay_versions if not files[S2.rel(v["path"])]
                 and all(s in all_songs for s in v.get("song_ids") or [])]
        if ftodo and not paused:
            for key, sc in self.parallel(one_file, ftodo, errors):
                files[key] = mine["versions"][key] = sc
        if todo or ftodo:
            mine["about"] = ("v2 genre axis for songs and files the inbox brought in, from `claude -p` with the "
                             "layout's own prompt (server/layout/score_v2.py). Keyed like song-scores-v2.json.")
            write_json(self.scores_v2_file, mine)
        done = {sid for sid, sc in songs.items() if sc}
        doc = copy.deepcopy(theirs)
        doc["songs"] = {**{k: v for k, v in songs.items() if v}, **theirs["songs"]}
        doc["versions"] = {**{k: v for k, v in files.items() if v}, **theirs["versions"]}
        return doc, done

    # -- 3. place: place.py --only

    def place(self, plan: Plan, scored: set[str], stage_versions: Path, stage_scores: Path) -> tuple[dict, dict]:
        """Scored candidates on the map by the layout's own one-song mode, against the frozen map.
        Returns (spots of every candidate placed so far, nearest songs of the ones placed now)."""
        record = read_json(self.placed_record, {"songs": {}})
        prev = copy.deepcopy(plan.base)
        carried = {}
        for sid in plan.candidates:
            p = record["songs"].get(sid) or record["songs"].get(plan.alias.get(sid, ""))
            if p:
                prev["songs"][sid] = {k: v for k, v in p.items() if k not in ("placed_at", "inbox")}
                carried[sid] = p
        fresh_ids = [sid for sid in plan.candidates if sid in scored and sid not in carried]
        near: dict = {}
        if fresh_ids:
            pos = self.stage / "positions-run.json"
            write_json(pos, prev)
            cmd = ["uv", "run", "--quiet", "--script", PLACE, *MAPS[self.map][1]]
            for sid in fresh_ids:
                cmd += ["--only", sid]
            cmd += ["--versions", stage_versions, "--scores", stage_scores, "--positions", pos,
                    "--neighbours", self.stage / "neighbours.json", "--preview", self.stage / "preview.html"]
            if self.map == "v2":
                es = self.stage / "positions-es.json"
                if self.files.get("positions_es") and self.files["positions_es"].exists():
                    shutil.copy(self.files["positions_es"], es)
                cmd += ["--positions-es", es, "--preview-es", self.stage / "preview-es.html"]
            r = run(cmd)
            if r.returncode != 0:
                raise StepFailed(f"place.py --only: {(r.stderr or r.stdout)[-400:].strip()}")
            out = read_json(pos, {"songs": {}})
            for sid, p in prev["songs"].items():
                o = out["songs"].get(sid)
                if o and not o.get("pinned") and (o["x"], o["y"]) != (p["x"], p["y"]):
                    raise MovedSong(f"place.py moved {sid} from {p['x']},{p['y']} to {o['x']},{o['y']}; nothing imported")
            nbdoc = read_json(self.stage / "neighbours.json", {})
            nb = nbdoc.get("songs") or nbdoc.get("items") or {}  # v2 lists songs and files together
            for sid in fresh_ids:
                if sid in out["songs"]:
                    record["songs"][sid] = {**out["songs"][sid], "inbox": True, "placed_at": now()}
                    near[sid] = [n for n in nb.get(sid, []) if n[0] in plan.songs][:5]
            record.update(model=out.get("model"), map=self.map,
                          about=f"Every spot the inbox gave a new song on map {self.map} (place.py --only).")
            write_json(self.placed_record, record)
        spots = {}
        for sid in plan.candidates:
            p = record["songs"].get(sid) or record["songs"].get(plan.alias.get(sid, ""))
            if p:
                spots[sid] = p
        write_json(self.placed_file, {
            "about": "Where the inbox put each new song on the current map; `djmap import` folds these in "
                     "until the layout places the song itself.",
            "map": self.map, "model": record.get("model"), "positions": str(self.files["positions"].relative_to(REPO)),
            "songs": record["songs"]})
        return spots, near

    # -- 4. import: a plain djmap import, which folds in data/inbox

    def import_db(self) -> dict:
        cmd = ["uv", "run", "--quiet", "djmap", "--db", self.db, "import", "--inbox", self.data,
               "--positions", self.files["positions"], "--json"]
        extra = [r for r in self.roots if not any(r.is_relative_to(d) for d in IMPORT_ROOTS)]
        if extra:  # a test folder: scan it as well as his, or his files would read as gone
            for r in IMPORT_ROOTS + extra:
                cmd += ["--root", r]
        r = run(cmd, cwd=SERVER)
        if r.returncode != 0:
            raise StepFailed(f"djmap import: {(r.stderr or r.stdout)[-400:].strip()}")
        return json.loads(r.stdout[r.stdout.index("{"):])

    def db_state(self, paths: list[str], song_ids: list[str]) -> tuple[set[str], set[str]] | None:
        """(paths attached to a song, song ids with a spot on the map), or None if unreadable just now."""
        linked = self.db_linked_paths()
        placed = self.query(f"SELECT song_id FROM placement WHERE song_id IN ({','.join('?' * len(song_ids))})",
                            song_ids)
        if linked is None or placed is None:
            return None
        return linked & set(paths), {r[0] for r in placed}

    def out_of_date(self) -> str | None:
        """Why the database lacks what the inbox holds, or None. A plain `djmap import` folds the inbox
        in; one run with --no-inbox or other files does not, and the next cycle imports again."""
        plan = self.plan()
        record = read_json(self.placed_record, {"songs": {}})["songs"]
        want = [sid for sid in plan.candidates if sid in record or plan.alias.get(sid) in record]
        paths = [v["path"] for v in plan.overlay_versions]
        if not paths and not want:
            return None
        state = self.db_state(paths, want)
        if state is None:
            return None  # cannot tell just now: the next cycle looks again
        linked, placed = state
        if len(linked) < len(paths):
            return f"{len(paths) - len(linked)} inbox files are not attached to their songs"
        if len(placed) < len(want):
            return f"{len(want) - len(placed)} inbox songs are off the map"
        return None

    def pending_scores(self) -> list[str]:
        plan = self.plan()
        record = read_json(self.placed_record, {"songs": {}})["songs"]
        return [sid for sid in plan.candidates if sid not in record and plan.alias.get(sid) not in record]

    # -- one cycle

    def process(self, files: list[tuple[Path, Path]], why: str = "new files") -> list[dict]:
        t0 = time.monotonic()
        secs: dict[str, float] = {}
        self.data.mkdir(parents=True, exist_ok=True)
        with open(self.data / ".lock", "w") as fh:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                self.say("another inbox run is busy; skipped")
                return []
            new_versions = []
            if files:
                new_versions, new_songs, errors = self.read_names(files)
                if errors:
                    state = read_json(self.state_file, {})
                    for p, e in errors.items():
                        st = Path(p).stat()
                        state.setdefault("failed", {})[p] = {"size": st.st_size, "mtime": st.st_mtime, "error": e}
                        self.say(f"  could not read {Path(p).name}: {e}")
                    write_json(self.state_file, state)
                self.stage_names(new_versions, new_songs)
            secs["names"] = round(time.monotonic() - t0, 2)

            t = time.monotonic()
            plan = self.plan()
            if plan.base is None:
                raise StepFailed(f"the layout has no {self.files['positions'].name} yet; run place.py once")
            stage_versions = self.write_stage_versions(plan)
            doc, scored, client, score_errors = self.scores(plan, force=bool(files))
            for e in score_errors:
                self.say(f"  scorer: {e}")
            stage_scores = self.stage / "song-scores.json"
            write_json(stage_scores, doc)
            secs["score"] = round(time.monotonic() - t, 2)

            t = time.monotonic()
            spots, near = self.place(plan, scored, stage_versions, stage_scores)
            secs["place"] = round(time.monotonic() - t, 2)
            if why == "retry scores" and not near:
                return []  # still no score: nothing new to import

            t = time.monotonic()
            report = self.import_db()
            secs["import"] = round(time.monotonic() - t, 2)
            secs["total"] = round(time.monotonic() - t0, 2)

            linked, on_map = self.db_state([v["path"] for v in new_versions], list(plan.candidates)) or (set(), set())
            entries = self.log(new_versions, plan, doc, spots, near, client, secs, linked, on_map, why)
            answered = sum(1 for c in client.calls if c.get("ok"))
            ib = report.get("inbox") or {}
            self.say(f"  {why}: {len(new_versions)} files read, {answered} of {len(client.calls)} claude -p calls "
                     f"answered, {len(near)} songs placed on map {self.map}, imported ({ib.get('versions_added', 0)} "
                     f"inbox files, {ib.get('positions_added', 0)} inbox spots) in {secs['total']:.1f} s "
                     f"(names {secs['names']}, score {secs['score']}, place {secs['place']}, import {secs['import']})")
            return entries

    def log(self, new_versions, plan, doc, spots, near, client, secs, linked, on_map, why) -> list[dict]:
        titles = {sid: s["title"] for sid, s in plan.songs.items()}
        calls = [{k: c.get(k) for k in ("model", "seconds", "ok", "cost_usd_notional", "tokens")} for c in client.calls]
        scores = doc.get("songs", {})
        entries = []
        for v in new_versions:
            st = Path(v["path"]).stat()
            songs = []
            for sid in v["song_ids"]:
                sc, p = scores.get(sid), spots.get(sid)
                songs.append({
                    "id": sid, "title": titles.get(sid, sid), "new_song": sid in plan.candidates,
                    "score": {k: sc.get(k) for k in ("genre", "year", "energy", "mood", "scene", "english",
                                                     "confidence", "why", "artists_guess", "scored_by") if k in sc}
                    if sc and sid in plan.candidates else None,
                    "placed": {k: p.get(k) for k in ("x", "y", "genre", "between") if k in p} if p else None,
                    "neighbours": [[n, titles.get(n, n), d] for n, d in near.get(sid, [])],
                })
            new_ids = [s["id"] for s in songs if s["new_song"]]
            if v["path"] not in linked:
                status = "not imported"
            elif any(sid not in on_map for sid in new_ids):
                status = "in the library, waiting for a score to go on the map"
            elif new_ids:
                status = "on the map"
            else:
                status = "in the library; its songs were already on the map"
            entries.append({
                "at": now(), "event": "added", "map": self.map, "file": v["path"], "name": v.get("name_fixed"),
                "kind": v.get("kind"), "made_by": v.get("made_by"), "songs": songs, "status": status,
                "claude_calls": calls, "seconds": secs,
                "seconds_since_file_appeared": round(time.time() - max(st.st_mtime, st.st_ctime), 1),
            })
        if not new_versions:
            entries.append({"at": now(), "event": why, "map": self.map, "claude_calls": calls, "seconds": secs,
                            "placed": sorted(near)})
        with open(self.log_file, "a", encoding="utf-8") as f:
            for e in entries:
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
        for e in entries:
            if e["event"] == "added":
                self.say(f"  + {Path(e['file']).name}: {e['status']}"
                         + "".join(f"\n      {s['title']}: {s['placed']['genre']} at "
                                   f"{s['placed']['x']:.3f},{s['placed']['y']:.3f}, near "
                                   + ", ".join(n[1] for n in s['neighbours'][:3])
                                   for s in e["songs"] if s["placed"] and s["neighbours"]))
        return entries

    # -- the loop

    def tick(self) -> list[dict]:
        ready, settling = self.find_new()
        if settling and not ready:  # a copy in progress: wait for it in this cycle, not the next
            time.sleep(self.settle_s)
            ready, settling = self.find_new()
        if settling:
            self.say(f"  {len(settling)} files still being copied; next cycle")
        if ready:
            self.say(f"{now()[11:19]} {len(ready)} new: " + ", ".join(p.name for p, _ in ready[:5])
                     + (f" and {len(ready) - 5} more" if len(ready) > 5 else ""))
            return self.process(ready)
        state = read_json(self.state_file, {})
        if self.pending_scores() and time.time() >= state.get("score_retry_after", 0):
            self.say(f"{now()[11:19]} scoring songs that are still waiting")
            return self.process([], why="retry scores")
        why = self.out_of_date()
        if why:
            self.say(f"{now()[11:19]} {why}: importing again")
            return self.process([], why="re-import")
        return []

    def watch(self, every: float) -> None:
        self.say(f"Watching {', '.join(map(str, self.roots))} every {every:.0f} s, map {self.map}. Ctrl-C stops.")
        while True:
            try:
                self.tick()
            except KeyboardInterrupt:
                raise
            except Exception as e:  # keep watching; the next cycle tries again
                self.say(f"{now()[11:19]} error: {type(e).__name__}: {e}")
            time.sleep(every)


# ---------------------------------------------------------------- command line


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["watch", "scan", "once", "status"])
    ap.add_argument("--map", choices=sorted(MAPS), default=MAP, help=f"map to place new songs on (default {MAP})")
    ap.add_argument("--root", action="append", type=Path, help="music folder to watch (default ~/Music/DJ)")
    ap.add_argument("--data", type=Path, default=INBOX_DATA, help="the inbox's own files (default data/inbox)")
    ap.add_argument("--db", type=Path, default=LIBRARY_DB, help="library database (default data/library.db)")
    ap.add_argument("--names-file", type=Path, default=NAMES_FILE, help=argparse.SUPPRESS)
    ap.add_argument("--model", default="sonnet", help="model for claude -p (default sonnet)")
    ap.add_argument("--claude", default=CLAUDE, help="the claude command (default ~/.local/bin/claude)")
    ap.add_argument("--every", type=float, default=30, help="seconds between checks (default 30)")
    ap.add_argument("--settle", type=float, default=SETTLE_S, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    claude = str(Path(a.claude).expanduser().resolve()) if "/" in a.claude else a.claude  # it runs elsewhere
    box = Inbox(data=a.data.resolve(), roots=[r.expanduser().resolve() for r in a.root] if a.root else [MUSIC],
                db=a.db.resolve(), names_file=a.names_file, map=a.map, model=a.model, claude=claude,
                settle_s=a.settle)
    if a.command == "scan":
        ready, settling = box.find_new()
        total = len(box.audio_files())
        print(f"{len(ready) + len(settling)} new music files of {total} under {', '.join(map(str, box.roots))}.")
        for p, _ in ready:
            print("  ", p)
        for p in settling:
            print("   (still being copied)", p)
        return 0
    if a.command == "status":
        plan = box.plan()
        pending = box.pending_scores()
        print(f"Map {box.map}. {len(plan.overlay_versions)} files the names file does not list yet; "
              f"{len(plan.candidates)} songs the layout has not placed itself; {len(pending)} waiting for a score.")
        for sid in plan.candidates:
            print("  ", sid, "(waiting for a score)" if sid in pending else "")
        why = box.out_of_date()
        print(f"Library database: {why}." if why else "Library database: up to date.")
        return 0
    if a.command == "once":
        box.tick()
        return 0
    try:
        box.watch(a.every)
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
