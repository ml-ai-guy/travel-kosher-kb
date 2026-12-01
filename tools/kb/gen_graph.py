"""Generate the territory and category entries of the bundle from the tables in tools/data.

Territories: `global`; the continents of continents.tsv (UN M49, Antarctica apart); the groups the guide
rules on (groups.tsv); one entry per ISO 3166-1 country (pycountry), Hebrew name from CLDR (Babel).
Categories: categories.tsv. Output is deterministic: the same tables give the same files.
"""

import hashlib
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import pycountry
from babel import Locale

from kb.entries import GENERATED_AT, GENERATED_BY, entry_files, generated_by

# The generator's own mark: it writes, overwrites and removes only files carrying it.
GEN_BY = f"{GENERATED_BY} (gen-graph)"
GENERATED = f'{{by: "{GEN_BY}", at: "{GENERATED_AT}"}}'
ISO_SOURCE = {
    "id": "iso-3166",
    "title": "ISO 3166-1 via pycountry and CLDR via Babel",
    "resource": "https://www.iso.org/iso-3166-country-codes.html",
}
M49_SOURCE = {
    "id": "un-m49",
    "title": "UN M49 regions; Hebrew names from CLDR via Babel",
    "resource": "https://unstats.un.org/unsd/methodology/m49/",
}
# Israel is in no continent and has no parent at all (R25): the guide rules on travel abroad, so no ruling,
# `-global` included, may reach Israel through the graph.
NO_PARENT = {"IL"}
# Antarctica is in no continent either; it links straight to global.
NO_CONTINENT = {"AQ"} | NO_PARENT
# Stem prefixes kept for other entry types; no territory or category may start with one.
RESERVED_PREFIXES = ("guide-", "fish-", "ingredient-", "symbol-", "brand-", "product-")


@dataclass
class Node:
    stem: str
    title: str
    he: str
    kind: str  # global | continent | group | country | category
    page: str = ""
    parents: list[str] = field(default_factory=list)
    aliases: list[str] = field(default_factory=list)
    alpha2: str = ""
    members: list[str] = field(default_factory=list)  # groups and continents: direct member stems
    note: str = ""  # groups and categories: an extra summary sentence from the table
    see_also: list[str] = field(default_factory=list)  # categories: related categories, not parents


@dataclass
class BuiltGraph:
    territories: dict[str, Node]
    categories: dict[str, Node]
    continents: list[str]
    groups: list[str]
    countries: dict[str, str]  # alpha2 -> stem


def slug(name: str) -> str:
    name = unicodedata.normalize("NFKD", name)
    name = "".join(c for c in name if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _rows(path: Path) -> list[dict[str, str]]:
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    head = lines[0].split("\t")
    out = []
    for n, ln in enumerate(lines[1:], 2):
        cells = ln.split("\t")
        if len(cells) != len(head):
            raise ValueError(f"{path.name}:{n}: {len(cells)} cells, expected {len(head)}")
        out.append(dict(zip(head, (c.strip() for c in cells))))
    return out


def _list(cell: str, sep: str = ";") -> list[str]:
    return [x.strip() for x in cell.split(sep) if x.strip()]


def _dedupe(items) -> list[str]:
    seen, out = set(), []
    for x in items:
        if x and x.casefold() not in seen:
            seen.add(x.casefold())
            out.append(x)
    return out


def country_stems(data: Path) -> dict[str, str]:
    over = {r["alpha2"]: r["stem"] for r in _rows(Path(data) / "country-stems.tsv")}
    return {c.alpha_2: over.get(c.alpha_2) or slug(getattr(c, "common_name", None) or c.name)
            for c in pycountry.countries}


def _ancestors(nodes: dict[str, Node], stem: str) -> set[str]:
    out, todo = set(), list(nodes[stem].parents)
    while todo:
        p = todo.pop()
        if p not in out:
            out.add(p)
            todo.extend(nodes[p].parents)
    return out


def build(data) -> BuiltGraph:
    data = Path(data)
    he_names = Locale("he").territories
    stems = country_stems(data)
    titles = {r["alpha2"]: r["title"] for r in _rows(data / "country-stems.tsv")}
    extra = {r["alpha2"]: _list(r["aliases"]) for r in _rows(data / "country-aliases.tsv")}
    known = set(stems)
    for code in list(titles) + list(extra):
        if code not in known:
            raise ValueError(f"unknown ISO 3166-1 code {code}")

    terr: dict[str, Node] = {}
    cats: dict[str, Node] = {}

    def add(node: Node, into: dict[str, Node]):
        """Territory and category stems share one ID space."""
        if node.stem in terr or node.stem in cats:
            raise ValueError(f"duplicate stem {node.stem}")
        into[node.stem] = node

    add(Node("global", "Global", "חו״ל", "global",
             aliases=["abroad", "outside Israel", "חוץ לארץ", "בחו״ל", "à l'étranger", "en el extranjero",
                      "im Ausland"]), terr)

    continent_of: dict[str, str] = {}
    continents = []
    for r in _rows(data / "continents.tsv"):
        add(Node(r["stem"], r["en"], r["he"], "continent", r["page"], ["global"], _list(r["aliases"])), terr)
        continents.append(r["stem"])
        for code in _list(r["members"], " "):
            if code not in known:
                raise ValueError(f"continents.tsv: unknown code {code}")
            if code in continent_of:
                raise ValueError(f"{code} is in both {continent_of[code]} and {r['stem']}")
            continent_of[code] = r["stem"]
    missing = known - set(continent_of) - NO_CONTINENT
    if missing:
        raise ValueError(f"no continent for {sorted(missing)}")

    groups, group_members = [], {}
    for r in _rows(data / "groups.tsv"):
        add(Node(r["stem"], r["en"], r["he"], "group", r["page"], _list(r["parents"], " "),
                 _list(r["aliases"]), note=r.get("note", "")), terr)
        groups.append(r["stem"])
        group_members[r["stem"]] = _list(r["members"], " ")
    for g in groups:
        for p in terr[g].parents:
            if p not in terr or terr[p].kind == "country":
                raise ValueError(f"group {g}: unknown parent {p}")
            terr[p].members.append(g)
        for code in group_members[g]:
            if code not in known:
                raise ValueError(f"groups.tsv {g}: unknown code {code}")

    countries = {}
    for c in pycountry.countries:
        code = c.alpha_2
        title = titles.get(code) or getattr(c, "common_name", None) or c.name
        he = he_names.get(code)
        if not he:
            raise ValueError(f"no Hebrew name for {code}")
        # CLDR adds a parenthetical to a few names ("הונג קונג (אזור מנהלי מיוחד של סין)"): keep the short name.
        he = re.sub(r"\s*\([^)]*\)$", "", he)
        # pycountry's inverted forms ("Korea, Republic of") are not names anyone types.
        names = [n for n in (title, c.name, getattr(c, "common_name", ""), getattr(c, "official_name", ""))
                 if "," not in n]
        node = Node(stems[code], title, he, "country", alpha2=code,
                    aliases=_dedupe([n for n in names if n != title] + extra.get(code, []) + [c.alpha_3]))
        add(node, terr)
        countries[code] = node.stem

    for code, stem in countries.items():
        direct = [g for g in groups if code in group_members[g]]
        if code in NO_PARENT:
            if direct:
                raise ValueError(f"{code} has no parent but is listed in {direct}")
            continue
        terr[stem].parents = direct
        reached = set().union(*(_ancestors(terr, g) | {g} for g in direct)) if direct else set()
        cont = continent_of.get(code, "global")
        if cont not in reached:
            terr[stem].parents = direct + [cont]
        for g in direct:
            if g in set().union(*(_ancestors(terr, h) for h in direct if h != g)):
                raise ValueError(f"{code}: listed in {g} and in a narrower group inside it")
        reached = set().union(*(_ancestors(terr, p) | {p} for p in terr[stem].parents))
        if len(reached & set(continents)) != (0 if code in NO_CONTINENT else 1):
            raise ValueError(f"{code} reaches continents {sorted(reached & set(continents))}")
        for p in terr[stem].parents:
            terr[p].members.append(stem)

    for r in _rows(data / "categories.tsv"):
        add(Node(r["stem"], r["en"], r["he"], "category", r["page"], _list(r["parent"], " "),
                 _list(r["aliases"]), note=r.get("note", ""), see_also=_list(r.get("see_also", ""), " ")), cats)
    for n in cats.values():
        for p in n.parents:
            if p not in cats:
                raise ValueError(f"category {n.stem}: unknown parent {p}")
        for p in n.see_also:
            if p not in cats:
                raise ValueError(f"category {n.stem}: unknown see-also {p}")
            cats[p].members.append(n.stem)

    for s in list(terr) + list(cats):
        if s.startswith(RESERVED_PREFIXES) or s != slug(s):
            raise ValueError(f"bad stem {s}")
    return BuiltGraph(terr, cats, continents, groups, countries)


# ---------------------------------------------------------------- rendering


_PLAIN = re.compile(r"[A-Za-z][A-Za-z0-9 .'()-]*")
# Plain words YAML (1.1, as PyYAML reads it) turns into a boolean or null; they must be quoted.
_YAML_WORDS = {"y", "n", "yes", "no", "on", "off", "true", "false", "null"}


def _q(s: str) -> str:
    plain = _PLAIN.fullmatch(s) and not s.endswith(" ") and s.lower() not in _YAML_WORDS
    return s if plain else json.dumps(s, ensure_ascii=False)


def _flow(source: dict) -> str:
    """One `sources` item as a YAML flow mapping; title and resource always quoted."""
    def value(k, v):
        return json.dumps(v, ensure_ascii=False) if k in ("title", "resource") else _q(v)

    return "{" + ", ".join(f"{k}: {value(k, v)}" for k, v in source.items()) + "}"


def _join(names: list[str]) -> str:
    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def _guide_source(page: str, digest: str) -> dict:
    return {"id": "guide-2024", "title": f"כשרות בחו״ל, 2024 edition, page {page}",
            "resource": f"urn:sha256:{digest}"}


def _titles(nodes: dict[str, Node], stems) -> list[str]:
    return sorted((nodes[s].title for s in stems), key=str.casefold)


def _describe(g: BuiltGraph, n: Node) -> tuple[str, str]:
    """(description, summary sentence)."""
    T = g.territories
    if n.kind == "country" and not n.parents:
        return (f"{n.title} is outside this knowledge base: the guide does not rule on {n.title}.",
                f"{n.title} (ISO 3166-1 code {n.alpha2}) has no broader territory. The guide rules on keeping "
                f"kosher and Shabbat abroad (חו״ל) and does not rule on {n.title}; no ruling in this knowledge "
                f"base applies in {n.title}, including rulings filed under global, which means abroad.")
    if n.kind == "country":
        return ("Country; links to the groups whose rulings apply here.",
                f"{n.title} (ISO 3166-1 code {n.alpha2}) sits under these broader territories: "
                f"{_join(_titles(T, n.parents))}.")
    if n.kind == "group":
        subgroups = [m for m in n.members if T[m].kind == "group"]
        countries = [m for m in n.members if T[m].kind == "country"]
        parts = _titles(T, countries) + [f"the countries of {t}" for t in _titles(T, subgroups)]
        note = f" {n.note}" if n.note else ""
        return (f"The group {n.title} as the guide uses it, with the countries it contains.",
                f"{n.title} is a group of countries that the guide rules on together (page {n.page}); "
                f"it contains {_join(parts)}.{note}")
    if n.kind == "continent":
        named = f", named by the guide on page {n.page}" if n.page else ""
        return (f"The continent {n.title}, the broadest territory below global for its countries.",
                f"{n.title} is a continent (UN M49 region{named}); a country links here directly "
                f"unless one of its groups already sits inside {n.title}.")
    if n.kind == "global":
        return ("Abroad: everywhere outside Israel, the top of the territory graph.",
                "Global means abroad (חו״ל): every place outside Israel. It is the top of the territory graph: a "
                "ruling filed under global applies in every place outside Israel unless a more specific ruling "
                "overrides it. Israel is not under global, and the guide does not rule on Israel.")
    under = f" under {g.categories[n.parents[0]].title.lower()}" if n.parents else ""
    return (f"The product or topic category {n.title.lower()}{under}, which rulings are filed by.",
            f"{n.title} is a category{under} that rulings are filed by; the guide discusses it on page "
            f"{n.page}." + (f" {n.note}" if n.note else ""))


def _sources(n: Node, digest: str) -> list[dict]:
    if n.kind == "country":
        return [ISO_SOURCE]
    if n.kind in ("global", "continent"):
        return ([_guide_source(n.page, digest)] if n.page else []) + [M49_SOURCE]
    return [_guide_source(n.page, digest)]


def render(g: BuiltGraph, n: Node, digest: str) -> str:
    description, summary = _describe(g, n)
    if n.kind == "country":
        tags = ["territory", "country", f"iso-{n.alpha2.lower()}"]
    elif n.kind == "category":
        tags = ["category"]
    else:
        tags = ["territory", "group"]
    lines = [
        "---",
        f"type: {'Category' if n.kind == 'category' else 'Territory'}",
        f"title: {_q(n.title)}",
        f"description: {_q(description)}",
        f"tags: [{', '.join(tags)}]",
        "status: draft",
        f"generated: {GENERATED}",
        "sources:",
        *(f"  - {_flow(s)}" for s in _sources(n, digest)),
        "---",
        summary,
        "",
        f"Also known as: {', '.join(_dedupe([n.he, n.title] + n.aliases))}",
    ]
    if n.parents:
        nodes = g.categories if n.kind == "category" else g.territories
        heading = "Broader category" if n.kind == "category" else "Broader territory"
        lines += ["", f"## {heading}", ""]
        for p in sorted(n.parents, key=lambda s: nodes[s].title.casefold()):
            lines.append(f"- [{nodes[p].title}]({p}.md)")
    if n.see_also:
        lines += ["", "## See also", ""]
        lines += [f"- [{g.categories[s].title}]({s}.md)" for s in n.see_also]
    return "\n".join(lines) + "\n"


def write_bundle(data, out_root, pdf) -> None:
    g = build(data)
    digest = hashlib.sha256(Path(pdf).read_bytes()).hexdigest()
    out_root = Path(out_root)
    folders = (("territories", "Territories", g.territories), ("categories", "Categories", g.categories))
    # Check every target before writing anything, so a refusal leaves the bundle as it was.
    for folder, _, nodes in folders:
        for stem in nodes:
            target = out_root / folder / f"{stem}.md"
            if target.exists() and generated_by(target) != GEN_BY:
                raise ValueError(f"{target}: exists and was not written by gen-graph; refusing to overwrite")
    for folder, heading, nodes in folders:
        d = out_root / folder
        d.mkdir(parents=True, exist_ok=True)
        for f in entry_files(d):
            if f.stem not in nodes and generated_by(f) == GEN_BY:
                f.unlink()
        index = [f"# {heading}", ""]
        for n in sorted(nodes.values(), key=lambda n: (n.title.casefold(), n.stem)):
            (d / f"{n.stem}.md").write_text(render(g, n, digest), encoding="utf-8")
            index.append(f"* [{n.title}]({n.stem}.md) - {_describe(g, n)[0]}")
        (d / "index.md").write_text("\n".join(index) + "\n", encoding="utf-8")


def membership_markdown(g: BuiltGraph) -> str:
    T = g.territories
    out = []
    for s in g.groups:
        n = T[s]
        members = sorted((T[m] for m in n.members), key=lambda m: m.title.casefold())
        listed = ", ".join(f"{m.title} ({m.alpha2})" if m.kind == "country" else f"the group {m.title}"
                           for m in members)
        out.append(f"- **{n.title}** (`{s}`, \"{n.he}\", page {n.page}; inside {_join(_titles(T, n.parents))}): "
                   f"{listed}.")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0] if argv else "..")
    if len(argv) > 1 and argv[1] == "--membership":
        print(membership_markdown(build(root / "tools" / "data")), end="")
        return 0
    write_bundle(root / "tools" / "data", root / "bundle", root / "source" / "kashrut-abroad-2024.pdf")
    return 0


if __name__ == "__main__":
    sys.exit(main())
