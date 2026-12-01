from kb.filenames import render


def test_lists_every_markdown_file_once(tmp_bundle):
    (tmp_bundle / "index.md").write_text("# Knowledge base\n", encoding="utf-8")
    out = render(tmp_bundle)
    lines = [ln for ln in out.splitlines() if ln.startswith("- `")]
    assert len(lines) == 3 == len(list(tmp_bundle.rglob("*.md")))
    assert "- `milk-eu.md` — Milk in the EU" in lines
    assert "- `index.md` — Knowledge base" in lines


def test_counts_sum_to_total(tmp_bundle):
    out = render(tmp_bundle)
    assert "Total files: 2" in out
    rows = [ln for ln in out.splitlines() if ln.startswith("| ") and ln[2].isalpha() and "Type" not in ln]
    assert sum(int(r.split("|")[2]) for r in rows) == 2
    assert "| Ruling | 1 |" in out and "| index | 1 |" in out


def test_sections_sorted(tmp_bundle):
    (tmp_bundle / "index.md").write_text("# Knowledge base\n", encoding="utf-8")
    heads = [ln for ln in render(tmp_bundle).splitlines() if ln.startswith("## ")]
    assert heads == ["## (root)", "## rulings"]
