import filecmp
import pathlib

import pycountry
import pytest

from kb.entries import load_bundle
from kb.gen_graph import RESERVED_PREFIXES, build, country_stems, write_bundle
from kb.graph import _splits, check_graph, split_ruling

ROOT = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def bundle():
    return load_bundle(ROOT / "bundle")


@pytest.fixture(scope="module")
def bundle_by_stem(bundle):
    return {e.path.stem: e for e in bundle}


@pytest.fixture(scope="module")
def graph():
    return build(ROOT / "tools" / "data")


def test_every_iso_country_has_an_entry(bundle):
    assert len(list(pycountry.countries)) == len([e for e in bundle if "country" in e.meta["tags"]])


def test_portugal(bundle_by_stem):
    e = bundle_by_stem["portugal"]
    assert e.meta["type"] == "Territory" and "iso-pt" in e.meta["tags"] and "פורטוגל" in e.body
    assert "eu.md" in {p.name for p in e.links["Broader territory"]}


def test_turkey_is_not_in_arab_countries(bundle_by_stem):
    assert "arab-countries.md" not in {p.name for p in bundle_by_stem["turkey"].links["Broader territory"]}


def test_cheese_is_under_dairy(bundle_by_stem):
    assert [p.name for p in bundle_by_stem["cheese"].links["Broader category"]] == ["dairy.md"]


def test_graph_is_clean():
    assert check_graph(ROOT / "bundle")[0] == []


def test_stem_overrides():
    stems = country_stems(ROOT / "tools" / "data")
    assert stems["TR"] == "turkey" and stems["KR"] == "south-korea" and stems["KP"] == "north-korea"
    assert stems["GB"] == "united-kingdom" and stems["US"] == "united-states" and stems["CZ"] == "czechia"
    assert stems["CI"] == "cote-d-ivoire" and stems["ZA"] == "south-africa" and stems["VA"] == "vatican-city"


def test_no_country_stem_from_a_comma_or_parenthesis_name():
    overrides = (ROOT / "tools/data/country-stems.tsv").read_text(encoding="utf-8")
    overridden = {line.split("\t")[0] for line in overrides.splitlines()[1:]}
    for c in pycountry.countries:
        name = getattr(c, "common_name", None) or c.name
        if any(ch in c.name + name for ch in ",()"):
            assert c.alpha_2 in overridden, c.alpha_2


def test_stems_are_plain_and_unique(graph):
    stems = list(graph.territories) + list(graph.categories)
    assert len(stems) == len(set(stems))
    for s in stems:
        assert s == s.lower() and "--" not in s and not s.startswith("-") and not s.endswith("-")
        assert all(ch.isascii() and (ch.isalnum() or ch == "-") for ch in s), s
        assert not s.startswith(RESERVED_PREFIXES), s
    existing = {p.stem for p in (ROOT / "bundle").rglob("*.md")
                if p.name != "index.md" and p.parent.name not in ("territories", "categories")}
    assert not existing & set(stems)


def test_every_ruling_name_splits_one_way(graph):
    cats, terrs = set(graph.categories), set(graph.territories)
    for c in cats:
        for t in terrs:
            assert split_ruling(f"{c}-{t}", cats, terrs) == (c, t)
    # No territory or category name could itself be read as a ruling name.
    for s in cats | terrs:
        assert _splits(s, cats, terrs) == [], s


def test_every_country_reaches_exactly_one_continent(graph):
    continents = set(graph.continents)
    for alpha2, stem in graph.countries.items():
        seen, todo = set(), [stem]
        while todo:
            n = todo.pop()
            for p in graph.territories[n].parents:
                if p not in seen:
                    seen.add(p)
                    todo.append(p)
        assert len(seen & continents) == (alpha2 not in ("AQ", "IL")), (alpha2, seen & continents)
        assert ("global" in seen) == (alpha2 != "IL"), alpha2


def test_country_links_are_not_redundant(graph):
    """A country links only to its most specific containers: no parent is an ancestor of another."""
    def ancestors(n):
        out, todo = set(), list(graph.territories[n].parents)
        while todo:
            p = todo.pop()
            if p not in out:
                out.add(p)
                todo.extend(graph.territories[p].parents)
        return out

    for stem in graph.countries.values():
        parents = graph.territories[stem].parents
        for p in parents:
            assert p not in set().union(*(ancestors(q) for q in parents if q != p)), (stem, p)


def test_group_membership_follows_the_guide(bundle_by_stem):
    def parents(stem):
        return {p.stem for p in bundle_by_stem[stem].links["Broader territory"]}

    assert parents("estonia") == {"eu", "former-ussr-europe"}
    assert parents("south-africa") == {"africa"}
    assert "arab-countries" in parents("egypt") and "africa" in parents("egypt")
    assert parents("china") == {"far-east"}
    assert parents("brazil") == {"central-and-south-america", "latin-america", "south-america"}
    assert parents("guyana") == {"central-and-south-america", "south-america"}
    assert parents("haiti") == {"north-america"}
    assert parents("mexico") == {"latin-america", "north-america"}
    assert parents("former-ussr-europe") == {"eastern-europe"}
    assert parents("eu") == {"europe"} and parents("europe") == {"global"}
    assert "Broader territory" not in bundle_by_stem["global"].links


def test_generated_files_are_up_to_date(tmp_path):
    write_bundle(ROOT / "tools" / "data", tmp_path, ROOT / "source" / "kashrut-abroad-2024.pdf")
    for folder in ("territories", "categories"):
        got = sorted(p.name for p in (tmp_path / folder).iterdir())
        want = sorted(p.name for p in (ROOT / "bundle" / folder).iterdir())
        assert got == want
        _, mismatch, errors = filecmp.cmpfiles(tmp_path / folder, ROOT / "bundle" / folder, got, shallow=False)
        assert mismatch == [] and errors == []


def test_layout_of_a_country(bundle_by_stem):
    e = bundle_by_stem["portugal"]
    assert e.meta["tags"] == ["territory", "country", "iso-pt"] and e.meta["status"] == "draft"
    assert e.meta["generated"] == {"by": "agent:travel-kosher-converter/1 (gen-graph)", "at": "2026-11-30"}
    assert e.meta["sources"][0]["id"] == "iso-3166"
    assert "Also known as:" in e.body


def test_layout_of_a_category(bundle_by_stem):
    e = bundle_by_stem["milk"]
    assert e.meta["type"] == "Category" and e.meta["tags"] == ["category"]
    src = e.meta["sources"][0]
    assert src["id"] == "guide-2024" and src["title"] == "כשרות בחו״ל, 2024 edition, page 11"
    assert src["resource"].startswith("urn:sha256:")
    assert "Broader category" not in bundle_by_stem["dairy"].links


def test_latin_america_is_spanish_and_portuguese_speaking_only(bundle):
    from kb.graph import Graph, governing
    C = Graph.from_entries(bundle, "Category", "Broader category")
    T = Graph.from_entries(bundle, "Territory", "Broader territory")
    rulings = {"beer-latin-america", "milk-central-and-south-america"}
    for country in ("guyana", "suriname", "belize", "falkland-islands", "french-guiana", "haiti", "martinique"):
        assert governing("beer", country, rulings, C, T) == ([], []), country
    for country in ("brazil", "mexico", "cuba", "panama"):
        assert governing("beer", country, rulings, C, T)[0] == ["beer-latin-america"], country


def test_country_names_are_clean(bundle_by_stem):
    def aka(stem):
        return bundle_by_stem[stem].body.split("Also known as: ")[1].splitlines()[0].split(", ")
    assert "Republic of" not in aka("south-korea") and "Province of China" not in aka("taiwan")
    assert "Also known as: הונג קונג, Hong Kong" in bundle_by_stem["hong-kong"].body
    assert "(" not in bundle_by_stem["hong-kong"].body.split("Also known as: ")[1].split(",")[0]


def test_group_aliases_name_the_same_set(bundle_by_stem):
    def aka(stem):
        return bundle_by_stem[stem].body.split("Also known as: ")[1].splitlines()[0]
    assert "former USSR" not in aka("former-ussr-europe") and "Baltic states" not in aka("former-ussr-europe")
    assert "Southeast Asia" not in aka("far-east") and "Caribbean" not in aka("north-america")


def test_eastern_europe_names_its_exception(bundle_by_stem):
    assert "excludes the states that belonged to the Soviet Union" in bundle_by_stem["eastern-europe"].body


def test_milk_aliases_in_destination_languages(bundle_by_stem):
    for word in ("latte", "leite", "mleko", "молоко"):
        assert word in bundle_by_stem["milk"].body
    for word in ("burro", "manteiga"):
        assert word in bundle_by_stem["butter"].body
    for word in ("formaggio", "queijo"):
        assert word in bundle_by_stem["cheese"].body


def test_flavoured_beer_sits_under_alcohol_and_points_to_beer(bundle_by_stem):
    fb, beer = bundle_by_stem["flavoured-beer"], bundle_by_stem["beer"]
    assert [p.stem for p in fb.links["Broader category"]] == ["alcohol"]
    assert [p.stem for p in fb.links["See also"]] == ["beer"]
    assert [p.stem for p in beer.links["See also"]] == ["flavoured-beer"]
    assert "For beer with additives or flavourings see Flavoured beer." in beer.sections[""]
    assert "Plain beer is covered under Beer." in fb.sections[""]


def test_no_flavoured_beer_ties():
    assert not [t for t in check_graph(ROOT / "bundle")[1] if t[0] in ("beer", "flavoured-beer")
                and any(s.startswith("flavoured-beer") for s in t[2])]


def test_israel_is_outside_the_territory_graph(bundle_by_stem, graph):
    """R25: the guide rules on travel abroad; no ruling, -global included, reaches Israel."""
    israel = bundle_by_stem["israel"]
    assert "Broader territory" not in israel.links and graph.territories["israel"].parents == []
    assert "does not rule on Israel" in israel.sections[""]
    assert "no ruling in this knowledge base applies" in israel.sections[""]
    glob = bundle_by_stem["global"]
    assert "outside Israel" in glob.meta["description"] and "outside Israel" in glob.sections[""]
    assert "applies everywhere" not in glob.body
    aka = glob.body.split("Also known as: ")[1].splitlines()[0]
    assert "abroad" in aka and "חו״ל" in aka
    for word in ("everywhere", "all countries", "בכל מקום בעולם", "worldwide"):
        assert word not in aka, word


def test_no_ruling_governs_in_israel(bundle):
    from kb.graph import Graph, governing
    C = Graph.from_entries(bundle, "Category", "Broader category")
    T = Graph.from_entries(bundle, "Territory", "Broader territory")
    rulings = {e.path.stem for e in bundle if e.meta.get("type") == "Ruling"}
    for category in sorted(C.nodes):
        assert governing(category, "israel", rulings, C, T) == ([], []), category
    for category in ("butter", "bread", "beer", "milk", "tea"):
        assert governing(category, "france", rulings, C, T)[0], category


def test_chai_outside_india_has_no_ruling(bundle, bundle_by_stem):
    """R26: chai sits under eating-out, not tea, so tea-global does not reach it."""
    from kb.graph import Graph, governing
    C = Graph.from_entries(bundle, "Category", "Broader category")
    T = Graph.from_entries(bundle, "Territory", "Broader territory")
    rulings = {e.path.stem for e in bundle if e.meta.get("type") == "Ruling"}
    assert governing("chai", "france", rulings, C, T) == ([], [])
    assert governing("chai", "india", rulings, C, T)[0] == ["chai-india"]
    chai = bundle_by_stem["chai"]
    assert [p.stem for p in chai.links["Broader category"]] == ["eating-out"]
    assert [p.stem for p in chai.links["See also"]] == ["tea"]


def _write(tmp_path):
    write_bundle(ROOT / "tools" / "data", tmp_path, ROOT / "source" / "kashrut-abroad-2024.pdf")


def test_gen_graph_marks_its_files_and_removes_its_leftovers(tmp_path):
    from kb.entries import generated_by
    from kb.gen_graph import GEN_BY
    _write(tmp_path)
    assert generated_by(tmp_path / "categories" / "tea.md") == GEN_BY
    stale = tmp_path / "categories" / "dropped-category.md"
    stale.write_text((tmp_path / "categories" / "tea.md").read_text(encoding="utf-8"), encoding="utf-8")
    _write(tmp_path)
    assert not stale.exists()


def test_gen_graph_refuses_to_overwrite_a_hand_written_file(tmp_path):
    from kb.gen_graph import GEN_BY
    _write(tmp_path)
    tea = tmp_path / "categories" / "tea.md"
    tea.write_text(tea.read_text(encoding="utf-8").replace(GEN_BY, "agent:travel-kosher-converter/1"), encoding="utf-8")
    hand = tmp_path / "categories" / "hand-written.md"
    hand.write_text(tea.read_text(encoding="utf-8"), encoding="utf-8")
    with pytest.raises(ValueError, match="refusing to overwrite"):
        _write(tmp_path)
    assert hand.exists()
