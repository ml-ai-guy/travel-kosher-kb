import re

import pytest

from kb.extract import PAGE_MARK, read_pages


def test_raw_has_forty_pages(raw):
    assert sorted(raw) == list(range(1, 41))


def test_milk_table(tables):
    t = tables["p11-t1"]
    assert len(t) == 11  # header + 10 rows
    assert t[1][0] == "מדינות האיחוד האירופי"
    assert t[1][1] == "כל מוצרי חלב ניגר ועמיד ללא תוספות"


def test_fish_tables_have_65_species(tables):
    assert sum(len(tables[k]) - 1 for k in tables if k[:3] in ("p21", "p22", "p23")) == 65


def test_bread_table_keeps_latin_brands(tables):
    assert any("Kingsmill" in cell for row in tables["p10-t1"] for cell in row)


def test_bread_table_shape(tables):
    assert len(tables["p10-t1"]) == 24
    assert all(len(r) == 3 for r in tables["p10-t1"])


def test_page_29_has_two_tables(tables):
    assert {"p29-t1", "p29-t2"} <= set(tables)


def test_read_pages_roundtrip(tmp_path):
    f = tmp_path / "x.txt"
    f.write_text(f"{PAGE_MARK.format(n=1)}\nא\n{PAGE_MARK.format(n=2)}\nב\n", encoding="utf-8")
    assert read_pages(f) == {1: "א\n", 2: "ב\n"}


def test_fish_rows_have_hebrew_and_english_name_columns(tables):
    # Columns are rightmost first: 0 = Hebrew name, 1 = English name. A few printed rows
    # genuinely have no Hebrew name ("-" or blank), so those are checked only for no Latin.
    # Two table "rows" are not species: p22 row 24 continues the anchovy Spanish name onto a
    # second line, and p23's last row is a 4pt sliver holding a stray footnote number (col 0 = "53").
    no_english = []
    hebrew_named = 0
    for key in ("p21-t1", "p22-t1", "p23-t1"):
        for n, row in enumerate(tables[key][1:], 2):
            assert not re.search("[\u05d0-\u05ea]", row[1]), (key, row)
            assert not re.search("[A-Za-z]", row[0]), (key, row)
            if not row[1].strip():
                no_english.append((key, n))
            if re.search("[\u05d0-\u05ea]", row[0]):
                hebrew_named += 1
            else:
                assert row[0].strip() in ("", "-", "53"), (key, row)
    assert no_english == [("p22-t1", 24), ("p23-t1", 27)]
    assert hebrew_named >= 50


def test_fish_tables_have_four_columns(tables):
    for key in ("p21-t1", "p22-t1", "p23-t1"):
        assert {len(r) for r in tables[key]} == {4}, key


def test_read_pages_rejects_duplicate_page(tmp_path):
    f = tmp_path / "g.txt"
    f.write_text("===== PAGE 1 =====\nא\n===== PAGE 1 =====\nב\n", encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate page 1"):
        read_pages(f)


def test_read_pages_rejects_text_before_first_mark(tmp_path):
    f = tmp_path / "g.txt"
    f.write_text("stray\n===== PAGE 1 =====\nא\n", encoding="utf-8")
    with pytest.raises(ValueError, match="before the first page mark"):
        read_pages(f)


def test_read_pages_allows_leading_whitespace(tmp_path):
    f = tmp_path / "g.txt"
    f.write_text("\n\n===== PAGE 1 =====\nא\n", encoding="utf-8")
    assert read_pages(f) == {1: "א\n"}
