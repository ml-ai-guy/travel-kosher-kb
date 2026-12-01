from kb.verbatim import check_verbatim


def test_exact_copy_passes(make_entry):
    errs, _ = check_verbatim([make_entry(ruling="חלב מותר באירופה.")], {1: "הקדמה. חלב מותר באירופה. סוף."})
    assert errs == []


def test_changed_word_fails(make_entry):
    errs, _ = check_verbatim([make_entry(ruling="חלב אסור באירופה.")], {1: "חלב מותר באירופה."})
    assert len(errs) == 1 and "milk-eu" in errs[0] and "חלב אסור באירופה." in errs[0]


def test_sentence_across_page_break(make_entry):
    e = make_entry(ruling="חלב מותר\nבאירופה.")
    assert check_verbatim([e], {1: "חלב מותר", 2: "באירופה."})[0] == []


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


def _errs(make_entry, ruling, ref):
    return check_verbatim([make_entry(ruling=ruling)], {1: ref})[0]


def test_short_fragments_do_not_pass(make_entry):
    assert _errs(make_entry, "חלב. אסור. כן.", "שבת חלב. לא אסור. אולי כן.") != []


def test_match_must_start_at_word_boundary(make_entry):
    assert _errs(make_entry, "לב מותר.", "אסור חלב מותר.") != []


def test_dropped_negation_is_caught(make_entry):
    assert _errs(make_entry, "חלב מותר.", "לא חלב מותר.") != []


def test_no_splice_across_paragraphs(make_entry):
    assert _errs(make_entry, "אחד התחלה שניה.", "הקדמה סוף אחד\nהתחלה שניה.") != []


def test_middle_sentence_passes(make_entry):
    assert _errs(make_entry, "חלב מותר.", "הקדמה. חלב מותר. סוף.") == []


def test_whole_cell_passes(make_entry):
    assert _errs(make_entry, "כל מוצרי חלב ניגר", "אירופה | כל מוצרי חלב ניגר | הערה") == []


def test_whole_row_passes(make_entry):
    row = "אירופה | כל מוצרי חלב ניגר | הערה"
    assert _errs(make_entry, row, row) == []


def test_short_line_equal_to_cell_passes(make_entry):
    assert _errs(make_entry, "חלב", "חלב | מותר") == []


def test_short_line_not_a_whole_cell_fails(make_entry):
    assert _errs(make_entry, "חלב", "חלבי | מותר") != []


def test_bullet_marker_stripped(make_entry):
    assert _errs(make_entry, "- חלב מותר.", "• חלב מותר.") == []


def test_error_quotes_whole_line(make_entry):
    errs = _errs(make_entry, "חלב אסור. מאוד", "חלב מותר.")
    assert len(errs) == 1 and "milk-eu" in errs[0] and "חלב אסור. מאוד" in errs[0]


def test_sources_absent_or_not_a_list(make_entry):
    e = make_entry(ruling="חלב מותר.")
    e.meta.pop("sources")
    assert check_verbatim([e], {1: "x"}) == ([], [])
    e.meta["sources"] = "guide-2024"
    assert check_verbatim([e], {1: "x"}) == ([], [])


def test_cell_after_leading_empty_cell_passes(make_entry):
    ref = "| לחם לבן – כיכר לחם הדומה בצורתה ללחם הרגיל. | יש לוודא שהלחם לא חומם"
    assert _errs(make_entry, "לחם לבן – כיכר לחם הדומה בצורתה ללחם הרגיל.", ref) == []


def test_cell_before_trailing_empty_cell_passes(make_entry):
    assert _errs(make_entry, "שם המדינה / האזור", "שם המדינה / האזור |") == []
    assert _errs(make_entry, "פיתות", "ירדן | פיתות |") == []


def test_part_of_cell_before_empty_cell_fails(make_entry):
    assert _errs(make_entry, "המדינה / האזור", "שם המדינה / האזור |") != []


# A footnote marker glued after sentence punctuation in mid-line ends the sentence.
_MARKER_REF = "לכאורה הדרך היחידה היא להשגיח על החליבה.10 לאור זה נשאלת השאלה מה דין החלב בחו\"ל?"


def test_line_ending_with_marker_matches_mid_line(make_entry):
    assert _errs(make_entry, "לכאורה הדרך היחידה היא להשגיח על החליבה.10", _MARKER_REF) == []


def test_line_ending_at_punctuation_before_marker_matches(make_entry):
    assert _errs(make_entry, "לכאורה הדרך היחידה היא להשגיח על החליבה.", _MARKER_REF) == []


def test_half_word_before_marker_still_fails(make_entry):
    assert _errs(make_entry, "לכאורה הדרך היחידה היא להשגיח על החלי", _MARKER_REF) != []
    assert _errs(make_entry, "לכאורה הדרך היחידה היא להשגיח על החליבה.1", _MARKER_REF) != []


def test_decimal_number_is_not_a_marker(make_entry):
    assert _errs(make_entry, "החמאה מכילה לרוב כ-3.5", "החמאה מכילה לרוב כ-3.5 אחוז שומן.") != []


def test_sentence_after_marker_is_reported_unused_on_its_own(make_entry):
    e = make_entry(ruling="לכאורה הדרך היחידה היא להשגיח על החליבה.10")
    _, unused = check_verbatim([e], {1: _MARKER_REF})
    assert unused == ["לאור זה נשאלת השאלה מה דין החלב בחו\"ל?"]


def test_line_starting_after_marker_matches(make_entry):
    assert _errs(make_entry, "לאור זה נשאלת השאלה מה דין החלב בחו\"ל?", _MARKER_REF) == []


def test_line_starting_after_decimal_number_fails(make_entry):
    assert _errs(make_entry, "אחוז שומן ומים.", "החמאה מכילה לרוב כ-3.5 אחוז שומן ומים.") != []


def test_single_letter_numbering_is_not_a_marker(make_entry):
    assert _errs(make_entry, "טוב מאוד לכולם.", "סעיף א.1 טוב מאוד לכולם.") != []
    assert _errs(make_entry, "סעיף א.1", "סעיף א.1 טוב מאוד לכולם.") != []


def test_latin_version_is_not_a_marker(make_entry):
    assert _errs(make_entry, "של התוכנה החדשה.", "גרסה v.2 של התוכנה החדשה.") != []


def test_marker_after_closing_bracket_or_quote(make_entry):
    assert _errs(make_entry, "אחר כך נמשיך הלאה.", "כך נאמר (בספר).7 אחר כך נמשיך הלאה.") == []
    assert _errs(make_entry, "אחר כך נמשיך הלאה.", 'כך נאמר "בספר".7 אחר כך נמשיך הלאה.') == []


_GERSHAYIM_REF = 'דבר זה קורה בחו"ל.34 זו בעיה שכיחה מאוד.'


def test_marker_after_gershayim_abbreviation_ends_sentence(make_entry):
    assert _errs(make_entry, 'דבר זה קורה בחו"ל.34', _GERSHAYIM_REF) == []
    assert _errs(make_entry, 'דבר זה קורה בחו״ל.34', _GERSHAYIM_REF) == []


def test_line_starting_after_gershayim_marker_matches(make_entry):
    assert _errs(make_entry, "זו בעיה שכיחה מאוד.", _GERSHAYIM_REF) == []


def test_gershayim_marker_reported_unused_on_its_own(make_entry):
    e = make_entry(ruling='דבר זה קורה בחו"ל.34')
    _, unused = check_verbatim([e], {1: _GERSHAYIM_REF})
    assert unused == ["זו בעיה שכיחה מאוד."]


# The end of a sentence broken over a page, when it is one word and a footnote marker ("להתיר.50").
_BREAK_REF = "להתיר.50 לדעת הרוב המוחלט של הפוסקים עישון קר אינו נחשב בישול."


def test_short_fragment_ending_in_marker_passes_at_sentence_boundary(make_entry):
    assert _errs(make_entry, "להתיר.50", _BREAK_REF) == []


def test_short_fragment_ending_in_marker_must_be_whole_sentence(make_entry):
    assert _errs(make_entry, "להתיר.5", _BREAK_REF) != []
    assert _errs(make_entry, "בישול.50", "אין בעיה של בישול.50 זה הכל.") != []
    assert _errs(make_entry, "של בישול.50", "אין בעיה של בישול.50 זה הכל.") != []
    assert _errs(make_entry, "סעיף א.1", "סעיף א.1 טוב.") != []


_TABLE_REF = "פתיח.\nהמדינה | הלחם הכשר | הערות\nפורטוגל | לחם לבן | ללא שומן\nספרד | לחם מחמצת | Pan de masa\n"


def test_table_row_whose_cells_are_all_used_is_not_reported(make_entry):
    """Entries hold one cell per line, so a whole pipe row is never a substring of one used line."""
    e = make_entry(ruling="פורטוגל\n\nלחם לבן\n\nללא שומן\n\nספרד | לחם מחמצת | Pan de masa")
    errs, unused = check_verbatim([e], {1: _TABLE_REF})
    assert errs == []
    assert unused == ["פתיח.", "המדינה | הלחם הכשר | הערות"]


def test_table_row_with_an_unused_cell_is_reported(make_entry):
    e = make_entry(ruling="פורטוגל\n\nלחם לבן\n\nספרד | לחם מחמצת")
    errs, unused = check_verbatim([e], {1: _TABLE_REF})
    assert errs == []
    assert "פורטוגל | לחם לבן | ללא שומן" in unused and "ספרד | לחם מחמצת | Pan de masa" in unused


def test_table_cell_must_match_a_used_line_at_boundaries(make_entry):
    # "לחם" is inside a used line but is not a whole cell or sentence there.
    e = make_entry(ruling="פורטוגל\n\nלחם לבן\n\nללא שומן")
    _, unused = check_verbatim([e], {1: "פורטוגל | לחם | ללא שומן"})
    assert unused == ["פורטוגל | לחם | ללא שומן"]


def test_dash_cell_counts_as_empty(make_entry):
    """The fish tables write '-' for a missing name; entries leave it out."""
    e = make_entry(ruling="- שם באנגלית\n  - Spider fish\n- הערות\n  - סוג של סרדין.")
    _, unused = check_verbatim([e], {1: "- | Spider fish | - | סוג של סרדין."})
    assert unused == []
