from conftest import _write_node, write_ruling
from kb.entries import load_entry
from kb.graph import check_graph
from kb.link_rulings import link_all, rewrite


def _links(root, stem, folder="rulings"):
    return [p.stem for p in load_entry(root / folder / f"{stem}.md").links.get("Broader ruling", [])]


def _four(root):
    for stem, c, t in (("milk-portugal", "milk", "portugal"), ("milk-eu", "milk", "eu"),
                       ("milk-global", "milk", "global"), ("dairy-portugal", "dairy", "portugal")):
        write_ruling(root, stem, c, t)


def test_nearest_broader_on_both_graphs(fixture_bundle):
    _four(fixture_bundle)
    link_all(fixture_bundle)
    assert _links(fixture_bundle, "milk-portugal") == ["dairy-portugal", "milk-eu"]
    assert _links(fixture_bundle, "milk-eu") == ["milk-global"]
    assert _links(fixture_bundle, "dairy-portugal") == []
    assert "## Broader ruling" not in (fixture_bundle / "rulings/milk-global.md").read_text()


def test_link_text_is_target_title_and_check_passes(fixture_bundle):
    _four(fixture_bundle)
    link_all(fixture_bundle)
    assert "- [milk-global](milk-global.md)" in (fixture_bundle / "rulings/milk-eu.md").read_text()
    assert check_graph(fixture_bundle)[0] == []


def test_rewrite_replaces_stale_section_and_is_idempotent(fixture_bundle):
    _four(fixture_bundle)
    p = fixture_bundle / "rulings/milk-eu.md"
    p.write_text(p.read_text() + "\n## Broader ruling\n\n- [old](milk-portugal.md)\n\n## Background\n\nx\n")
    link_all(fixture_bundle)
    once = p.read_text()
    link_all(fixture_bundle)
    assert p.read_text() == once
    assert _links(fixture_bundle, "milk-eu") == ["milk-global"]
    assert "## Background\n\nx" in once


def test_section_goes_after_applies_to_and_before_footnote_definition():
    text = ("---\ntype: Ruling\n---\nS.\n\n## Ruling\n\nא[^g]\n\n## Applies to\n\n- [a](a.md)\n\n"
            "## Background\n\n- [b](b.md)\n\n[^g]: ref.\n")
    out = rewrite(text, ["- [x](x.md)"])
    assert out.index("## Applies to") < out.index("## Broader ruling") < out.index("## Background")
    assert out.rstrip().endswith("[^g]: ref.")
    assert rewrite(out, []) == text


def test_fish_species_links_fish_global(fixture_bundle):
    _write_node(fixture_bundle, "categories", "fish", "Category", "Broader category", [])
    p = fixture_bundle / "fish" / "fish-tuna.md"
    p.parent.mkdir()
    p.write_text("---\ntype: FishSpecies\ntitle: Tuna\n---\nS.\n\n## Applies to\n\n- [Fish](../categories/fish.md)\n")
    link_all(fixture_bundle)
    assert "Broader ruling" not in p.read_text()
    write_ruling(fixture_bundle, "fish-global", "fish", "global")
    link_all(fixture_bundle)
    assert _links(fixture_bundle, "fish-tuna", "fish") == ["fish-global"]


def test_check_flags_stale_broader_ruling(fixture_bundle):
    _four(fixture_bundle)
    errors = check_graph(fixture_bundle)[0]
    assert any("milk-eu.md" in e and "Broader ruling" in e for e in errors)
    link_all(fixture_bundle)
    p = fixture_bundle / "rulings/milk-portugal.md"
    p.write_text(p.read_text().replace("(milk-eu.md)", "(milk-global.md)"))
    assert any("milk-portugal.md" in e and "Broader ruling" in e for e in check_graph(fixture_bundle)[0])


def test_kosher_symbol_needs_a_known_ruling_state(fixture_bundle):
    symbol = fixture_bundle / "symbols/symbol-x.md"
    symbol.parent.mkdir()
    text = "---\ntype: KosherSymbol\ntitle: X\nruling_state: {}\n---\nSummary.\n"
    symbol.write_text(text.format("relied-on"), encoding="utf-8")
    assert check_graph(fixture_bundle)[0] == []
    symbol.write_text(text.format("relied_on"), encoding="utf-8")
    assert "ruling_state must be one of" in check_graph(fixture_bundle)[0][0]
