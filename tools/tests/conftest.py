import pathlib

import pytest

from kb.extract import extract_raw, extract_tables, read_pages, read_tables

ROOT = pathlib.Path(__file__).resolve().parents[2]
PDF = ROOT / "source" / "kashrut-abroad-2024.pdf"


@pytest.fixture(scope="module")
def raw(tmp_path_factory):
    out = tmp_path_factory.mktemp("raw") / "guide.raw.txt"
    extract_raw(PDF, out)
    return read_pages(out)


@pytest.fixture(scope="module")
def tables(tmp_path_factory):
    out = tmp_path_factory.mktemp("tables")
    extract_tables(PDF, out)
    return read_tables(out)


ENTRY = """---
type: {type}
title: Milk in the EU
description: Milk rules.
tags: [milk]
status: draft
generated: 2026-11-30
sources:
  - id: {source_id}
    title: Guide
    resource: https://example.org/guide
---
Summary.

Also known as: none

## {section}

{ruling}

## Broader ruling

See [global](../rulings/milk-global.md) and [EU](../territories/eu.md).
"""


@pytest.fixture
def make_entry(tmp_path):
    from kb.entries import load_entry

    def make(ruling, source_id="guide-2024", type="Ruling", section=None, stem="milk-eu"):
        path = tmp_path / "rulings" / f"{stem}.md"
        path.parent.mkdir(exist_ok=True)
        section = section or {"GuideSection": "Text"}.get(type, "Ruling")
        path.write_text(
            ENTRY.format(type=type, source_id=source_id, section=section, ruling=ruling),
            encoding="utf-8",
        )
        return load_entry(path)

    return make


@pytest.fixture
def tmp_bundle(tmp_path, make_entry):
    make_entry("כל מוצרי חלב מותרים.")
    (tmp_path / "rulings" / "index.md").write_text("# index\n", encoding="utf-8")
    return tmp_path


TERRITORIES = {
    "global": [],
    "europe": ["global"],
    "eu": ["europe"],
    "east-europe": ["europe"],
    "former-ussr-europe": ["east-europe"],
    "estonia": ["eu", "former-ussr-europe"],
    "portugal": ["eu"],
    "africa": ["global"],
    "south-africa": ["africa"],
}
CATEGORIES = {"dairy": [], "milk": ["dairy"]}


def _write_node(root, folder, stem, type_, heading, parents):
    path = root / folder / f"{stem}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    links = "\n".join(f"- [{p}](../{folder}/{p}.md)" for p in parents) or "None."
    path.write_text(
        f"---\ntype: {type_}\ntitle: {stem}\n---\nSummary.\n\n## {heading}\n\n{links}\n",
        encoding="utf-8",
    )


def write_ruling(root, stem, category, territory, applies=None):
    path = root / "rulings" / f"{stem}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    applies = applies or [f"../categories/{category}.md", f"../territories/{territory}.md"]
    links = "\n".join(f"- [x]({a})" for a in applies)
    path.write_text(
        f"---\ntype: Ruling\ntitle: {stem}\n---\nSummary.\n\n## Applies to\n\n{links}\n",
        encoding="utf-8",
    )


@pytest.fixture
def fixture_bundle(tmp_path):
    for stem, parents in TERRITORIES.items():
        _write_node(tmp_path, "territories", stem, "Territory", "Broader territory", parents)
    for stem, parents in CATEGORIES.items():
        _write_node(tmp_path, "categories", stem, "Category", "Broader category", parents)
    return tmp_path


@pytest.fixture
def fixture_bundle_with_cycle(fixture_bundle):
    _write_node(fixture_bundle, "territories", "global", "Territory", "Broader territory", ["africa"])
    return fixture_bundle
