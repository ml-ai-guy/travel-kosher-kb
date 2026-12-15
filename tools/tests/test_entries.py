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


def test_entry_id_collapses_every_non_alphanumeric_run():
    assert entry_id(Path("x/a.b--c_d.md")) == "A_B_C_D"


def test_one_generated_date_on_every_converter_entry():
    from kb.entries import GENERATED_AT, GENERATED_BY
    from kb import gen_graph, gen_tables
    assert GENERATED_AT == "2026-11-30"
    assert gen_graph.GENERATED == f'{{by: "{GENERATED_BY} (gen-graph)", at: "{GENERATED_AT}"}}'
    assert gen_tables.GEN_GENERATED == f'{{by: "{GENERATED_BY} (gen-tables)", at: "{GENERATED_AT}"}}'
    root = Path(__file__).resolve().parents[2] / "bundle"
    for e in load_bundle(root):
        # Entries written later, by a person or another agent, carry their own date.
        if (e.meta.get("generated") or {}).get("by", "").startswith(GENERATED_BY):
            assert e.meta["generated"]["at"] == GENERATED_AT, e.path


def test_frontmatter_pattern_is_shared():
    from kb import entries, link_rulings
    assert link_rulings.FRONTMATTER is entries.FRONTMATTER


def test_hand_written_rulings_tag_their_category():
    from kb.graph import Graph, split_ruling
    root = Path(__file__).resolve().parents[2] / "bundle"
    bundle = load_bundle(root)
    C = Graph.from_entries(bundle, "Category", "Broader category")
    T = Graph.from_entries(bundle, "Territory", "Broader territory")
    for e in bundle:
        if e.meta.get("type") == "Ruling":
            c, _ = split_ruling(e.path.stem, C.nodes, T.nodes)
            assert c in e.meta["tags"], e.path.name
