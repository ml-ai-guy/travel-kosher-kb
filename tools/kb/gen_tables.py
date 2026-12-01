"""Generate Ruling entries from the guide's tables and one FishSpecies entry per row of the fish table.

Tables are read from `source/guide.txt` (rows one per line, cells separated by ` | `, header first).
`tools/data/table-map.tsv` says, for every row of every table, what it becomes:

- kind `row`: a new ruling `<category>-<territory>` for each territory listed (`global` when none);
- kind `more`: the row is added to the ruling(s) an earlier row already made (a continuation row, or the
  same utensil in a second kashering table);
- kind `fish`: a new FishSpecies entry `stem`; kind `fish-more`: added to that entry (a wrapped line);
- kind `skip`: not a row of the table (an extraction sliver).

Two rows giving one name without `more` is an error, and so is a table row missing from the map.
English summaries come from `tools/data/table-summaries.tsv`; nothing under `## Ruling` is written by hand.

Where the guide's prose rules on a category and territory that a table row already made, the prose sentences
are listed in `tools/data/table-extra-lines.tsv` (stem, page, text) and appended under `## Ruling` after the
table cells, so one ruling (or FishSpecies entry) holds both; the entry then cites every page it quotes. The `background` column of
`table-map.tsv` names guide sections (stems under `bundle/guides/`) linked under `## Background`.
When a row is shared by several rulings but their prose lines differ, `tools/data/table-extra-summaries.tsv`
(stem, description, summary, aka) gives one ruling its own description (replacing the row's), a summary
sentence added after the row's, and more aliases.
"""

import hashlib
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from kb.entries import GENERATED_AT, GENERATED_BY, entry_files, load_entry, parse_entry
from kb.extract import read_pages
from kb.gen_graph import _dedupe, _flow, _guide_source, _q, _rows

# name -> (page, header line, kind). A `pipe` table runs from its header over every following line holding
# a cell separator; a `list` table runs from its header line to the next list header or the page number.
TABLES = {
    "bread": (10, "המדינה | הלחם הכשר | הערות", "pipe"),
    "milk": (11, "שם המדינה / האזור |", "pipe"),
    "alcohol-kosher": (18, "כשר ללא השגחה", "list"),
    "alcohol-supervision": (18, "חייב השגחה", "list"),
    "fish-21": (21, "שם הדג | שם באנגלית | שם בספרדית | הערות", "pipe"),
    "fish-22": (22, "שם הדג | שם באנגלית | שם בספרדית | הערות", "pipe"),
    "fish-23": (23, "שם הדג | שם באנגלית | שם בספרדית | הערות", "pipe"),
    "kashering-types": (29, "סוג הכלי | האם ניתן להכשיר?", "pipe"),
    "kashering-practice": (29, "הכלי / הציוד | דרך ההכשרה | הערות", "pipe"),
    "kashering-practice-30": (30, "הכלי / הציוד | איך מכשירים | הערות", "pipe"),
}
# The milk table's header is one cell spanning both columns; it is not repeated over the cells.
NO_HEADER = {"milk"}
KINDS = {"row", "more", "fish", "fish-more", "skip"}
# Extra tags per table.
TABLE_TAGS = {
    "bread": ["pat-akum"],
    "milk": ["chalav-stam"],
    "alcohol-kosher": ["kosher-without-supervision"],
    "alcohol-supervision": ["needs-supervision"],
    "kashering-types": ["kashering"],
    "kashering-practice": ["kashering"],
    "kashering-practice-30": ["kashering"],
}
# Territory titles read after "in the".
_THE = ("United ", "European ", "Far East", "Netherlands", "Philippines", "Czech ", "Dominican ",
        "Central African", "Democratic ", "Republic ", "Bahamas", "Gambia", "Maldives", "Marshall ",
        "Solomon ", "Comoros", "Palestinian ", "Falkland ", "Cayman ")
FOOT = "[^guide-2024]"
# Entry kind -> the bundle folder gen-tables writes it to.
FOLDERS = {"Ruling": "rulings", "FishSpecies": "fish"}
# The generator's own mark: it writes, overwrites and removes only files carrying it.
GEN_BY = f"{GENERATED_BY} (gen-tables)"
GEN_GENERATED = f'{{by: "{GEN_BY}", at: "{GENERATED_AT}"}}'
# The p21 caveat that ends every fish summary.
FISH_CAVEAT = ("A fish's name never guarantees that it is kosher, so check the fish itself for fins and scales; "
               "the guide's list covers fresh fish only.")


def split_cells(line: str) -> list[str]:
    return [c.strip() for c in line.split("|")]


def read_tables(guide: Path) -> dict[str, dict]:
    """{table name: {page, header cells, rows (cell lists)}} from the reference text."""
    pages = read_pages(guide)
    out = {}
    for name, (page, header, kind) in TABLES.items():
        lines = [l.strip() for l in pages[page].splitlines()]
        try:
            at = lines.index(header)
        except ValueError:
            raise ValueError(f"table {name}: header not found on page {page}") from None
        rows = []
        for l in lines[at + 1:]:
            if kind == "pipe":
                if "|" not in l:
                    break
                rows.append(split_cells(l))
            else:
                if not l or l.isdigit() or any(l == h for p, h, k in TABLES.values() if p == page and k == "list"):
                    break
                rows.append([l])
        header_cells = [] if name in NO_HEADER else split_cells(header) if kind == "pipe" else [header]
        out[name] = {"page": page, "header": header_cells, "rows": rows, "kind": kind}
    return out


def footnotes(pages: dict[int, str], page: int, numbers: list[str]) -> list[str]:
    lines = [l.strip() for l in pages[page].splitlines()]
    out = []
    for n in numbers:
        found = [l for l in lines if l.startswith(f"{n} ") and "|" not in l]
        if len(found) != 1:
            raise ValueError(f"footnote {n} on page {page}: found {len(found)} lines")
        out.append(found[0])
    return out


@dataclass
class Part:
    table: str
    row: int
    cells: list[str]
    header: list[str]
    page: int
    notes: list[str] = field(default_factory=list)


@dataclass
class Planned:
    stem: str
    kind: str  # Ruling | FishSpecies
    category: str
    territory: str
    table: str
    parts: list[Part] = field(default_factory=list)
    extra: list[tuple[int, str]] = field(default_factory=list)
    background: list[str] = field(default_factory=list)

    @property
    def page(self) -> int:
        return self.parts[0].page

    @property
    def pages(self) -> list[int]:
        return sorted({*(part.page for part in self.parts), *(n for n, _ in self.extra)})


def plan_rulings(rows: list[dict], tables: dict, pages=None) -> dict[str, Planned]:
    """Turn table-map rows into planned entries, in map order; raise on any gap or clash."""
    seen = set()
    plan: dict[str, Planned] = {}
    for r in rows:
        table, kind = r["table"], r["kind"]
        if table not in tables:
            raise ValueError(f"table-map: unknown table {table}")
        if kind not in KINDS:
            raise ValueError(f"table-map: {table} row {r['row']}: unknown kind {kind}")
        n = int(r["row"])
        if (table, n) in seen:
            raise ValueError(f"table-map: {table} row {n} mapped twice")
        seen.add((table, n))
        t = tables[table]
        if not 1 <= n <= len(t["rows"]):
            raise ValueError(f"table-map: {table} has no row {n}")
        if str(t["page"]) != r["page"]:
            raise ValueError(f"table-map: {table} row {n}: page {r['page']}, table is on page {t['page']}")
        if kind == "skip":
            continue
        if r.get("footnotes") and pages is None:
            raise ValueError(f"table-map: {table} row {n} cites footnotes but no guide pages were given")
        notes = footnotes(pages, t["page"], r["footnotes"].split()) if r.get("footnotes") else []
        part = Part(table, n, t["rows"][n - 1], t["header"], t["page"], notes)
        if kind in ("fish", "fish-more"):
            names = [r["stem"]]
            if not re.fullmatch(r"fish-[a-z0-9]+(-[a-z0-9]+)*", r["stem"]):
                raise ValueError(f"table-map: bad fish stem {r['stem']}")
        else:
            names = [f"{r['category']}-{x}" for x in (r["territories"].split() or ["global"])]
        background = (r.get("background") or "").split()
        for stem in names:
            if kind in ("more", "fish-more"):
                if stem not in plan:
                    raise ValueError(f"table-map: {table} row {n}: 'more' but no earlier {stem}")
                plan[stem].parts.append(part)
                plan[stem].background += [b for b in background if b not in plan[stem].background]
                continue
            if stem in plan:
                first = plan[stem].parts[0]
                raise ValueError(f"table-map: {table} row {n} and {first.table} row {first.row} both make {stem}")
            if kind == "fish":
                plan[stem] = Planned(stem, "FishSpecies", "fish", "", table, [part])
            else:
                plan[stem] = Planned(stem, "Ruling", r["category"], stem[len(r["category"]) + 1:], table, [part])
            plan[stem].background = list(background)
    missing = [f"{name} row {i}" for name, t in tables.items() for i in range(1, len(t["rows"]) + 1)
               if (name, i) not in seen]
    if missing:
        raise ValueError(f"table rows not mapped in table-map.tsv: {', '.join(missing)}")
    return plan


# ---------------------------------------------------------------- rendering


def _ruling_lines(p: Planned) -> list[str]:
    """Each cell on its own line, as a list item under its column header when the table has one."""
    blocks = []
    for part in p.parts:
        lines = []
        for i, cell in enumerate(part.cells):
            if not cell or cell == "-":
                continue
            if part.header and i < len(part.header) and part.header[i]:
                lines += [f"- {part.header[i]}", f"  - {cell}"]
            else:
                lines.append(f"- {cell}")
        if lines:
            blocks.append(lines)
    if not blocks:
        raise ValueError(f"{p.stem}: every table cell is empty")
    out = []
    for b in blocks:
        out += b + [""]
    notes = [n for part in p.parts for n in part.notes]
    for n in notes:
        out += [n, ""]
    out = out[:-1]
    out[-1] += FOOT
    if p.extra:
        for _, text in p.extra:
            out += ["", text]
        out[-1] += FOOT
    return out


def _pages_text(pages: list[int]) -> str:
    """'11', '11–12' (a run), '16, 18'."""
    runs: list[list[int]] = []
    for n in sorted(pages):
        if runs and n == runs[-1][-1] + 1:
            runs[-1].append(n)
        else:
            runs.append([n])
    return ", ".join(str(r[0]) if len(r) == 1 else f"{r[0]}–{r[-1]}" for r in runs)


def _aka_names(line: str, title: str) -> list[str]:
    """Split a node's 'Also known as' line (Hebrew name, title, aliases; see gen_graph.render). The Hebrew
    name and the title may hold commas ("כלי חרס, חרסינה ופורצלן", "Earthenware, china and porcelain"), so
    they are cut out by position rather than split."""
    at = line.find(", " + title)
    end = at + 2 + len(title)
    if at < 0 or (end < len(line) and not line.startswith(", ", end)):
        return [x.strip() for x in line.split(",")]
    rest = [x.strip() for x in line[end:].split(",") if x.strip()]
    return [line[:at].strip(), title, *rest]


def _node(root: Path, folder: str, stem: str) -> tuple[str, str, list[str], list[str]]:
    """(title, Hebrew name, aliases, broader stems) of a territory or category entry."""
    e = load_entry(root / folder / f"{stem}.md")
    aka = re.search(r"^Also known as: (.*)$", e.sections[""], re.M)
    names = _aka_names(aka.group(1), e.meta["title"]) if aka else []
    heading = "Broader category" if folder == "categories" else "Broader territory"
    return e.meta["title"], (names[0] if names else ""), names, [x.stem for x in e.links.get(heading, [])]


def _category_ancestors(root: Path, stem: str) -> list[str]:
    out, todo = [], [stem]
    while todo:
        for p in _node(root, "categories", todo.pop())[3]:
            if p not in out:
                out.append(p)
                todo.append(p)
    return out


def _in(title: str) -> str:
    return f"in the {title}" if title.startswith(_THE) else f"in {title}"


def _front(kind: str, title, description, tags, pages: list[int], digest, extra: dict) -> list[str]:
    source = _guide_source(_pages_text(pages), digest)
    if len(pages) > 1:
        source["title"] = source["title"].replace(" page ", " pages ")
    return [
        "---",
        f"type: {kind}",
        f"title: {_q(title)}",
        f"description: {_q(description)}",
        f"tags: [{', '.join(tags)}]",
        "status: draft",
        f"generated: {GEN_GENERATED}",
        "sources:",
        f"  - {_flow(source)}",
        *(f"{k}: {v}" for k, v in extra.items()),
        "---",
    ]


@dataclass
class Summaries:
    rows: dict  # (table, row) -> line of table-summaries.tsv
    own: dict  # stem -> line of table-extra-summaries.tsv


def _texts(p: Planned, summaries: Summaries) -> tuple[str, str, list[str], str]:
    """(description, summary, extra aliases, title) for an entry from its rows in table-summaries.tsv, then
    from its own line in table-extra-summaries.tsv."""
    rows = [summaries.rows.get((part.table, part.row), {}) for part in p.parts]
    own = summaries.own.get(p.stem)
    if own:
        rows = [{**own, "summary": ""}, *rows, {"summary": own["summary"], "aka": own["aka"]}]
    description = next((r["description"] for r in rows if r.get("description")), "")
    summary = " ".join(r["summary"] for r in rows if r.get("summary"))
    title = next((r["title"] for r in rows if r.get("title")), "")
    aka = [x.strip() for r in rows for x in r.get("aka", "").split(";") if x.strip()]
    if not description or not summary:
        raise ValueError(f"{p.stem}: no description or summary in table-summaries.tsv")
    return description, summary, aka, title


def render_ruling(p: Planned, bundle: Path, summaries: Summaries, digest: str) -> str:
    cat_title, cat_he, cat_names, _ = _node(bundle, "categories", p.category)
    ter_title, ter_he, ter_names, _ = _node(bundle, "territories", p.territory)
    glob = p.territory == "global"
    title = f"{cat_title}, abroad" if glob else f"{cat_title} {_in(ter_title)}"
    description, summary, aka, _ = _texts(p, summaries)
    tags = _dedupe([p.category, p.territory, *_category_ancestors(bundle, p.category),
                    *TABLE_TAGS.get(p.table, [])])
    also = _dedupe([cat_he, cat_title, *cat_names, *([] if glob else [ter_he, ter_title, *ter_names[:3]]), *aka])
    lines = _front("Ruling", title, description, tags, p.pages, digest,
                   {"category": p.category, "territory": p.territory})
    lines += [
        f"English summary (not the ruling): {summary}",
        "",
        f"Also known as: {', '.join(also)}",
        "",
        "## Ruling",
        "",
        *_ruling_lines(p),
        "",
        "## Applies to",
        "",
        f"- [{ter_title}](../territories/{p.territory}.md)",
        f"- [{cat_title}](../categories/{p.category}.md)",
        "",
    ]
    lines += _background(p, bundle)
    lines.append(f"{FOOT}: כשרות בחו״ל, עמ׳ {_pages_text(p.pages)}.")
    return "\n".join(lines) + "\n"


def _background(p: Planned, bundle: Path) -> list[str]:
    """The `## Background` section linking the entry's guide sections; none when it has none."""
    if not p.background:
        return []
    lines = ["## Background", ""]
    for stem in p.background:
        path = bundle / "guides" / f"{stem}.md"
        if not path.exists():
            raise ValueError(f"{p.stem}: background guide section {stem} does not exist")
        lines.append(f"- [{load_entry(path).meta['title']}](../guides/{stem}.md)")
    return lines + [""]


def _names(cell: str) -> list[str]:
    return [x.strip() for x in re.split(r"[,\\]", cell) if x.strip() and x.strip() != "-"]


def fish_title(p: Planned) -> str:
    return ", ".join(_names(p.parts[0].cells[1]))


def render_fish(p: Planned, summaries: Summaries, digest: str, bundle: Path) -> str:
    cells = p.parts[0].cells
    he, en, es = cells[0], cells[1], cells[2]
    description, summary, aka, title = _texts(p, summaries)
    title = title or fish_title(p)
    extra_es = [n for part in p.parts[1:] for c in part.cells for n in _names(c)]
    also = _dedupe([*_names(he), title, *aka, *_names(en), *_names(es), *extra_es])
    lines = _front("FishSpecies", title, description, ["fish", "kosher-fish"], p.pages, digest, {})
    lines += [
        f"English summary (not the ruling): {summary} {FISH_CAVEAT}",
        "",
        f"Also known as: {', '.join(also)}",
        "",
        "## Ruling",
        "",
        *_ruling_lines(p),
        "",
        "## Applies to",
        "",
        "- [Fish](../categories/fish.md)",
        "",
        *_background(p, bundle),
        f"{FOOT}: כשרות בחו״ל, עמ׳ {_pages_text(p.pages)}.",
    ]
    return "\n".join(lines) + "\n"


def generated_by(path: Path) -> str | None:
    """The `generated.by` of an entry file, or None when it has none or cannot be read."""
    try:
        g = load_entry(path).meta.get("generated")
    except ValueError:
        return None
    return g.get("by") if isinstance(g, dict) else None


def write_index(folder: Path, heading: str) -> None:
    items = []
    for f in entry_files(folder):
        meta = load_entry(f).meta
        title, description = meta["title"], meta["description"]
        items.append((title.casefold(), f.stem, f"* [{title}]({f.relative_to(folder).as_posix()}) - {description}"))
    lines = [f"# {heading}", "", *(x[2] for x in sorted(items))]
    (folder / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_tables(data, source, bundle) -> dict[str, Planned]:
    data, source, bundle = Path(data), Path(source), Path(bundle)
    digest = hashlib.sha256((source / "kashrut-abroad-2024.pdf").read_bytes()).hexdigest()
    pages = read_pages(source / "guide.txt")
    tables = read_tables(source / "guide.txt")
    plan = plan_rulings(_rows(data / "table-map.tsv"), tables, pages)
    for r in _rows(data / "table-extra-lines.tsv"):
        if r["stem"] not in plan:
            raise ValueError(f"table-extra-lines: {r['stem']} is not a ruling or fish entry made from a table")
        if not r["page"].isdigit() or int(r["page"]) not in pages:
            raise ValueError(f"table-extra-lines: {r['stem']}: bad page {r['page']}")
        plan[r["stem"]].extra.append((int(r["page"]), r["text"]))
    summaries = Summaries({(r["table"], int(r["row"])): r for r in _rows(data / "table-summaries.tsv")}, {})
    for r in _rows(data / "table-extra-summaries.tsv"):
        if r["stem"] not in plan:
            raise ValueError(f"table-extra-summaries: {r['stem']} is not a ruling or fish entry made from a table")
        summaries.own[r["stem"]] = r
    for (table, row) in summaries.rows:
        if table not in tables or not 1 <= row <= len(tables[table]["rows"]):
            raise ValueError(f"table-summaries: no {table} row {row}")
    for folder in FOLDERS.values():
        (bundle / folder).mkdir(parents=True, exist_ok=True)
    titles = {}
    # Render and validate every entry before writing any, so an error leaves the bundle untouched.
    pending: list[tuple[Path, str]] = []
    for p in plan.values():
        if p.kind == "FishSpecies":
            text = render_fish(p, summaries, digest, bundle)
        else:
            for node_folder, stem in (("categories", p.category), ("territories", p.territory)):
                if not (bundle / node_folder / f"{stem}.md").exists():
                    raise ValueError(f"{p.stem}: no {node_folder} entry {stem}")
            text = render_ruling(p, bundle, summaries, digest)
        folder = FOLDERS[p.kind]
        target = bundle / folder / f"{p.stem}.md"
        title = parse_entry(text, target).meta["title"]
        if target.exists() and generated_by(target) != GEN_BY:
            raise ValueError(f"{target}: exists and was not written by gen-tables; refusing to overwrite")
        if (folder, title) in titles:
            raise ValueError(f"{p.stem}: title {title!r} also used by {titles[(folder, title)]}")
        titles[(folder, title)] = p.stem
        pending.append((target, text))
    for target, text in pending:
        target.write_text(text, encoding="utf-8")
    for folder in FOLDERS.values():
        for f in entry_files(bundle / folder):
            if f.stem not in plan and generated_by(f) == GEN_BY:
                f.unlink()
    write_index(bundle / "rulings", "Rulings")
    write_index(bundle / "fish", "Fish species")
    return plan


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0] if argv else "..")
    plan = write_tables(root / "tools" / "data", root / "source", root / "bundle")
    fish = sum(p.kind == "FishSpecies" for p in plan.values())
    print(f"gen-tables: {len(plan) - fish} rulings, {fish} fish species")
    return 0


if __name__ == "__main__":
    sys.exit(main())
