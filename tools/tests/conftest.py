import pathlib

import pytest

from kb.extract import extract_raw, extract_tables, read_pages, read_tables

ROOT = pathlib.Path(__file__).resolve().parents[2]
PDF = ROOT / "source" / "kashrut-abroad-2024.pdf"


@pytest.fixture(scope="module")
def raw(tmp_path_factory):
    out = tmp_path_factory.mktemp("raw") / "guide.raw.txt"
    extract_raw(PDF, out)
    return read_pages(out)


@pytest.fixture(scope="module")
def tables(tmp_path_factory):
    out = tmp_path_factory.mktemp("tables")
    extract_tables(PDF, out)
    return read_tables(out)
