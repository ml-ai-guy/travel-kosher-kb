"""Territory and category graphs, the governing-ruling rule and the bundle graph check."""

import os
import re
import sys
from collections import deque
from pathlib import Path

from kb.entries import RULING_STATES, entry_files, is_hidden, load_entry


class CycleError(ValueError):
    def __init__(self, cycle: list[str]):
        super().__init__("cycle: " + " -> ".join(cycle))
        self.cycle = cycle


class Graph:
    def __init__(self, parents: dict[str, list[str]]):
        self.parents = parents

    @classmethod
    def from_entries(cls, entries, type_name: str, heading: str) -> "Graph":
        nodes = [e for e in entries if e.meta.get("type") == type_name]
        return cls({e.path.stem: [p.stem for p in e.links.get(heading, [])] for e in nodes})

    @property
    def nodes(self) -> set[str]:
        return set(self.parents)

    def _check_cycle(self, start: str) -> None:
        stack, on_path, done = [], set(), set()

        def visit(n):
            if n in done or n not in self.parents:
                return
            if n in on_path:
                raise CycleError(stack[stack.index(n):] + [n])
            on_path.add(n)
            stack.append(n)
            for p in self.parents[n]:
                visit(p)
            stack.pop()
            on_path.discard(n)
            done.add(n)

        visit(start)

    def ancestors(self, node: str) -> dict[str, int]:
        """Shortest distance from node to itself (0) and to every ancestor."""
        self._check_cycle(node)
        dist = {node: 0}
        queue = deque([node])
        while queue:
            n = queue.popleft()
            for p in self.parents.get(n, []):
                if p in self.parents and p not in dist:
                    dist[p] = dist[n] + 1
                    queue.append(p)
        return dist


def _splits(stem: str, categories, territories) -> list[tuple[str, str]]:
    return [(stem[:i], stem[i + 1:]) for i, ch in enumerate(stem)
            if ch == "-" and stem[:i] in categories and stem[i + 1:] in territories]


def split_ruling(stem: str, categories, territories) -> tuple[str, str]:
    found = _splits(stem, categories, territories)
    if not found:
        raise ValueError(f"{stem}: not a known <category>-<territory> name")
    if len(found) > 1:
        raise ValueError(f"{stem}: ambiguous split {found}")
    return found[0]


def _governing(category, territory, split_map, cat_graph, terr_graph):
    cat_anc = cat_graph.ancestors(category)
    terr_anc = terr_graph.ancestors(territory)
    cand = {}
    for stem, (c, t) in split_map.items():
        if c in cat_anc and t in terr_anc:
            cand[stem] = (cat_anc[c], terr_anc[t])

    def beats(a, b):
        return a[0] <= b[0] and a[1] <= b[1] and a != b

    gov = sorted(s for s, d in cand.items() if not any(beats(o, d) for o in cand.values()))
    broader = sorted((s for s in cand if s not in gov), key=lambda s: (sum(cand[s]), s))
    return gov, broader


def governing(category, territory, rulings, cat_graph, terr_graph) -> tuple[list[str], list[str]]:
    """(governing ruling stems, broader ruling stems) for a category in a territory."""
    cats, terrs = cat_graph.nodes, terr_graph.nodes
    split_map = {s: split_ruling(s, cats, terrs) for s in rulings}
    return _governing(category, territory, split_map, cat_graph, terr_graph)


def broader_rulings(stem, category, territory, split_map, cat_graph, terr_graph) -> list[str]:
    """The nearest rulings broader than `stem` (category in territory) on either graph."""
    others = {s: ct for s, ct in split_map.items() if s != stem}
    return _governing(category, territory, others, cat_graph, terr_graph)[0]


# Every file under bundle/ (index.md included) has a lowercase stem of letters, digits and hyphens.
# Hidden files (".DS_Store" and the like) are not part of the bundle and are not checked.
FILENAME = re.compile(r"[a-z0-9-]+\.md")

# A FishSpecies entry's broader ruling is the ruling for fish abroad.
FISH = ("fish", "global")


def coords(entry, split_map, categories, territories) -> tuple[str, str] | None:
    """The (category, territory) an entry's broader rulings are computed from, or None for other entries."""
    kind = entry.meta.get("type")
    if kind == "Ruling":
        return split_map.get(entry.path.stem)
    if kind == "FishSpecies" and FISH[0] in categories and FISH[1] in territories:
        return FISH
    return None


def _norm(path) -> str:
    return os.path.normpath(path)


def check_graph(root) -> tuple[list[str], list[tuple[str, str, list[str]]]]:
    root = Path(root)
    errors: list[str] = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and not is_hidden(p, root) and not FILENAME.fullmatch(p.name):
            errors.append(f"{p.relative_to(root)}: file name must match {FILENAME.pattern}")
    entries = []
    for p in entry_files(root):
        try:
            entries.append(load_entry(p))
        except ValueError as e:
            errors.append(str(e))

    def name(e):
        return str(e.path.relative_to(root))

    seen: dict[str, Path] = {}
    for e in entries:
        if e.id in seen:
            errors.append(f"{name(e)}: duplicate entry ID {e.id} (also {seen[e.id].relative_to(root)})")
        seen.setdefault(e.id, e.path)

    for e in entries:
        if e.meta.get("type") == "KosherSymbol" and e.meta.get("ruling_state") not in RULING_STATES:
            errors.append(f"{name(e)}: ruling_state must be one of {', '.join(RULING_STATES)}, not {e.meta.get('ruling_state')!r}")

    by_path = {_norm(e.path): e for e in entries}
    for e in entries:
        for heading, targets in e.links.items():
            if heading.startswith("Broader ") or heading == "Applies to":
                for t in targets:
                    if _norm(t) not in by_path:
                        errors.append(f"{name(e)}: unresolved link under '{heading}': {t.relative_to(root) if t.is_relative_to(root) else t}")
        for heading, want in (("Broader territory", "Territory"), ("Broader category", "Category")):
            for t in e.links.get(heading, []):
                target = by_path.get(_norm(t))
                if target is not None and target.meta.get("type") != want:
                    errors.append(f"{name(e)}: '{heading}' link {target.path.stem} is a {target.meta.get('type')}, not a {want}")

    cat_graph = Graph.from_entries(entries, "Category", "Broader category")
    terr_graph = Graph.from_entries(entries, "Territory", "Broader territory")
    files = {(e.meta.get("type"), e.path.stem): e for e in entries}
    cyclic = False
    for label, graph, type_name in (("category", cat_graph, "Category"), ("territory", terr_graph, "Territory")):
        reported = set()
        for n in sorted(graph.nodes):
            try:
                graph.ancestors(n)
            except CycleError as c:
                key = frozenset(c.cycle)
                if key not in reported:
                    reported.add(key)
                    cyclic = True
                    members = ", ".join(sorted({name(files[(type_name, n)]) for n in c.cycle}))
                    errors.append(f"{members}: cycle in {label} graph: {' -> '.join(c.cycle)}")

    split_map = {}
    cats, terrs = cat_graph.nodes, terr_graph.nodes
    for e in entries:
        if e.meta.get("type") != "Ruling":
            continue
        stem = e.path.stem
        try:
            c, t = split_ruling(stem, cats, terrs)
        except ValueError as err:
            errors.append(f"{name(e)}: {err}")
            continue
        split_map[stem] = (c, t)
        want = {_norm(files[("Category", c)].path), _norm(files[("Territory", t)].path)}
        got = {_norm(p) for p in e.links.get("Applies to", [])}
        if got != want:
            errors.append(f"{name(e)}: 'Applies to' links must be exactly {c} and {t}")

    ties: list[tuple[str, str, list[str]]] = []
    if not cyclic:
        for e in entries:
            ct = coords(e, split_map, cats, terrs)
            if ct is None:
                continue
            want = broader_rulings(e.path.stem, *ct, split_map, cat_graph, terr_graph)
            got = sorted(p.stem for p in e.links.get("Broader ruling", []))
            if got != want:
                errors.append(f"{name(e)}: 'Broader ruling' links {got} differ from the computed {want} "
                              "(run just link-rulings)")
        has_child = {p for ps in terr_graph.parents.values() for p in ps}
        countries = sorted(terrs - has_child)
        for category in sorted(cats):
            for country in countries:
                gov, _ = _governing(category, country, split_map, cat_graph, terr_graph)
                if len(gov) >= 2:
                    ties.append((category, country, gov))
    return errors, ties


def write_ties(path: Path, ties) -> None:
    lines = [
        "# Ties between equally specific rulings",
        "",
        "A tie is a category and country where two or more rulings are equally specific, "
        "so neither is more specific than the other. Both are returned and the pair is "
        "reported here for the team to resolve.",
        "",
    ]
    lines += [f"- {c} · {t}: {', '.join(s)}" for c, t, s in ties] or ["No ties."]
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0] if argv else ".")
    errors, ties = check_graph(root / "bundle")
    write_ties(root / "eval" / "ties.md", ties)
    for m in errors:
        print(m)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
