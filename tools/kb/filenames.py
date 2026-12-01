"""Write eval/filenames.md: every Markdown file under bundle/, by folder, with title and per-type counts.

Usage: python -m kb.filenames <repo-root>
"""

import re
import sys
from collections import Counter
from pathlib import Path

from kb.entries import is_hidden, load_entry

_H1 = re.compile(r"^# (.+?)\s*$", re.M)


def _describe(path: Path) -> tuple[str, str]:
    """(type, title) of one file; index.md files have no frontmatter, so type is 'index'."""
    if path.name == "index.md":
        m = _H1.search(path.read_text(encoding="utf-8"))
        return "index", m.group(1) if m else ""
    e = load_entry(path)
    return str(e.meta.get("type", "")), str(e.meta.get("title", ""))


def render(bundle) -> str:
    bundle = Path(bundle)
    folders: dict[str, list[tuple[str, str]]] = {}
    types: Counter = Counter()
    for p in sorted(bundle.rglob("*.md")):
        if is_hidden(p, bundle):
            continue
        kind, title = _describe(p)
        rel = p.parent.relative_to(bundle).as_posix()
        folders.setdefault("(root)" if rel == "." else rel, []).append((p.name, title))
        types[kind] += 1
    total = sum(types.values())
    out = ["# Bundle filenames", "", f"Total files: {total}", "", "| Type | Count |", "| --- | --- |"]
    out += [f"| {k} | {n} |" for k, n in sorted(types.items())]
    for folder in sorted(folders):
        out += ["", f"## {folder}", ""]
        out += [f"- `{name}` — {title}" for name, title in sorted(folders[folder])]
    return "\n".join(out) + "\n"


def main(root: str) -> None:
    root_path = Path(root)
    (root_path / "eval").mkdir(exist_ok=True)
    (root_path / "eval" / "filenames.md").write_text(render(root_path / "bundle"), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "..")
