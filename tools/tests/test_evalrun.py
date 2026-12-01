import pathlib

from kb.entries import entry_id
from kb.evalrun import TOOLS, Question, doc_id, ids_from, read_questions, render, run, score

ROOT = pathlib.Path(__file__).resolve().parents[2]


def test_score_rank():
    assert score("MILK_EU", ["BUTTER_GLOBAL", "MILK_EU"]) == 2


def test_score_miss():
    assert score("MILK_EU", ["BUTTER_GLOBAL"]) is None


def test_score_is_case_insensitive():
    assert score("milk_eu", ["MILK_EU"]) == 1


def test_doc_id_strips_chunk_and_entity_marks():
    assert [doc_id(i) for i in ("BREAD_SPAIN:1", "entity:BREAD_SPAIN", "BREAD_SPAIN")] == ["BREAD_SPAIN"] * 3


def test_ids_from_each_reply_shape():
    hybrid = {"results": [{"id": "BREAD_GLOBAL:3"}, {"id": "entity:BREAD_SPAIN"}, {"id": "BREAD_GLOBAL:4"}]}
    assert ids_from(hybrid) == ["BREAD_GLOBAL", "BREAD_SPAIN"]
    assert ids_from({"entities": [{"id": "BREAD_SPAIN"}]}) == ["BREAD_SPAIN"]
    qkb = {"sources": {"chunks": [{"id": "BREAD_SPAIN:2", "document_id": "BREAD_SPAIN"}],
                       "entities": [{"name": "GLOBAL"}, {"name": "BREAD_SPAIN"}]}}
    assert ids_from(qkb) == ["BREAD_SPAIN", "GLOBAL"]


def test_every_expected_stem_is_a_bundle_entry():
    stems = {p.stem for p in (ROOT / "bundle").rglob("*.md")}
    questions = read_questions(ROOT / "eval" / "questions.tsv")
    assert len(questions) >= 30
    assert len({q.id for q in questions}) == len(questions)
    for q in questions:
        for e in q.expected:
            assert e.lower().replace("_", "-") in stems, (q.id, e)


def test_run_and_render_without_network():
    qs = [Question("h01", "hebrew", "לחם בספרד", [entry_id("bread-spain")]),
          Question("l10", "lookup", "milk in Turkey", [])]

    def call(tool, args):
        return {"results": [{"id": "BREAD_GLOBAL:3"}, {"id": "BREAD_SPAIN:1"}]}

    rows = run(qs, call)
    assert rows[0].ranks == {t.label: 2 for t in TOOLS}
    text = render(rows, "https://example.test/mcp")
    assert "| h01 | hebrew |" in text and "no ruling expected" in text
    assert "| hebrew | 1 |" in text  # one hebrew question, hit in the top 5 for every tool


def test_tool_error_is_reported_not_raised():
    def call(tool, args):
        raise RuntimeError("boom\n  on two lines")

    rows = run([Question("h01", "hebrew", "x", ["BREAD_SPAIN"])], call)
    assert all(v is None for v in rows[0].ranks.values())
    assert "- h01 · hybrid_search: RuntimeError: boom on two lines\n" in render(rows, "u")
