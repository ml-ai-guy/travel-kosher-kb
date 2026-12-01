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
    if parts[0].strip():
        raise ValueError(f"{path}: text before the first page mark")
    pages = {}
    for n, body in zip(parts[1::2], parts[2::2]):
        if int(n) in pages:
            raise ValueError(f"{path}: duplicate page {int(n)}")
        pages[int(n)] = body
    return pages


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


def _rebuild(page, full, bbox):
    """Row rects from complete rows' columns, with the right-hand edges set by text extent."""
    n = len(full[0])
    # cells are left to right; column i spans edges[i]..edges[i + 1]
    edges = [full[0][0][0]] + [full[0][i][2] for i in range(n)]
    for i in range(n - 1):
        right = max(
            w[2]
            for cells in full
            for w in page.get_text("words", clip=pymupdf.Rect(cells[i]))
        )
        edges[i + 1] = max(right, edges[i]) + 1
    return [(edges[i], bbox[1], edges[i + 1], bbox[3]) for i in range(n)]


# The fish tables print four columns (Hebrew name, English name, Spanish name, notes), but on
# pages 21 and 22 the ruling between the first two is missing, so find_tables sees three.
_FISH_PAGES = (21, 22)


def _split_gap(page, table) -> float:
    """x of the widest text-free gap inside the table's rightmost column (all rows)."""
    # A row whose last cell is missing (None) is skipped; the reference column comes from a complete row.
    lasts = [row.cells[-1] for row in table.rows if row.cells[-1] is not None]
    ref = next((r.cells[-1] for r in table.rows[1:] if r.cells[-1] is not None), None)
    if ref is None:
        raise ValueError("no complete row to find the Hebrew and English name columns from")
    x0, x1 = ref[0], ref[2]
    covered = [False] * (int(x1) + 2)
    for cell in lasts:
        for w in page.get_text("words", clip=pymupdf.Rect(cell)):
            for x in range(int(w[0]), min(int(w[2]) + 1, len(covered))):
                covered[x] = True
    runs, start = [], None
    first = next((x for x in range(int(x0), int(x1)) if covered[x]), int(x1))  # skip the left margin
    for x in range(first, int(x1)):
        if not covered[x] and start is None:
            start = x
        if covered[x] and start is not None:
            runs.append((x - start, start, x))
            start = None
    width, a, b = max(runs, default=(0, 0, 0))
    if width < 8:
        raise ValueError("no clear gap between the Hebrew and English name columns")
    return (a + b) / 2


def extract_tables(pdf, out_dir) -> None:
    """Write one TSV per table; columns rightmost first (as printed), rows top to bottom."""
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(pdf) as doc:
        for pno, page in enumerate(doc, 1):
            # lines_strict: the default strategy drops the milk table's header on p11.
            for k, table in enumerate(page.find_tables(strategy="lines_strict").tables, 1):
                lines = []
                # Some rows come back with a missing cell and an over-wide neighbour. Rebuild
                # those from a complete row's column edges, except that long text can overflow
                # a cell's ruled edge, so move each internal edge to just right of the widest
                # text actually seen in the column to its left (across the complete rows).
                full = [r.cells for r in table.rows if None not in r.cells]
                split = _split_gap(page, table) if pno in _FISH_PAGES else None
                for row in table.rows:
                    rects = row.cells
                    if None in rects:
                        if not full or len(full[0]) != len(rects):
                            raise ValueError(f"p{pno} t{k}: row has a missing cell and no reference row")
                        rects = _rebuild(page, full, row.bbox)
                    if split is not None:
                        last = rects[-1]
                        rects = [*rects[:-1], (last[0], last[1], split, last[3]), (split, last[1], last[2], last[3])]
                    cells = [_cell_text(page, c) for c in rects]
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
