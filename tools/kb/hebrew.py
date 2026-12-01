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
# Latin letters include the accented ones (Latin-1 and Latin Extended-A/B: å, ø, ñ, é, ł …) so a Spanish or
# Nordic word stays one token.
_TOKEN = re.compile("[א-ת]+|[a-zß-öø-ÿĀ-ɏ]+|[0-9]+")
_HEBREW = re.compile("[א-ת]")
# A sentence ends at punctuation before whitespace, or at punctuation after a letter followed by a glued
# footnote marker after a Hebrew word, a gershayim abbreviation ('בחו"ל.34') or closing bracket/quote
# ("החליבה.10 לאור"); "3.5 ליטר", "א.1" do not.
# A footnote marker glued to sentence punctuation: "החליבה.10". The punctuation must follow a Hebrew word of two
# letters or more, a gershayim abbreviation ('בחו"ל.34'), or a closing bracket or quote, so "א.1" (numbering),
# "v.2" and "3.5" are not markers. Shared with the verbatim check.
MARKER = r"(?:(?<=[א-ת][א-ת])|(?<=[א-ת][\"״][א-ת])|(?<=[)\]\"'”’]))[.?!:][0-9]+"
_SENTENCE = re.compile(r".+?(?:[.?!:](?=\s|$)|" + MARKER + r"(?=\s|$)|$)")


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
