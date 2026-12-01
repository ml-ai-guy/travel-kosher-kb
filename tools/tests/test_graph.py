import shutil

import pytest

from conftest import write_ruling
from kb.entries import load_bundle
from kb.link_rulings import link_all
from kb.graph import CycleError, Graph, check_graph, governing, main, split_ruling


@pytest.fixture
def graphs(fixture_bundle):
    entries = load_bundle(fixture_bundle)
    return (
        Graph.from_entries(entries, "Category", "Broader category"),
        Graph.from_entries(entries, "Territory", "Broader territory"),
    )


def test_most_specific_territory_wins(graphs):
    C, T = graphs
    assert governing("milk", "portugal", {"milk-eu", "milk-global"}, C, T) == (["milk-eu"], ["milk-global"])


def test_shortest_distance_and_no_duplicates(graphs):
    C, T = graphs
    assert T.ancestors("estonia")["europe"] == 2
    gov, broader = governing("milk", "estonia", {"milk-europe"}, C, T)
    assert gov == ["milk-europe"] and broader == []


def test_equal_distance_groups_tie(graphs):
    C, T = graphs
    gov, _ = governing("milk", "estonia", {"milk-eu", "milk-former-ussr-europe"}, C, T)
    assert gov == ["milk-eu", "milk-former-ussr-europe"]


def test_cross_graph_tie(graphs):
    C, T = graphs
    gov, _ = governing("milk", "portugal", {"milk-eu", "dairy-portugal"}, C, T)
    assert gov == ["dairy-portugal", "milk-eu"]


def test_exception_overrides_group(graphs):
    C, T = graphs
    gov, broader = governing("milk", "south-africa", {"milk-africa", "milk-south-africa"}, C, T)
    assert (gov, broader) == (["milk-south-africa"], ["milk-africa"])


def test_broader_ordered_by_distance_then_stem(graphs):
    C, T = graphs
    _, broader = governing("milk", "portugal", {"milk-global", "dairy-eu", "milk-europe", "milk-eu"}, C, T)
    assert broader == ["dairy-eu", "milk-europe", "milk-global"]


def test_unrelated_rulings_ignored(graphs):
    C, T = graphs
    assert governing("milk", "portugal", {"milk-africa"}, C, T) == ([], [])


def test_no_ruling_means_empty(graphs):
    C, T = graphs
    assert governing("milk", "portugal", set(), C, T) == ([], [])


def test_hyphenated_names_split():
    assert split_ruling("milk-south-africa", {"milk"}, {"south-africa", "africa"}) == ("milk", "south-africa")


def test_ambiguous_split_is_an_error():
    with pytest.raises(ValueError):
        split_ruling("a-b-c", {"a", "a-b"}, {"b-c", "c"})


def test_unsplittable_is_an_error():
    with pytest.raises(ValueError):
        split_ruling("milk-mars", {"milk"}, {"portugal"})


def test_cycle_raises(fixture_bundle_with_cycle):
    entries = load_bundle(fixture_bundle_with_cycle)
    T = Graph.from_entries(entries, "Territory", "Broader territory")
    with pytest.raises(CycleError):
        T.ancestors("africa")


def test_clean_bundle_has_no_errors_or_ties(fixture_bundle):
    write_ruling(fixture_bundle, "milk-eu", "milk", "eu")
    write_ruling(fixture_bundle, "milk-global", "milk", "global")
    link_all(fixture_bundle)
    assert check_graph(fixture_bundle) == ([], [])


def test_check_reports_ties_over_leaf_countries(fixture_bundle):
    write_ruling(fixture_bundle, "milk-eu", "milk", "eu")
    write_ruling(fixture_bundle, "milk-former-ussr-europe", "milk", "former-ussr-europe")
    errors, ties = check_graph(fixture_bundle)
    assert errors == []
    assert ties == [("milk", "estonia", ["milk-eu", "milk-former-ussr-europe"])]


def test_duplicate_id_across_folders_fails(fixture_bundle):
    (fixture_bundle / "products").mkdir()
    shutil.copy(fixture_bundle / "territories/portugal.md", fixture_bundle / "products/portugal.md")
    assert any("PORTUGAL" in e for e in check_graph(fixture_bundle)[0])


def test_repeated_index_files_are_not_duplicates(fixture_bundle):
    for folder in ("territories", "categories"):
        (fixture_bundle / folder / "index.md").write_text("# index\n", encoding="utf-8")
    assert check_graph(fixture_bundle)[0] == []


def test_cycle_fails(fixture_bundle_with_cycle):
    errors = check_graph(fixture_bundle_with_cycle)[0]
    assert any("cycle" in e.lower() and "global.md" in e for e in errors)


def test_unsplittable_ruling_name_fails(fixture_bundle):
    write_ruling(fixture_bundle, "milk-mars", "milk", "eu")
    assert any("milk-mars.md" in e for e in check_graph(fixture_bundle)[0])


def test_unresolved_broader_link_fails(fixture_bundle):
    _p = fixture_bundle / "territories/portugal.md"
    _p.write_text(_p.read_text().replace("eu.md", "nowhere.md"), encoding="utf-8")
    errors = check_graph(fixture_bundle)[0]
    assert any("portugal.md" in e and "nowhere.md" in e for e in errors)


def test_unresolved_applies_to_fails(fixture_bundle):
    write_ruling(fixture_bundle, "milk-eu", "milk", "eu", ["../categories/milk.md", "../territories/gone.md"])
    assert any("milk-eu.md" in e for e in check_graph(fixture_bundle)[0])


def test_applies_to_must_match_name(fixture_bundle):
    write_ruling(fixture_bundle, "milk-eu", "milk", "eu", ["../categories/milk.md", "../territories/portugal.md"])
    assert any("milk-eu.md" in e and "Applies to" in e for e in check_graph(fixture_bundle)[0])


def test_broader_link_to_wrong_type_fails(fixture_bundle):
    _p = fixture_bundle / "territories/portugal.md"
    _p.write_text(_p.read_text().replace("territories/eu.md", "categories/milk.md"), encoding="utf-8")
    assert any("portugal.md" in e and "Territory" in e for e in check_graph(fixture_bundle)[0])


def test_main_writes_ties_file(fixture_bundle, tmp_path_factory):
    write_ruling(fixture_bundle, "milk-eu", "milk", "eu")
    write_ruling(fixture_bundle, "milk-former-ussr-europe", "milk", "former-ussr-europe")
    root = tmp_path_factory.mktemp("repo")
    shutil.copytree(fixture_bundle, root / "bundle")
    assert main([str(root)]) == 0
    text = (root / "eval" / "ties.md").read_text(encoding="utf-8")
    assert "- milk · estonia: milk-eu, milk-former-ussr-europe" in text


def test_main_says_no_ties(fixture_bundle, tmp_path_factory):
    root = tmp_path_factory.mktemp("repo")
    shutil.copytree(fixture_bundle, root / "bundle")
    assert main([str(root)]) == 0
    assert "No ties." in (root / "eval" / "ties.md").read_text(encoding="utf-8")


def test_filenames_must_be_lowercase_stems(fixture_bundle):
    (fixture_bundle / "territories" / "Bad_Name.md").write_text("---\ntype: Note\n---\nx\n", encoding="utf-8")
    (fixture_bundle / "territories" / "notes.txt").write_text("x\n", encoding="utf-8")
    errors, _ = check_graph(fixture_bundle)
    bad = [m for m in errors if "file name" in m]
    assert len(bad) == 2 and any("Bad_Name.md" in m for m in bad) and any("notes.txt" in m for m in bad)


def test_hidden_files_are_not_checked(fixture_bundle):
    (fixture_bundle / "territories" / ".DS_Store").write_bytes(b"\x00\x00\x00\x01Bud1")
    errors, _ = check_graph(fixture_bundle)
    assert not [m for m in errors if "file name" in m]


def test_marker_pattern_is_defined_once():
    from kb import hebrew, verbatim
    assert hebrew.MARKER in verbatim._MARKER_END.pattern and hebrew.MARKER in hebrew._SENTENCE.pattern
