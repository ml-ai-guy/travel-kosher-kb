"""Verbatim check: Hebrew copied from the guide into entries must appear in the reference unchanged."""

import pathlib
import re
import sys

from kb.entries import Entry, load_bundle
from kb.extract import read_pages
from kb.hebrew import normalise, sentences, tokens

GUIDE = "guide-2024"
# entry type -> section holding text copied from the guide
CHECKED = {"Ruling": "Ruling", "FishSpecies": "Ruling", "GuideSection": "Text"}
_FOOTNOTE_REF = re.compile(r"\[\^[^\]]+\]")


_BULLET = re.compile(r"^\s*[-*•]\s+")
_HEBREW = re.compile("[א-ת]")
_END_PUNCT = ".?!:"
_CELL = " | "
# A row that starts or ends with an empty cell is written "| x | y" or "x | y |".
_LEAD, _TRAIL = "| ", " |"
# A footnote marker glued to sentence punctuation: "החליבה.10". The punctuation must follow a Hebrew word of two
# letters or more, a gershayim abbreviation ('בחו"ל.34'), or a closing bracket or quote, so "א.1" (numbering), "v.2" and "3.5" are not markers.
_MARKER_END = re.compile(r"(?:(?<=[א-ת][א-ת])|(?<=[א-ת][\"״][א-ת])|(?<=[)\]\"'”’]))[.?!:][0-9]+$")


def _source_ids(entry: Entry) -> list[str]:
    sources = entry.meta.get("sources")
    if not isinstance(sources, list):
        return []
    return [s.get("id") for s in sources if isinstance(s, dict)]


def _line(text: str) -> str:
    return normalise(_BULLET.sub("", text))


def _boundary_match(line: str, ref: str) -> bool:
    """line occurs in ref starting and ending at a sentence or table-cell boundary."""
    i = ref.find(line)
    while i != -1:
        j = i + len(line)
        starts = (i == 0 or ref[:i].endswith(_CELL) or ref[:i] == _LEAD
                  or (ref[i - 1] == " " and i > 1 and ref[i - 2] in _END_PUNCT)
                  or (ref[i - 1] == " " and _MARKER_END.search(ref[: i - 1]) is not None))
        ends = (j == len(ref) or ref[j:].startswith(_CELL) or ref[j:] == _TRAIL or ref[j - 1] in _END_PUNCT
                or (ref[j] == " " and _MARKER_END.search(line) is not None))
        if starts and ends:
            return True
        i = ref.find(line, i + 1)
    return False


def _cells(ref: str) -> list[str]:
    cells = ref.split(_CELL)
    if cells[0].startswith(_LEAD):
        cells[0] = cells[0][len(_LEAD):]
    if cells[-1].endswith(_TRAIL):
        cells[-1] = cells[-1][: -len(_TRAIL)]
    return cells


def _in_reference(line: str, ref_lines: list[str]) -> bool:
    if len(tokens(line)) < 3:
        # A short fragment must be a whole line or cell; only a punctuated one (or one ending in a footnote
        # marker, "להתיר.50") may be a whole sentence.
        if any(line == r or line in _cells(r) for r in ref_lines):
            return True
        if line[-1] not in _END_PUNCT and _MARKER_END.search(line) is None:
            return False
    return any(_boundary_match(line, r) for r in ref_lines)


def _checked_text(entry: Entry, text: str) -> str:
    """Drop definition lines for the entry's own sources, then every inline footnote reference."""
    ids = _source_ids(entry)
    defs = tuple(f"[^{i}]:" for i in ids)
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(defs))
    return _FOOTNOTE_REF.sub("", text)


def _verify(entries, ref_pages):
    ref_lines = [
        r
        for n in sorted(ref_pages)
        for r in (_line(l) for l in ref_pages[n].splitlines())
        if r
    ]
    errors: list[str] = []
    used: list[str] = []
    for e in entries:
        section = CHECKED.get(e.meta.get("type"))
        if section is None or GUIDE not in _source_ids(e):
            continue
        stem = e.path.stem
        if section not in e.sections:
            errors.append(f"{stem}: cites {GUIDE} but has no '## {section}' section")
            continue
        text = _checked_text(e, e.sections[section])
        if not sentences(text):
            errors.append(f"{stem}: cites {GUIDE} but '## {section}' has no Hebrew sentence")
            continue
        for raw in text.splitlines():
            line = _line(raw)
            if not line:
                continue
            # Every copied line counts as used (a Latin-only table cell too); only Hebrew lines are checked.
            used.append(line)
            if not _HEBREW.search(line):
                continue
            if not _in_reference(line, ref_lines):
                errors.append(f"{stem}: not in the guide: {line}")
    # Per page, so a sentence spanning a page break shows up as two pieces.
    unused = {n: _unused(ref_pages[n], used) for n in sorted(ref_pages)}
    return errors, unused


def _unused(page: str, used: list[str]) -> list[str]:
    """Reference sentences and table rows of one page that no checked line uses.

    Entries hold a table row one cell per line, so a pipe row is used when every non-empty cell matches a
    used line at cell or sentence boundaries (a cell of only '-' is empty); other lines are split into sentences, each used when it is
    contained in a used line.
    """
    out = []
    for raw in page.splitlines():
        line = normalise(raw)
        if "|" in line:
            if not _HEBREW.search(line):
                continue
            # A cell with no letter or digit ('-' for a missing fish name) is empty.
            cells = [c.strip() for c in line.split("|") if tokens(c)]
            if not all(any(_boundary_match(c, u) for u in used) for c in cells):
                out.append(line)
            continue
        out += [s for s in sentences(raw) if not any(normalise(s) in u for u in used)]
    return out


def check_verbatim(entries, ref_pages: dict[int, str]) -> tuple[list[str], list[str]]:
    """Return (errors, reference sentences no checked entry uses, in page order)."""
    errors, unused = _verify(entries, ref_pages)
    return errors, [s for n in unused for s in unused[n]]


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = pathlib.Path(argv[0] if argv else ".")
    pages = read_pages(root / "source" / "guide.txt")
    errors, unused = _verify(load_bundle(root / "bundle"), pages)
    lines = ["# Guide text not used by any entry", ""]
    for n, found in unused.items():
        if found:
            lines += [f"## Page {n}", "", *[f"- {s}" for s in found], ""]
    out = root / "eval" / "unused-guide-text.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    for m in errors:
        print(m)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
