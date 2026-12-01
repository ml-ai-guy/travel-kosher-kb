from kb.hebrew import tokens, normalise, sentences


def test_footnote_marker_splits_from_word():
    assert tokens("10.החליבה") == ["10", "החליבה"]


def test_mixed_script_line():
    assert tokens("בכשרות SKA בית הדין") == ["בכשרות", "ska", "בית", "הדין"]


def test_gershayim_and_maqaf_separate_tokens():
    assert tokens("בחו״ל") == ["בחו", "ל"]
    assert tokens("הגסט־האוס") == ["הגסט", "האוס"]


def test_tokens_ignore_niqqud():
    assert tokens("שָׁלוֹם עֲלֵיכֶם") == tokens("שלום עליכם") == ["שלום", "עליכם"]


def test_punctuation_variants_match():  # Review Focus 1
    assert normalise('בחו״ל') == normalise('בחו"ל')
    assert normalise("עמ׳ 3") == normalise("עמ' 3")
    assert normalise("הגסט־האוס") == normalise("הגסט-האוס")
    assert normalise("“שלום” ‘כן’") == "\"שלום\" 'כן'"


def test_niqqud_is_ignored():
    assert normalise("שָׁלוֹם") == "שלום"


def test_whitespace_collapsed_and_stripped():
    assert normalise("  שלום \n\t עולם  ") == "שלום עולם"


def test_sentences_drop_non_hebrew():
    assert sentences("חלב מותר. Milk is fine. ומה דין החמאה?") == ["חלב מותר.", "ומה דין החמאה?"]


def test_sentences_split_on_colon_bang_and_keep_inner_dots():
    assert sentences("שימו לב: אסור! סעיף 3.5 מותר") == ["שימו לב:", "אסור!", "סעיף 3.5 מותר"]


def test_sentences_split_on_newline():
    assert sentences("שורה ראשונה\nשורה שנייה") == ["שורה ראשונה", "שורה שנייה"]


def test_presentation_forms_fold_to_plain_letters():  # R6: page 1 uses U+FB31, U+FB4B
    assert tokens("\ufb31") == ["ב"]
    assert tokens("\ufb4b") == ["ו"]
    assert tokens("\ufb31\u05d9\u05df") == ["בין"]
    assert tokens("ﬡ") == ["א"]  # wide alef: compatibility-only, needs NFKC
    assert normalise("ﬡ בּ") == "א ב"


def test_sentences_split_after_footnote_marker():
    assert sentences("על החליבה.10 לאור זה נשאלת?") == ["על החליבה.10", "לאור זה נשאלת?"]
    assert sentences("סעיף 3.5 מותר") == ["סעיף 3.5 מותר"]


def test_numbering_is_not_a_footnote_marker():
    assert sentences("סעיף א.1 טוב") == ["סעיף א.1 טוב"]
    assert sentences("כך נאמר (בספר).7 אחר כך") == ["כך נאמר (בספר).7", "אחר כך"]


def test_marker_after_gershayim_abbreviation_splits():
    assert sentences('שכיחה בחו"ל.34 זו בעיה שכיחה') == ['שכיחה בחו"ל.34', "זו בעיה שכיחה"]
    assert sentences("כדעת הרמ״א.5 ולכן") == ['כדעת הרמ"א.5', "ולכן"]
    assert sentences('כתב השו"ע:7 "נוטל ידיו"') == ['כתב השו"ע:7', '"נוטל ידיו"']
    assert sentences("סעיף א.1 טוב") == ["סעיף א.1 טוב"]
    assert sentences("גרסה v.2 של התוכנה") == ["גרסה v.2 של התוכנה"]


def test_accented_latin_letters_stay_in_their_word():
    assert tokens("Salmón Ålesund Smørrebrød Façade Łódź") == ["salmón", "ålesund", "smørrebrød", "façade", "łódź"]
    assert tokens("café") == ["café"]  # NFKC composes the accent first
