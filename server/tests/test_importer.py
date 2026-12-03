import json
import os

from djmap import rekordbox


def counts(conn):
    return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            for t in ("song", "version", "version_song", "rekordbox_track", "cue", "playlist", "playlist_track", "play")}


def test_xml_reader_reads_the_export_shape(lib):
    rb = rekordbox.read_xml(lib.xml)
    assert len(rb.tracks) == 7
    t = rb.tracks[0]
    assert (t.rb_id, t.bpm, t.musical_key, t.play_count) == ("101", 105.0, "8A", 3)
    assert t.path == "/OLD/Remixes Spotify/Mil Tequilas x Me Rehúso.mp3"
    kinds = sorted((c.kind, c.type, c.num) for c in rb.cues)
    assert kinds == [("hot", "cue", 0), ("hot", "loop", 1), ("memory", "cue", None)]
    loop = next(c for c in rb.cues if c.type == "loop")
    assert loop.end_s == 154.571 and loop.color == "#ff8c00"
    names = {p.name: p for p in rb.playlists}
    assert names["Sets"].kind == "folder" and names["Friday"].parent_id == names["Sets"].id
    assert names["Friday"].track_ids == ["101", "102"]
    assert [(p.rb_id, p.played_at) for p in rb.plays] == [("101", "2026-11-20")]


def test_import_builds_songs_versions_and_matches_rekordbox(lib):
    conn, rep = lib.run()
    c = counts(conn)
    assert c["version"] == 10 and c["song"] == 10
    assert rep.names_versions_matched == 10 and not rep.names_problems
    # of 7 Rekordbox tracks: 4 found through the move log, 1 by name, 1 missing, 1 its own sampler sound
    assert rep.rekordbox_own_sounds == 1
    assert rep.rekordbox_matched == {"move-log": 4, "file-name": 1, "none": 1}
    assert [u["rb_path"] for u in rep.rekordbox_unmatched] == ["/OLD/Gone/Missing.mp3"]
    # the trashed duplicate and the kept file are one version
    assert len(rep.rekordbox_shared_files) == 1 and sorted(rep.rekordbox_shared_files[0]["rb_ids"]) == ["103", "104"]
    v = conn.execute("SELECT * FROM version WHERE file_name LIKE 'Mil Tequilas%'").fetchone()
    assert (v["kind"], v["bpm"], v["bpm_source"], v["musical_key"], v["in_rekordbox"]) == ("mashup", 105.0, "rekordbox", "8A", 1)
    songs = [r[0] for r in conn.execute(
        "SELECT song_id FROM version_song WHERE version_id=? ORDER BY position", (v["id"],))]
    assert songs == ["mil-tequilas--el-alfa", "me-rehuso--danny-ocean"]
    # a file Rekordbox does not know gets its BPM from its name
    y = conn.execute("SELECT bpm, bpm_source FROM version WHERE file_name LIKE 'Me Reh%Yonaguni%'").fetchone()
    assert (y["bpm"], y["bpm_source"]) == (104.87, "rekordbox")
    assert c["cue"] == 3 and c["playlist"] == 2 and c["playlist_track"] == 2
    p = conn.execute("SELECT * FROM play").fetchone()
    assert (p["source"], p["played_at"], p["version_id"]) == ("rekordbox", "2026-11-20", v["id"])


def test_reimport_is_idempotent_and_keeps_his_rows(lib):
    conn, _ = lib.run()
    conn.execute("INSERT INTO placement (song_id, x, y, grp) VALUES ('me-rehuso--danny-ocean', 0.4, 0.6, 'reggaeton')")
    conn.execute("INSERT INTO link (from_song_id, to_song_id, note) VALUES ('me-rehuso--danny-ocean', 'tusa--karol-g', 'same key')")
    conn.execute("INSERT INTO play (version_id, played_at, source, source_ref) VALUES (1, '2026-12-02T23:00:00', 'tap', 'tap:1')")
    conn.commit()
    before = counts(conn)
    ids_before = dict(conn.execute("SELECT path, id FROM version").fetchall())
    conn2, rep = lib.run()
    assert counts(conn2) == before
    assert dict(conn2.execute("SELECT path, id FROM version").fetchall()) == ids_before
    assert rep.plays_added == 0 and rep.files_new == 0
    assert tuple(conn2.execute("SELECT x, y, grp FROM placement").fetchone()) == (0.4, 0.6, "reggaeton")
    assert conn2.execute("SELECT note FROM link").fetchone()[0] == "same key"


def test_corrections_win_over_files(lib):
    conn, _ = lib.run()
    path = str(lib.root / "Rekordbox library" / "Otra Vez x Neverita.mp3")
    conn.executemany(
        "INSERT INTO correction (target, target_key, field, value) VALUES (?,?,?,?)",
        [("version", path, "kind", json.dumps("transition")),
         ("version", path, "bpm", json.dumps(98)),
         ("version", path, "song_ids", json.dumps(["neverita--bad-bunny", "otra-vez--zion-lennox"])),
         ("song", "tusa--karol-g", "style", json.dumps("old school")),
         ("song", "tusa--karol-g", "aliases", json.dumps(["Tusa Remix"]))],
    )
    conn.commit()
    conn2, rep = lib.run()
    assert rep.corrections_applied == 5
    v = conn2.execute("SELECT id, kind, bpm, bpm_source FROM version WHERE path=?", (path,)).fetchone()
    assert (v["kind"], v["bpm"], v["bpm_source"]) == ("transition", 98, "correction")
    order = [r[0] for r in conn2.execute("SELECT song_id FROM version_song WHERE version_id=? ORDER BY position", (v["id"],))]
    assert order == ["neverita--bad-bunny", "otra-vez--zion-lennox"]
    assert conn2.execute("SELECT style FROM song WHERE id='tusa--karol-g'").fetchone()[0] == "old school"
    assert "tusa remix" in conn2.execute("SELECT search_text FROM song WHERE id='tusa--karol-g'").fetchone()[0]


def test_file_gone_is_kept_but_hidden(lib):
    conn, _ = lib.run()
    gone = lib.root / "New, not in Rekordbox" / "Singles" / "Yonaguni.mp3"
    os.remove(gone)
    conn2, rep = lib.run()
    assert rep.files_gone == 1
    assert conn2.execute("SELECT present FROM version WHERE path=?", (str(gone),)).fetchone()[0] == 0


def test_without_names_file_files_still_get_readable_names(lib):
    os.remove(lib.names_path)
    conn, rep = lib.run(xml=False)
    assert rep.names_file is None and counts(conn)["song"] == 0
    names = {r[0] for r in conn.execute("SELECT name_fixed FROM version")}
    assert "Me Rehúso x Yonaguni (Luigi Beltrán 105-98 Transition Mashup)" in names


def test_masterdb_reader_maps_history_cues_and_playlists(tmp_path):
    """An unencrypted stand-in built with pyrekordbox's own tables: his real master.db has no
    cues and no history yet, so this is the only check of those two paths."""
    import datetime as dt

    from sqlalchemy import MetaData, create_engine
    from sqlalchemy.orm import Session
    from pyrekordbox.masterdb import models as m

    path = tmp_path / "rekordbox" / "master-test.db"
    path.parent.mkdir()
    engine = create_engine(f"sqlite:///{path}")
    # Rekordbox's tables, minus the NOT NULL rules on columns this test does not fill
    md = MetaData()
    for t in m.Base.metadata.sorted_tables:
        t.to_metadata(md)
    for t in md.sorted_tables:
        for col in t.columns:
            col.nullable = col.nullable or not col.primary_key
    md.create_all(engine)
    when = dt.datetime(2026, 11, 28, 23, 15)
    with Session(engine) as s:
        s.add(m.DjmdContent(ID="1", Title="Me Rehuso", FolderPath="/OLD/Remixes Spotify/a.mp3", FileNameL="a.mp3", BPM=10500, Length=200))
        s.add(m.DjmdCue(ID="c1", ContentID="1", InMsec=32025, OutMsec=-1, Kind=1, ColorTableIndex=-1))
        s.add(m.DjmdCue(ID="c2", ContentID="1", InMsec=25, OutMsec=-1, Kind=0, ColorTableIndex=-1))
        s.add(m.DjmdPlaylist(ID="p1", Name="Friday", Attribute=0, ParentID="root", Seq=1))
        s.add(m.DjmdSongPlaylist(ID="sp1", PlaylistID="p1", ContentID="1", TrackNo=1))
        s.add(m.DjmdHistory(ID="h1", Name="2026-11-28", Attribute=0, ParentID="root", DateCreated="2026-11-28"))
        s.add(m.DjmdSongHistory(ID="hs1", HistoryID="h1", ContentID="1", TrackNo=1, created_at=when))
        s.commit()
    lib = rekordbox.read_masterdb(path, unlock=False)
    assert [(t.rb_id, t.bpm, t.duration_s) for t in lib.tracks] == [("1", 105.0, 200.0)]
    assert sorted((c.kind, c.num, c.start_s) for c in lib.cues) == [("hot", 0, 32.025), ("memory", None, 0.025)]
    assert [(p.name, p.kind, p.track_ids) for p in lib.playlists] == [("Friday", "playlist", ["1"])]
    assert [(p.rb_id, p.played_at, p.set_name) for p in lib.plays] == [("1", "2026-11-28T23:15:00", "2026-11-28")]


def test_masterdb_reader_refuses_the_original(tmp_path):
    import pytest

    from djmap.paths import REKORDBOX_MASTER

    with pytest.raises(ValueError):
        rekordbox.read_masterdb(REKORDBOX_MASTER)
