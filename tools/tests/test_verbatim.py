from kb.verbatim import check_verbatim


def test_exact_copy_passes(make_entry):
    errs, _ = check_verbatim([make_entry(ruling="חלב מותר באירופה.")], {1: "הקדמה. חלב מותר באירופה. סוף."})
    assert errs == []


def test_changed_word_fails(make_entry):
    errs, _ = check_verbatim([make_entry(ruling="חלב אסור באירופה.")], {1: "חלב מותר באירופה."})
    assert len(errs) == 1 and "milk-eu" in errs[0] and "חלב אסור באירופה." in errs[0]


def test_sentence_across_page_break(make_entry):
    errs, _ = check_verbatim([make_entry(ruling="חלב מותר באירופה.")], {1: "חלב מותר", 2: "באירופה."})
    assert errs == []


def test_guide_entry_without_hebrew_fails(make_entry):
    errs, _ = check_verbatim([make_entry(ruling="Milk is fine.")], {1: "חלב מותר."})
    assert errs != []


def test_other_source_is_exempt(make_entry):
    errs, _ = check_verbatim([make_entry(ruling="פסק חדש.", source_id="rabbi-2026-12")], {1: "חלב מותר."})
    assert errs == []


def test_unused_text_is_reported(make_entry):
    _, unused = check_verbatim([make_entry(ruling="חלב מותר.")], {1: "חלב מותר. חמאה מותרת."})
    assert unused == ["חמאה מותרת."]


def test_territory_is_not_checked(make_entry):
    e = make_entry(ruling="טקסט שלא בספר.", type="Territory", section="Overview")
    assert check_verbatim([e], {1: "חלב מותר."})[0] == []


def test_guide_section_checked_under_text(make_entry):
    ok = make_entry(ruling="חלב מותר.", type="GuideSection")
    bad = make_entry(ruling="חלב אסור.", type="GuideSection")
    assert check_verbatim([ok], {1: "חלב מותר."})[0] == []
    assert len(check_verbatim([bad], {1: "חלב מותר."})[0]) == 1


def test_fish_species_checked_under_ruling(make_entry):
    bad = make_entry(ruling="דג אסור.", type="FishSpecies")
    assert len(check_verbatim([bad], {1: "דג מותר."})[0]) == 1


def test_checked_type_missing_section_is_error(make_entry):
    e = make_entry(ruling="חלב מותר.", type="GuideSection", section="Other")
    errs, _ = check_verbatim([e], {1: "חלב מותר."})
    assert len(errs) == 1 and "milk-eu" in errs[0]


def test_inline_footnote_reference_removed(make_entry):
    e = make_entry(ruling="חלב מותר[^guide-2024] באירופה.[^other]")
    assert check_verbatim([e], {1: "חלב מותר באירופה."})[0] == []


def test_source_footnote_definition_dropped(make_entry):
    e = make_entry(ruling="חלב מותר.[^guide-2024]\n\n[^guide-2024]: כשרות בחו״ל, עמ׳ 11.")
    assert check_verbatim([e], {1: "חלב מותר."})[0] == []


def test_guides_own_footnote_marker_is_checked(make_entry):
    e = make_entry(ruling="החליבה.10 נעשית.")
    assert len(check_verbatim([e], {1: "החליבה נעשית."})[0]) == 1
    assert check_verbatim([e], {1: "החליבה.10 נעשית."})[0] == []


def test_single_table_cell(make_entry):
    ref = "מדינות האיחוד האירופי | כל מוצרי חלב ניגר ועמיד ללא תוספות | הערה"
    e = make_entry(ruling="כל מוצרי חלב ניגר ועמיד ללא תוספות")
    assert check_verbatim([e], {1: ref})[0] == []


def test_main_writes_unused_by_page(tmp_bundle, tmp_path_factory):
    from kb.verbatim import main

    (tmp_bundle / "source").mkdir()
    (tmp_bundle / "source" / "guide.txt").write_text(
        "===== PAGE 1 =====\nכל מוצרי חלב מותרים.\n===== PAGE 2 =====\nחמאה מותרת. גבינה מותרת.\n",
        encoding="utf-8",
    )
    (tmp_bundle / "bundle").mkdir()
    (tmp_bundle / "rulings").rename(tmp_bundle / "bundle" / "rulings")
    assert main([str(tmp_bundle)]) == 0
    text = (tmp_bundle / "eval" / "unused-guide-text.md").read_text(encoding="utf-8")
    assert "## Page 1" not in text
    assert text.index("## Page 2") < text.index("חמאה מותרת.") < text.index("גבינה מותרת.")
