import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]


def test_source_pdf_is_the_2024_guide():
    pdf = ROOT / "source" / "kashrut-abroad-2024.pdf"
    import pymupdf

    assert len(pymupdf.open(pdf)) == 40
