"""Verbatim check: Hebrew copied from the guide into entries must appear in the reference unchanged."""

import pathlib
import re
import sys

from kb.entries import Entry, load_bundle
from kb.extract import read_pages
from kb.hebrew import normalise, sentences

GUIDE = "guide-2024"
# entry type -> section holding text copied from the guide
CHECKED = {"Ruling": "Ruling", "FishSpecies": "Ruling", "GuideSection": "Text"}
_FOOTNOTE_REF = re.compile(r"\[\^[^\]]+\]")


def _source_ids(entry: Entry) -> list[str]:
    return [s.get("id") for s in entry.meta.get("sources") or [] if isinstance(s, dict)]


def _checked_text(entry: Entry, text: str) -> str:
    """Drop definition lines for the entry's own sources, then every inline footnote reference."""
    ids = _source_ids(entry)
    defs = tuple(f"[^{i}]:" for i in ids)
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(defs))
    return _FOOTNOTE_REF.sub("", text)


def _verify(entries, ref_pages):
    ref = normalise(" ".join(ref_pages[n] for n in sorted(ref_pages)))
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
        found = sentences(text)
        if not found:
            errors.append(f"{stem}: cites {GUIDE} but '## {section}' has no Hebrew sentence")
            continue
        used.append(normalise(text))
        errors += [f"{stem}: not in the guide: {s}" for s in found if normalise(s) not in ref]
    # Per page, so a sentence spanning a page break shows up as two pieces.
    unused = {
        n: [s for s in sentences(ref_pages[n]) if not any(normalise(s) in u for u in used)]
        for n in sorted(ref_pages)
    }
    return errors, unused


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
