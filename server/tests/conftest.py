"""A tiny fake music library on disk, the 10-entry names fixture, a hand-written rekordbox.xml
and a move log, so every test runs without touching his real files."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from djmap import importer, rekordbox
from djmap.db import connect

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def lib(tmp_path: Path):
    root = tmp_path / "DJ"
    names_tpl = (FIXTURES / "versions.json").read_text(encoding="utf-8")
    names = json.loads(names_tpl.replace("{ROOT}", str(root)))
    for v in names["versions"]:
        p = Path(v["path"])
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"")  # not real audio: the scan must survive files it cannot read
    names_path = tmp_path / "names" / "versions.json"
    names_path.parent.mkdir()
    names_path.write_text(json.dumps(names, ensure_ascii=False), encoding="utf-8")

    move_log = tmp_path / "moves.csv"
    with move_log.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["action", "from", "to_or_kept", "bytes_or_audio_count", "md5"])
        w.writerow(["trash", "/OLD/Remixes Spotify/Titi Me PreguntÃ³ x Party Rock.mp3",
                    "kept: /OLD/Remixes Spotify/Titi Me Pregunt¢ x Party Rock (Luigi Beltr†n 111-130 Transition Mashup).mp3",
                    "1", "x"])
        w.writerow(["move-folder", "/OLD/Remixes Spotify", str(root / "Rekordbox library"), "6", ""])

    db_path = tmp_path / "library.db"

    class Lib:
        pass

    L = Lib()
    L.root, L.names_path, L.move_log, L.db_path, L.tmp = root, names_path, move_log, db_path, tmp_path
    L.xml = FIXTURES / "rekordbox.xml"

    L.positions = tmp_path / "layout" / "positions.json"
    L.inbox = tmp_path / "inbox"  # the inbox step's staging, empty unless a test writes it
    L.drafts = tmp_path / "recipes" / "drafts.json"

    def run(xml: bool = True, inbox: bool = True):
        conn = connect(db_path)
        rb = rekordbox.read_xml(L.xml) if xml else None
        rep = importer.run(conn, roots=[root], names_path=names_path, move_log_path=move_log, rekordbox=rb,
                           positions_path=L.positions, inbox_dir=L.inbox if inbox else None)
        return conn, rep

    L.run = run
    return L
