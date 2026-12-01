"""Raw, never-edited extraction of the guide PDF: page text, tables (TSV) and page images."""

import pathlib
import re
import sys

import pymupdf

PAGE_MARK = "===== PAGE {n} ====="
_MARK_RE = re.compile(r"^===== PAGE (\d+) =====\n", re.M)


def read_pages(path) -> dict[int, str]:
    """Parse a page-marked file into {page number: text}."""
    text = pathlib.Path(path).read_text(encoding="utf-8")
    parts = _MARK_RE.split(text)
    return {int(n): body for n, body in zip(parts[1::2], parts[2::2])}


def extract_raw(pdf, out) -> None:
    """Write each page's get_text() under its page mark."""
    with pymupdf.open(pdf) as doc:
        chunks = [PAGE_MARK.format(n=i) + "\n" + page.get_text() for i, page in enumerate(doc, 1)]
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(c if c.endswith("\n") else c + "\n" for c in chunks), encoding="utf-8")


def _cell_text(page, rect) -> str:
    # Words come back in PyMuPDF's block/line/word order, which is logical for Hebrew.
    words = page.get_text("words", clip=pymupdf.Rect(rect))
    return " ".join(w[4] for w in words).replace("\t", " ")


def extract_tables(pdf, out_dir) -> None:
    """Write one TSV per table; columns rightmost first (as printed), rows top to bottom."""
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(pdf) as doc:
        for pno, page in enumerate(doc, 1):
            # lines_strict: the default strategy drops the milk table's header on p11.
            for k, table in enumerate(page.find_tables(strategy="lines_strict").tables, 1):
                lines = []
                for row in table.rows:
                    cells = [_cell_text(page, c) if c else "" for c in row.cells]
                    lines.append("\t".join(reversed(cells)))
                (out_dir / f"p{pno:02d}-t{k}.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_tables(out_dir) -> dict[str, list[list[str]]]:
    """Read TSVs back as {'p11-t1': rows}, keyed by file stem."""
    result = {}
    for f in sorted(pathlib.Path(out_dir).glob("p*-t*.tsv")):
        result[f.stem] = [line.split("\t") for line in f.read_text(encoding="utf-8").splitlines()]
    return result


def render_pages(pdf, out_dir, dpi=130) -> None:
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(pdf) as doc:
        for pno, page in enumerate(doc, 1):
            page.get_pixmap(dpi=dpi).save(out_dir / f"p{pno:02d}.png")


if __name__ == "__main__":
    src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "source")
    pdf = src / "kashrut-abroad-2024.pdf"
    extract_raw(pdf, src / "guide.raw.txt")
    extract_tables(pdf, src / "tables")
    render_pages(pdf, src / "pages")
