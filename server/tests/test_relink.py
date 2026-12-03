from djmap.relink import MoveLog, Resolver

ROWS = [
    {"action": "move-folder", "from": "/old/Remixes", "to_or_kept": "/new/Rekordbox library"},
    {"action": "trash", "from": "/old/Remixes/dupe.mp3", "to_or_kept": "kept: /old/Remixes/Pack/keep.mp3"},
    {"action": "move-file", "from": "/dl/a.mp3", "to_or_kept": "/new/Singles/a.mp3"},
]
ON_DISK = {"/new/Rekordbox library/Pack/keep.mp3", "/new/Rekordbox library/x.mp3", "/new/Singles/a.mp3",
           "/elsewhere/Luigi Beltr†n Pack/Song.mp3", "/one/Twin.mp3", "/two/Twin.mp3"}


def resolver():
    return Resolver(MoveLog(ROWS), sorted(ON_DISK), exists=ON_DISK.__contains__)


def test_folder_move():
    m = resolver().resolve("/old/Remixes/x.mp3")
    assert (m.path, m.method) == ("/new/Rekordbox library/x.mp3", "move-log")


def test_trashed_duplicate_follows_the_kept_copy_through_the_folder_move():
    m = resolver().resolve("/old/Remixes/dupe.mp3")
    assert m.path == "/new/Rekordbox library/Pack/keep.mp3"


def test_file_move_and_exists():
    assert resolver().resolve("/dl/a.mp3").path == "/new/Singles/a.mp3"
    assert resolver().resolve("/new/Singles/a.mp3").method == "exists"


def test_file_name_fallback_across_spellings():
    m = resolver().resolve("/usb/Luigi Beltrán Pack/Song.mp3")
    assert (m.path, m.method) == ("/elsewhere/Luigi Beltr†n Pack/Song.mp3", "file-name")


def test_ambiguous_and_missing():
    m = resolver().resolve("/usb/Twin.mp3")
    assert m.method == "ambiguous" and set(m.candidates) == {"/one/Twin.mp3", "/two/Twin.mp3"}
    assert resolver().resolve("/usb/nothing.mp3").method == "none"
