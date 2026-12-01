"""Hebrew text normalisation helpers shared by the bundle checks."""

import re
import unicodedata

MAQAF = "־"
_MARKS = re.compile("[֑-ֽֿ-ׇ]")  # niqqud + cantillation, minus maqaf
_PUNCT = str.maketrans(
    {
        "״": '"',
        "׳": "'",
        MAQAF: "-",
        "“": '"',
        "”": '"',
        "„": '"',
        "‘": "'",
        "’": "'",
        "‚": "'",
    }
)
_TOKEN = re.compile("[א-ת]+|[a-z]+|[0-9]+")
_HEBREW = re.compile("[א-ת]")
# A sentence ends at punctuation before whitespace, or at punctuation after a letter followed by a glued
# footnote marker after a Hebrew word, a gershayim abbreviation ('בחו"ל.34') or closing bracket/quote
# ("החליבה.10 לאור"); "3.5 ליטר", "א.1" do not.
_SENTENCE = re.compile(r".+?(?:[.?!:](?=\s|$)|(?:(?<=[א-ת][א-ת])|(?<=[א-ת][\"״][א-ת])|(?<=[)\]\"'”’]))[.?!:][0-9]+(?=\s|$)|$)")


def _clean(text: str) -> str:
    """NFKC, strip marks, unify punctuation; whitespace is left untouched."""
    text = unicodedata.normalize("NFKC", text)
    return _MARKS.sub("", text).translate(_PUNCT)


def tokens(text: str) -> list[str]:
    """Runs of Hebrew letters, lower-cased Latin letters, or digits."""
    text = unicodedata.normalize("NFKC", text)
    text = _MARKS.sub("", text).lower()
    return _TOKEN.findall(text)


def normalise(text: str) -> str:
    return " ".join(_clean(text).split())


def sentences(text: str) -> list[str]:
    out = []
    for line in _clean(text).splitlines():
        line = " ".join(line.split())
        for m in _SENTENCE.finditer(line):
            piece = m.group().strip()
            if _HEBREW.search(piece):
                out.append(piece)
    return out
