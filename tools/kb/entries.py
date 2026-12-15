"""Parse bundle entries: YAML frontmatter, `## ` sections and relative Markdown links."""

import os
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

# Groups: 1 the whole frontmatter block with its delimiters, 2 the YAML inside it, 3 the body.
FRONTMATTER = re.compile(r"\A(---\n(.*?)\n---[ \t]*(?:\n|\Z))(.*)\Z", re.S)
# The one `generated` mark of the converter: generators write it, hand-written entries carry it too.
GENERATED_BY = "agent:travel-kosher-converter/1"
GENERATED_AT = "2026-11-30"
# What a KosherSymbol entry may say in `ruling_state`; an answering agent reads the field.
RULING_STATES = ("pending", "relied-on", "relied-on-with-conditions", "not-relied-on")
_HEADING = re.compile(r"^## (.+?)\s*$")
_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")


@dataclass
class Entry:
    path: Path
    id: str
    meta: dict
    body: str
    sections: dict[str, str]
    links: dict[str, list[Path]]


def entry_id(path) -> str:
    """The platform's ID: the file stem upper-cased, every non-alphanumeric run collapsed to `_`."""
    return re.sub(r"[^A-Z0-9]+", "_", Path(path).stem.upper())


def _split_sections(body: str) -> dict[str, str]:
    chunks: dict[str, list[str]] = {"": []}
    current = ""
    for line in body.splitlines():
        m = _HEADING.match(line)
        if m:
            current = m.group(1)
            chunks.setdefault(current, [])
        else:
            chunks[current].append(line)
    return {name: "\n".join(lines).strip() for name, lines in chunks.items()}


def _links(path: Path, sections: dict[str, str]) -> dict[str, list[Path]]:
    out: dict[str, list[Path]] = {}
    for name, text in sections.items():
        found = []
        for target in _LINK.findall(text):
            target = target.split("#", 1)[0]
            if not target or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
                continue
            found.append(Path(os.path.normpath(path.parent / target)))
        if found:
            out[name] = found
    return out


def parse_entry(text: str, path) -> Entry:
    """Parse an entry's text; `path` names it in errors and resolves its relative links."""
    path = Path(path)
    m = FRONTMATTER.match(text)
    if not m:
        raise ValueError(f"{path}: no YAML frontmatter")
    try:
        meta = yaml.safe_load(m.group(2))
    except yaml.YAMLError as e:
        raise ValueError(f"{path}: unparseable frontmatter: {e}") from e
    if not isinstance(meta, dict):
        raise ValueError(f"{path}: frontmatter is not a mapping")
    body = m.group(3)
    sections = _split_sections(body)
    return Entry(path, entry_id(path), meta, body, sections, _links(path, sections))


def load_entry(path) -> Entry:
    return parse_entry(Path(path).read_text(encoding="utf-8"), path)


def generated_by(path) -> str | None:
    """The `generated.by` of an entry file, or None when it has none or cannot be read."""
    try:
        g = load_entry(path).meta.get("generated")
    except ValueError:
        return None
    return g.get("by") if isinstance(g, dict) else None


def is_hidden(path, root) -> bool:
    """True when the file or any folder between root and it starts with '.' (".DS_Store", "._x.md", ".obsidian/")."""
    return any(part.startswith(".") for part in Path(path).relative_to(root).parts)


def entry_files(root) -> list[Path]:
    """Every entry file under root, sorted: the Markdown files other than the folder indexes and hidden files."""
    root = Path(root)
    return [p for p in sorted(root.rglob("*.md")) if p.name != "index.md" and not is_hidden(p, root)]


def load_bundle(root) -> list[Entry]:
    return [load_entry(p) for p in entry_files(root)]
