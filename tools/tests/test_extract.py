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
