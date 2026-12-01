import filecmp
import pathlib
import shutil

import pytest

from kb.entries import load_bundle
from kb.graph import check_graph

ROOT = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def bundle():
    return load_bundle(ROOT / "bundle")


@pytest.fixture(scope="module")
def bundle_by_stem(bundle):
    return {e.path.stem: e for e in bundle}


def test_milk_eu(bundle_by_stem):
    e = bundle_by_stem["milk-eu"]
    assert "כל מוצרי חלב ניגר ועמיד ללא תוספות" in e.sections["Ruling"]
    assert {p.name for p in e.links["Applies to"]} == {"eu.md", "milk.md"}
    assert e.meta["status"] == "draft" and "verified" not in e.meta
    assert e.meta["sources"][0]["id"] == "guide-2024" and "page 11" in e.meta["sources"][0]["title"]
    assert e.meta["category"] == "milk" and e.meta["territory"] == "eu"


def test_bread_england_keeps_brands(bundle_by_stem):
    assert "Kingsmill" in bundle_by_stem["bread-united-kingdom"].sections["Ruling"]


def test_germany_and_austria_share_a_row(bundle_by_stem):
    assert bundle_by_stem["bread-germany"].sections["Ruling"] == bundle_by_stem["bread-austria"].sections["Ruling"]


def test_sixty_three_fish(bundle):
    assert len([e for e in bundle if e.meta["type"] == "FishSpecies"]) == 63


def test_fish_names_are_searchable(bundle_by_stem):
    body = bundle_by_stem["fish-sturgeon"].body
    assert "Sturgeon" in body and "Acipenser" in body and "חדקן" in body


def test_anchovy_wrapped_spanish_name_is_merged(bundle_by_stem):
    assert "anchoa europea o aladroque" in bundle_by_stem["fish-anchovy"].sections["Ruling"]


def test_fish_has_no_broader_ruling_until_fish_global_exists(bundle_by_stem):
    if "fish-global" not in bundle_by_stem:
        assert "Broader ruling" not in bundle_by_stem["fish-sturgeon"].sections
    assert {p.name for p in bundle_by_stem["fish-sturgeon"].links["Applies to"]} == {"fish.md"}


def test_continuation_rows_join_one_ruling(bundle_by_stem):
    georgia = bundle_by_stem["bread-georgia"].sections["Ruling"]
    assert "שוטיס פורי" in georgia and "לחם לבן" in georgia
    czech = bundle_by_stem["bread-czechia"].sections["Ruling"]
    assert "Meste macher" in czech and "Dr Schär" in czech and "Wasa" in czech


def test_alcohol_list_header_comes_first(bundle_by_stem):
    lines = [l for l in bundle_by_stem["beer-europe"].sections["Ruling"].splitlines() if l.strip()]
    assert lines[0].lstrip("- ") == "כשר ללא השגחה"
    assert "בירה נקייה ללא תוספות" in lines[1]
    assert bundle_by_stem["vodka-global"].sections["Ruling"].splitlines()[0].lstrip("- ") == "חייב השגחה"


def test_kashering_rows_are_global_subcategory_rulings(bundle_by_stem):
    glass = bundle_by_stem["glassware-global"].sections["Ruling"]
    assert "פיירקס ניתן להגעיל" in glass and "לדעת השו\"ע אין צריך להכשיר" in glass
    assert "70 שו\"ת ציץ אליעזר ט, כו בשם הגרצ\"פ פרנק." in glass
    assert "page 30" in bundle_by_stem["oven-global"].meta["sources"][0]["title"]


def test_baltic_milk_tie_is_reported():
    ties = check_graph(ROOT / "bundle")[1]
    assert ("milk", "estonia", ["milk-eu", "milk-former-ussr-europe"]) in ties


def test_ruling_layout(bundle_by_stem):
    e = bundle_by_stem["milk-eu"]
    assert e.meta["title"] == "Milk in the European Union"
    assert e.meta["generated"] == {"by": "agent:travel-kosher-converter/1 (gen-tables)", "at": "2026-11-30"}
    assert e.meta["sources"][0]["resource"].startswith("urn:sha256:797da326")
    assert e.sections[""].startswith("English summary (not the ruling): ")
    assert "Also known as: " in e.sections[""]
    assert e.sections["Ruling"].rstrip().endswith("[^guide-2024]")
    assert e.body.rstrip().endswith("[^guide-2024]: כשרות בחו״ל, עמ׳ 11.")
    assert {"milk", "eu", "dairy"} <= set(e.meta["tags"])
    assert list(e.sections)[1:4] == ["Ruling", "Applies to", "Broader ruling"] or list(e.sections)[1:3] == [
        "Ruling", "Applies to"]


def _generated(folder):
    from kb.gen_tables import GEN_BY, generated_by

    return sorted(p.name for p in folder.glob("*.md") if p.name != "index.md" and generated_by(p) == GEN_BY)


def test_generated_files_are_current(tmp_path):
    """Running the generator and link-rulings again changes no generated file in the committed bundle."""
    from kb import gen_tables, link_rulings

    shutil.copytree(ROOT / "bundle", tmp_path / "bundle")
    plan = gen_tables.write_tables(ROOT / "tools" / "data", ROOT / "source", tmp_path / "bundle")
    link_rulings.link_all(tmp_path / "bundle")
    for folder in ("rulings", "fish"):
        names = _generated(ROOT / "bundle" / folder)
        assert names == _generated(tmp_path / "bundle" / folder)
        assert {n[:-3] for n in names} == {s for s, p in plan.items() if (p.kind == "FishSpecies") == (folder == "fish")}
        _, mismatch, errors = filecmp.cmpfiles(ROOT / "bundle" / folder, tmp_path / "bundle" / folder, names, shallow=False)
        assert (mismatch, errors) == ([], [])


def test_refuses_to_overwrite_hand_written_file_and_removes_stale(tmp_path):
    from kb import gen_tables

    shutil.copytree(ROOT / "bundle", tmp_path / "bundle")
    rulings = tmp_path / "bundle" / "rulings"
    stale = rulings / "bread-atlantis.md"
    stale.write_text((rulings / "bread-italy.md").read_text(encoding="utf-8"), encoding="utf-8")
    hand = rulings / "rum-global.md"
    text = hand.read_text(encoding="utf-8")
    hand.write_text(text.replace(gen_tables.GEN_BY, "agent:travel-kosher-converter/1"), encoding="utf-8")
    with pytest.raises(ValueError, match="rum-global"):
        gen_tables.write_tables(ROOT / "tools" / "data", ROOT / "source", tmp_path / "bundle")
    hand.write_text(text, encoding="utf-8")
    gen_tables.write_tables(ROOT / "tools" / "data", ROOT / "source", tmp_path / "bundle")
    assert not stale.exists()


def test_summaries_are_not_shared_between_different_rows():
    """No description or summary is a template reused across rows with different Hebrew."""
    from kb.gen_graph import _rows
    from kb.gen_tables import read_tables

    tables = read_tables(ROOT / "source" / "guide.txt")
    seen = {}
    for r in _rows(ROOT / "tools" / "data" / "table-summaries.tsv"):
        hebrew = " | ".join(tables[r["table"]]["rows"][int(r["row"]) - 1])
        for col in ("description", "summary"):
            if r[col]:
                seen.setdefault(r[col], set()).add(hebrew)
    shared = {t: h for t, h in seen.items() if len(h) > 1}
    assert shared == {}


def test_imported_beer_descriptions_say_imported(bundle_by_stem):
    for t in ("india", "china", "far-east", "japan", "africa", "arab-countries"):
        e = bundle_by_stem[f"beer-{t}"]
        assert "imported" in e.meta["description"].lower() and "imported" in e.sections[""].lower()
    for t in ("europe", "united-states", "turkey"):
        assert "plain beer without additives" in bundle_by_stem[f"beer-{t}"].meta["description"].lower()
    assert "made and bottled in mexico only" in bundle_by_stem["tequila-global"].meta["description"].lower()


def test_flavoured_beer_is_its_own_ruling(bundle_by_stem):
    from kb.gen_tables import GEN_BY

    beer = bundle_by_stem.get("beer-global")
    assert beer is None or (beer.meta["generated"]["by"] != GEN_BY
                            and "בירות עם תוספות וטעמים" not in beer.sections["Ruling"])
    assert "בירות עם תוספות וטעמים" in bundle_by_stem["flavoured-beer-global"].sections["Ruling"]


def test_fish_summaries_carry_notes_and_caveat(bundle):
    from kb.gen_tables import FISH_CAVEAT

    fish = {e.path.stem: e for e in bundle if e.meta["type"] == "FishSpecies"}
    assert all(e.sections[""].splitlines()[0].endswith(FISH_CAVEAT) for e in fish.values())
    assert "not every species" in fish["fish-sturgeon"].meta["description"]
    assert "OU forbids" in fish["fish-marlin"].sections[""]
    assert "Sea crap" in fish["fish-sea-carp"].body and "Sea carp" in fish["fish-sea-carp"].body
    assert fish["fish-green-mackerel"].meta["title"] == "Green, blue and golden mackerel"


def _row(**kw):
    base = {"table": "milk", "row": "1", "kind": "row", "category": "milk", "territories": "eu",
            "stem": "", "page": "11", "footnotes": ""}
    base.update(kw)
    return base


def test_two_rows_one_ruling_name_raises():
    from kb.gen_tables import plan_rulings

    rows = [_row(row="1"), _row(row="2")]
    tables = {"milk": {"page": 11, "header": [], "rows": [["a", "b"], ["c", "d"]]}}
    with pytest.raises(ValueError, match="milk-eu"):
        plan_rulings(rows, tables)


def test_more_row_joins_existing_ruling():
    from kb.gen_tables import plan_rulings

    rows = [_row(row="1"), _row(row="2", kind="more")]
    tables = {"milk": {"page": 11, "header": [], "rows": [["a", "b"], ["", "d"]]}}
    plan = plan_rulings(rows, tables)
    assert list(plan) == ["milk-eu"] and len(plan["milk-eu"].parts) == 2


def test_unmapped_table_row_raises():
    from kb.gen_tables import plan_rulings

    tables = {"milk": {"page": 11, "header": [], "rows": [["a", "b"], ["c", "d"]]}}
    with pytest.raises(ValueError, match="not mapped"):
        plan_rulings([_row(row="1")], tables)


# ---------------------------------------------------------------- R20: prose lines and background links

_RUM_LINE = "רוב מותגי הרום המפורסמים (Bacardi, Capitan Morgan) נחשבים כשרים (Negrita אינו כשר!)."


def _tmp_data(tmp_path, extra_rows=(), background=None, extra_summaries=()):
    """A copy of tools/data and the bundle; extra_rows go in table-extra-lines.tsv, background maps
    (table, row) -> background cell of table-map.tsv."""
    data = tmp_path / "data"
    shutil.copytree(ROOT / "tools" / "data", data)
    shutil.copytree(ROOT / "bundle", tmp_path / "bundle")
    (data / "table-extra-lines.tsv").write_text(
        "stem\tpage\ttext\n" + "".join(f"{s}\t{p}\t{t}\n" for s, p, t in extra_rows), encoding="utf-8")
    (data / "table-extra-summaries.tsv").write_text(
        "stem\tdescription\tsummary\taka\n" + "".join("\t".join(r) + "\n" for r in extra_summaries),
        encoding="utf-8")
    if background:
        lines = (data / "table-map.tsv").read_text(encoding="utf-8").splitlines()
        head = lines[0].split("\t")
        col = head.index("background")
        out = [lines[0]]
        for ln in lines[1:]:
            cells = ln.split("\t")
            cells[col] = background.get((cells[0], cells[1]), cells[col])
            out.append("\t".join(cells))
        (data / "table-map.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
    return data, tmp_path / "bundle"


def test_extra_lines_follow_table_cells(tmp_path):
    from kb import gen_tables
    from kb.entries import load_entry

    data, bundle = _tmp_data(tmp_path, [("rum-global", "18", _RUM_LINE)])
    gen_tables.write_tables(data, ROOT / "source", bundle)
    e = load_entry(bundle / "rulings" / "rum-global.md")
    lines = [l for l in e.sections["Ruling"].splitlines() if l.strip()]
    assert lines[0].lstrip("- ") == "כשר ללא השגחה"
    assert lines[-1] == _RUM_LINE + "[^guide-2024]"


def test_extra_lines_from_another_page_cite_both_pages(tmp_path):
    from kb import gen_tables
    from kb.entries import load_entry

    beer = "בארצות המזרח ואפריקה יש להימנע מלשתות בירות מקומיות, אולם בירות מיובאות אפשר להתיר."
    data, bundle = _tmp_data(tmp_path, [("beer-africa", "16", beer)])
    gen_tables.write_tables(data, ROOT / "source", bundle)
    e = load_entry(bundle / "rulings" / "beer-africa.md")
    assert e.meta["sources"][0]["title"] == "כשרות בחו״ל, 2024 edition, pages 16, 18"
    assert e.body.rstrip().endswith("[^guide-2024]: כשרות בחו״ל, עמ׳ 16, 18.")
    assert beer + "[^guide-2024]" in e.sections["Ruling"]


def test_extra_line_for_unknown_stem_raises(tmp_path):
    from kb import gen_tables

    data, bundle = _tmp_data(tmp_path, [("rum-atlantis", "18", _RUM_LINE)])
    with pytest.raises(ValueError, match="rum-atlantis"):
        gen_tables.write_tables(data, ROOT / "source", bundle)


def test_background_column_writes_links(tmp_path):
    from kb import gen_tables, link_rulings
    from kb.entries import load_entry

    data, bundle = _tmp_data(tmp_path, background={("alcohol-kosher", "6"): "getting-started",
                                                   ("alcohol-kosher", "7"): ""})
    gen_tables.write_tables(data, ROOT / "source", bundle)
    link_rulings.link_all(bundle)
    e = load_entry(bundle / "rulings" / "rum-global.md")
    assert e.links["Background"][0].name == "getting-started.md"
    title = load_entry(bundle / "guides" / "getting-started.md").meta["title"]
    assert e.sections["Background"].splitlines()[0] == f"- [{title}](../guides/getting-started.md)"
    assert list(e.sections)[-1] == "Background"
    assert "Background" not in load_entry(bundle / "rulings" / "gin-global.md").sections


def test_background_to_missing_guide_raises(tmp_path):
    from kb import gen_tables

    data, bundle = _tmp_data(tmp_path, background={("alcohol-kosher", "6"): "guide-nowhere"})
    with pytest.raises(ValueError, match="guide-nowhere"):
        gen_tables.write_tables(data, ROOT / "source", bundle)


def test_pages_text_collapses_runs():
    from kb.gen_tables import _pages_text

    assert _pages_text([18]) == "18"
    assert _pages_text([16, 18]) == "16, 18"
    assert _pages_text([15, 16, 18]) == "15–16, 18"


def test_extra_summary_is_per_ruling(tmp_path):
    """A row shared by several territories gets a per-ruling description, an added summary and aliases."""
    from kb import gen_tables
    from kb.entries import load_entry

    data, bundle = _tmp_data(tmp_path, extra_summaries=[
        ("beer-russia", "Plain beer in Russia, with a chadash concern.", "Chadash is a concern in Russia.", "chadash")])
    gen_tables.write_tables(data, ROOT / "source", bundle)
    russia = load_entry(bundle / "rulings" / "beer-russia.md")
    turkey = load_entry(bundle / "rulings" / "beer-turkey.md")
    assert russia.meta["description"] == "Plain beer in Russia, with a chadash concern."
    first = russia.sections[""].splitlines()[0]
    assert first.startswith("English summary (not the ruling): The guide lists plain beer")
    assert first.endswith(" Chadash is a concern in Russia.")
    assert "chadash" in russia.sections[""]
    assert "Chadash" not in turkey.body and "chadash" not in turkey.meta["description"]


def test_extra_summary_for_unknown_stem_raises(tmp_path):
    from kb import gen_tables

    data, bundle = _tmp_data(tmp_path, extra_summaries=[("beer-atlantis", "x", "y", "")])
    with pytest.raises(ValueError, match="beer-atlantis"):
        gen_tables.write_tables(data, ROOT / "source", bundle)


# ---------------------------------------------------------------- R20 for FishSpecies entries

_STURGEON_LINE = "44 בחדקן למשל המצב אינו כך."


def test_fish_extra_lines_follow_cells_and_cite_both_pages(tmp_path):
    from kb import gen_tables
    from kb.entries import load_entry

    data, bundle = _tmp_data(tmp_path, [("fish-sturgeon", "19", _STURGEON_LINE)])
    gen_tables.write_tables(data, ROOT / "source", bundle)
    e = load_entry(bundle / "fish" / "fish-sturgeon.md")
    lines = [l for l in e.sections["Ruling"].splitlines() if l.strip()]
    assert lines[-1] == _STURGEON_LINE + "[^guide-2024]"
    assert "לא כל המינים כשרים" in e.sections["Ruling"]
    assert e.meta["sources"][0]["title"] == "כשרות בחו״ל, 2024 edition, pages 19, 21"
    assert e.body.rstrip().endswith("[^guide-2024]: כשרות בחו״ל, עמ׳ 19, 21.")


def test_fish_extra_summary_replaces_description_and_adds_summary(tmp_path):
    from kb import gen_tables
    from kb.gen_tables import FISH_CAVEAT
    from kb.entries import load_entry

    data, bundle = _tmp_data(tmp_path, extra_summaries=[
        ("fish-sturgeon", "Sturgeon: the guide is inconsistent.", "The footnotes call it non-kosher.", "caviar")])
    gen_tables.write_tables(data, ROOT / "source", bundle)
    e = load_entry(bundle / "fish" / "fish-sturgeon.md")
    assert e.meta["description"] == "Sturgeon: the guide is inconsistent."
    first = e.sections[""].splitlines()[0]
    assert "not every species is kosher" in first
    assert "The footnotes call it non-kosher." in first and first.endswith(FISH_CAVEAT)
    assert "caviar" in e.sections[""]
    assert "non-kosher" not in load_entry(bundle / "fish" / "fish-tuna.md").body


def test_fish_background_column_writes_links(tmp_path):
    from kb import gen_tables
    from kb.entries import load_entry

    data, bundle = _tmp_data(tmp_path, background={("fish-21", "2"): "getting-started", ("fish-23", "16"): ""})
    gen_tables.write_tables(data, ROOT / "source", bundle)
    e = load_entry(bundle / "fish" / "fish-sturgeon.md")
    assert e.links["Background"][0].name == "getting-started.md"
    assert "Background" not in load_entry(bundle / "fish" / "fish-tuna.md").sections


def test_gen_tables_then_link_rulings_links_every_fish_to_fish_global(tmp_path):
    """`just gen-tables` runs link-rulings: once fish-global exists every FishSpecies entry links it."""
    from kb import gen_tables, link_rulings
    from kb.entries import load_entry

    data, bundle = _tmp_data(tmp_path)
    (bundle / "rulings" / "fish-global.md").write_text(
        "---\ntype: Ruling\ntitle: \"Fish, worldwide\"\ndescription: x\n---\nS.\n\n## Applies to\n\n"
        "- [Global](../territories/global.md)\n- [Fish](../categories/fish.md)\n", encoding="utf-8")
    gen_tables.write_tables(data, ROOT / "source", bundle)
    link_rulings.link_all(bundle)
    for f in (bundle / "fish").glob("fish-*.md"):
        e = load_entry(f)
        assert [p.name for p in e.links["Broader ruling"]] == ["fish-global.md"], f.name
        assert e.sections["Broader ruling"].splitlines()[0] == "- [Fish, worldwide](../rulings/fish-global.md)"


def test_territory_titles_after_in():
    from kb.gen_tables import _in
    assert _in("Russia and the CIS") == "in Russia and the CIS"
    assert _in("United States") == "in the United States" and _in("France") == "in France"
