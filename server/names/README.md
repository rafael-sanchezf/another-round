# File names to songs

Reads every music file's name, folder and tags into songs and versions (ARCHITECTURE.md, "File
names to songs"). Read only: no music file is renamed, moved or written.

```
uv run --script server/names/read_names.py          # writes data/names/versions.json and review.md
uv run --script server/names/read_names.py --test   # accent repair cases only
```

A re-run with nothing changed leaves both files byte-identical, `generated_at` included.

| File | What |
|---|---|
| `read_names.py` | The rules pass: accents, kind, maker, BPM, song titles; then joins the model pass |
| `songs.txt` | Model pass: every song, its artists, style and year guesses with confidence, other spellings |
| `makers.txt` | One spelling per remixer or mashup maker |
| `overrides.txt` | Model pass: per-file corrections where the rules read a name wrong |
| `review.py` | Writes `data/names/review.md`, the ranked list of what Rafa should check |

Broken accents: pack names came out of zip files written in DOS code page 850 and read back as
Mac Roman (`Reh£so` is Rehúso, `Beltr†n` is Beltrán); seven names were UTF-8 read as Latin-1
(`DÃ¡kiti`). Display names are repaired; the files keep their names.

Same title by different artists is never merged: both songs go in `songs.txt` and the file picks
one with `Title @ Artist`, with a `review` line. Official remixes ("Sola Remix") are filed under the
original song and listed in review.md.
