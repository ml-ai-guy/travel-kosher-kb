from kb.reference import check_reference


def test_reorder_only_passes():
    raw = {1: "להשגיח על\nלאור זה 10.החליבה"}
    ref = {1: "להשגיח על החליבה.10 לאור זה"}
    assert check_reference(raw, ref) == []


def test_changed_word_fails():
    msgs = check_reference({1: "חלב ניגר ועמיד"}, {1: "חלב ניגר וטרי"})
    assert len(msgs) == 1 and "ועמיד" in msgs[0] and "וטרי" in msgs[0]


def test_dropped_repeat_fails():
    assert check_reference({1: "חלב חלב"}, {1: "חלב"}) != []


def test_missing_page_fails():
    assert check_reference({1: "א", 2: "ב"}, {1: "א"}) != []


def test_extra_page_fails():
    msgs = check_reference({1: "א"}, {1: "א", 2: "ב"})
    assert len(msgs) == 1 and "2" in msgs[0]


def test_word_moved_between_pages_fails():
    assert len(check_reference({1: "א ב", 2: "ג"}, {1: "א", 2: "ב ג"})) == 2
