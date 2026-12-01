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
