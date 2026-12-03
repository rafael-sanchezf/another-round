"""Text folding for search: accents, case and the broken spellings in his file names.

Two kinds of broken name show up in the library:

- Zip packs made on Windows store names in the DOS Latin code page (cp850); macOS unzips them
  as Mac Roman. "Rehúso" becomes "Reh£so", "Beltrán" becomes "Beltr†n", "RUMBATÓN" becomes
  "RUMBAT‡N".
- UTF-8 read as Windows Latin: "Preguntó" becomes "PreguntÃ³", and a decomposed "í" becomes "iÌ".

`variants` undoes both, and `fold` lowercases and strips accents, so "Reh£so", "Rehúso",
"REHUSO" and "rehuso" all fold to "rehuso".
"""

from __future__ import annotations

import re
import unicodedata

_NON_ALNUM = re.compile(r"[^0-9a-z]+")


def _repair_dos_as_macroman(s: str) -> str | None:
    try:
        fixed = unicodedata.normalize("NFC", s.encode("mac_roman").decode("cp850"))
    except (UnicodeEncodeError, UnicodeDecodeError):
        return None
    return fixed if fixed != s else None


def _repair_utf8_as_latin(s: str) -> str | None:
    for codec in ("cp1252", "latin-1", "mac_roman"):
        try:
            fixed = unicodedata.normalize("NFC", s.encode(codec).decode("utf-8"))
        except (UnicodeEncodeError, UnicodeDecodeError):
            continue
        if fixed != s:
            return fixed
    return None


def variants(s: str) -> list[str]:
    """The string as given plus each repaired reading of it, NFC, without duplicates."""
    s = unicodedata.normalize("NFC", s or "")
    out = [s]
    if not _suspicious(s):
        return out
    for repair in (_repair_dos_as_macroman, _repair_utf8_as_latin):
        fixed = repair(s)
        if fixed and fixed not in out:
            out.append(fixed)
    return out


def _suspicious(s: str) -> bool:
    """Any character outside plain ASCII and the usual Spanish letters."""
    return any(ord(c) > 127 and c not in _SPANISH for c in s)


def best_repair(s: str) -> str:
    """The most plausible display form: a repair is used only if it yields Spanish letters."""
    s = unicodedata.normalize("NFC", s or "")
    for candidate in variants(s)[1:]:
        if _looks_spanish(candidate) and not _looks_spanish(s):
            return candidate
    return s


_SPANISH = set("áéíóúüñÁÉÍÓÚÜÑ¡¿")
_JUNK = set("£†¢¡¤¥§¶ß®©™´¨≠ÆØ∞±≤≥µ∂∑∏π∫ªºΩæø¿¬√ƒ≈∆«»…ÀÃÕŒœ–—“”‘’÷◊ÿŸ⁄€‹›ﬁﬂ‡·‚„‰ÂÊÁËÈÍÎÏÌÓÔÒÚÛÙıˆ˜¯˘˙˚¸˝˛ˇ")


def _looks_spanish(s: str) -> bool:
    return any(c in _SPANISH for c in s) and not any(c in _JUNK - _SPANISH for c in s)


def fold(s: str) -> str:
    """Lowercase, no accents, punctuation to single spaces."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.casefold().replace("ß", "ss")
    return _NON_ALNUM.sub(" ", s).strip()


def fold_all(s: str) -> str:
    """Every repaired reading of `s`, folded and joined, for a search index."""
    seen: list[str] = []
    for v in variants(s):
        f = fold(v)
        if f and f not in seen:
            seen.append(f)
    return " | ".join(seen)


def query_patterns(q: str) -> list[list[re.Pattern[str]]]:
    """One list of token patterns per reading of the query.

    A song matches a reading when every token of that reading is found as the start of a word
    in its index. A character that folds to nothing (a stray "£" in a pasted name that no
    repair explains) becomes a one-character wildcard.
    """
    readings: list[list[re.Pattern[str]]] = []
    seen: set[tuple[str, ...]] = set()
    for v in variants(q):
        out = []
        for ch in v:
            f = fold(ch).replace(" ", "")
            if f:
                out.append(re.escape(f))
            elif unicodedata.category(ch).startswith("S"):
                out.append(".?")
            else:  # spaces and punctuation split words, as in `fold`
                out.append(" ")
        tokens = [t for t in "".join(out).split() if t.replace(".?", "")]
        key = tuple(tokens)
        if tokens and key not in seen:
            seen.add(key)
            readings.append([re.compile(r"(?:^|\s)" + t) for t in tokens])
    return readings


def slug(s: str) -> str:
    return fold(s).replace(" ", "-")
