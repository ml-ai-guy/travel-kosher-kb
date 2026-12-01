from pathlib import Path

import pytest

from kb.entries import entry_id, load_bundle, load_entry


def test_entry_id():
    assert entry_id(Path("rulings/milk-south-africa.md")) == "MILK_SOUTH_AFRICA"


def test_sections_and_links(tmp_bundle):
    e = load_entry(tmp_bundle / "rulings/milk-eu.md")
    assert e.id == "MILK_EU"
    assert e.meta["type"] == "Ruling"
    assert e.sections[""].startswith("Summary.")
    assert e.sections["Ruling"].startswith("כל מוצרי חלב")
    assert [p.name for p in e.links["Broader ruling"]] == ["milk-global.md", "eu.md"]
    assert e.links["Broader ruling"][1] == tmp_bundle / "territories/eu.md"


def test_load_bundle_skips_index(tmp_bundle):
    assert [e.path.name for e in load_bundle(tmp_bundle)] == ["milk-eu.md"]


def test_bad_frontmatter_names_path(tmp_path):
    (tmp_path / "bad.md").write_text("---\nkey: [unclosed\n---\nbody\n", encoding="utf-8")
    with pytest.raises(ValueError, match="bad.md"):
        load_bundle(tmp_path)


def test_missing_frontmatter_names_path(tmp_path):
    (tmp_path / "nofm.md").write_text("just text\n", encoding="utf-8")
    with pytest.raises(ValueError, match="nofm.md"):
        load_bundle(tmp_path)
