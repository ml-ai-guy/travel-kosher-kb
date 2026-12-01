"""Rewrite the `## Broader ruling` section of every Ruling and FishSpecies entry from the two graphs.

For ruling c-t the section links the nearest broader rulings: among the rulings that would govern c in t
were c-t absent, those no other one beats (see `graph.broader_rulings`). A FishSpecies entry is looked up as
fish in global. No section is written when there is nothing broader.
"""

import os
import re
import sys
from pathlib import Path

from kb.entries import load_bundle
from kb.graph import FISH, Graph, broader_rulings, split_ruling

HEADING = "## Broader ruling"
_FRONT = re.compile(r"\A(---\n.*?\n---[ \t]*\n)(.*)\Z", re.S)
_FOOTDEF = re.compile(r"^\[\^[^\]]+\]:")


def _strip(lines: list[str]) -> list[str]:
    while lines and not lines[0].strip():
        lines = lines[1:]
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    return lines


def rewrite(text: str, links: list[str]) -> str:
    """Return text with its Broader ruling section replaced by `links` (removed when empty)."""
    m = _FRONT.match(text)
    if not m:
        raise ValueError("no YAML frontmatter")
    head, body = m.groups()
    lines = body.split("\n")
    starts = [i for i, l in enumerate(lines) if l.startswith("## ")]
    if not starts and not links:
        return text
    first = starts[0] if starts else len(lines)
    # Footnote definitions at the end of the file stay at the end.
    tail_at = len(lines)
    for i in range(len(lines) - 1, first - 1, -1):
        if _FOOTDEF.match(lines[i]) or not lines[i].strip():
            tail_at = i
        else:
            break
    tail = _strip(lines[tail_at:])
    preamble = _strip(lines[:first])
    sections: list[tuple[str, list[str]]] = []
    for n, s in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else tail_at
        sections.append((lines[s], _strip(lines[s + 1:end])))
    sections = [x for x in sections if x[0].rstrip() != HEADING]
    if links:
        at = next((n + 1 for n, (h, _) in enumerate(sections) if h.rstrip() == "## Applies to"), len(sections))
        sections.insert(at, (HEADING, list(links)))
    blocks = ["\n".join(preamble)] if preamble else []
    blocks += [h + ("\n\n" + "\n".join(c) if c else "") for h, c in sections]
    if tail:
        blocks.append("\n".join(tail))
    return head + "\n\n".join(blocks) + "\n"


def link_all(bundle) -> int:
    """Rewrite every Ruling and FishSpecies file under bundle; return how many files changed."""
    bundle = Path(bundle)
    entries = load_bundle(bundle)
    cat_graph = Graph.from_entries(entries, "Category", "Broader category")
    terr_graph = Graph.from_entries(entries, "Territory", "Broader territory")
    cats, terrs = cat_graph.nodes, terr_graph.nodes
    rulings = {e.path.stem: e for e in entries if e.meta.get("type") == "Ruling"}
    split_map = {s: split_ruling(s, cats, terrs) for s in rulings}
    changed = 0
    for e in entries:
        kind = e.meta.get("type")
        if kind == "Ruling":
            c, t = split_map[e.path.stem]
        elif kind == "FishSpecies" and FISH[0] in cats and FISH[1] in terrs:
            c, t = FISH
        else:
            continue
        stems = broader_rulings(e.path.stem, c, t, split_map, cat_graph, terr_graph)
        links = []
        for s in stems:
            rel = Path(os.path.relpath(rulings[s].path, e.path.parent)).as_posix()
            links.append(f"- [{rulings[s].meta.get('title', s)}]({rel})")
        old = e.path.read_text(encoding="utf-8")
        new = rewrite(old, links)
        if new != old:
            e.path.write_text(new, encoding="utf-8")
            changed += 1
    return changed


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0] if argv else ".")
    print(f"link-rulings: {link_all(root / 'bundle')} file(s) rewritten")
    return 0


if __name__ == "__main__":
    sys.exit(main())
