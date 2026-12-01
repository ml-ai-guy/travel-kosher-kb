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
    assert e.meta["generated"] == {"by": "agent:travel-kosher-converter/1", "at": "2026-12-01"}
    assert e.meta["sources"][0]["resource"].startswith("urn:sha256:797da326")
    assert e.sections[""].startswith("English summary (not the ruling): ")
    assert "Also known as: " in e.sections[""]
    assert e.sections["Ruling"].rstrip().endswith("[^guide-2024]")
    assert e.body.rstrip().endswith("[^guide-2024]: כשרות בחו״ל, עמ׳ 11.")
    assert {"milk", "eu", "dairy"} <= set(e.meta["tags"])
    assert list(e.sections)[1:4] == ["Ruling", "Applies to", "Broader ruling"] or list(e.sections)[1:3] == [
        "Ruling", "Applies to"]


def test_generated_files_are_current(tmp_path):
    """Running the generator and link-rulings again changes nothing in the committed bundle."""
    from kb import gen_tables, link_rulings

    shutil.copytree(ROOT / "bundle", tmp_path / "bundle")
    for folder in ("rulings", "fish"):
        for p in (tmp_path / "bundle" / folder).glob("*.md"):
            p.unlink()
    gen_tables.write_tables(ROOT / "tools" / "data", ROOT / "source", tmp_path / "bundle")
    link_rulings.link_all(tmp_path / "bundle")
    for folder in ("rulings", "fish"):
        cmp = filecmp.dircmp(ROOT / "bundle" / folder, tmp_path / "bundle" / folder)
        assert (cmp.left_only, cmp.right_only, cmp.diff_files) == ([], [], [])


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
