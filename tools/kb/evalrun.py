"""Retrieval test: ask the published instance every question in eval/questions.tsv and write eval/results.md.

The instance is reached over MCP streamable HTTP with plain JSON-RPC calls. KB_MCP_URL overrides the test
instance below; KB_MCP_TOKEN, when set, is sent as a bearer token (the test instance needs none).
"""

import csv
import datetime
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

import httpx

from kb.entries import entry_id

DEFAULT_URL = "https://graphrag-travel-kosher.us-east.true-mcp.com/mcp"
TOP_K = 10  # results asked for and ranked
HIT = 5  # a question counts as a hit when the expected entry is in the top HIT
KINDS = ("hebrew", "english", "lookup", "keyword")


@dataclass(frozen=True)
class Tool:
    label: str
    name: str
    extra: tuple = ()

    def args(self, question: str) -> dict:
        size = "limit" if self.name == "search_entities" else "top_k" if self.name == "hybrid_search" else "max_results"
        key = "request" if self.name == "get_context" else "query"
        return {key: question, size: TOP_K, **dict(self.extra)}


TOOLS = (
    Tool("hybrid_search", "hybrid_search"),
    Tool("search_entities", "search_entities"),
    Tool("query_kb naive", "query_knowledge_base", (("mode", "naive"), ("context_only", True))),
    Tool("query_kb default", "query_knowledge_base", (("context_only", True),)),
)


@dataclass
class Question:
    id: str
    kind: str
    question: str
    expected: list[str]  # entry IDs; any one of them counts; empty when the guide has no ruling


@dataclass
class Row:
    question: Question
    ranks: dict[str, int | None] = field(default_factory=dict)
    top: dict[str, list[str]] = field(default_factory=dict)
    errors: dict[str, str] = field(default_factory=dict)


def read_questions(path) -> list[Question]:
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    return [Question(r["id"], r["kind"], r["question"],
                     [entry_id(s) for s in (r["expected_stem"] or "").split("|") if s]) for r in rows]


def doc_id(result_id: str) -> str:
    """The entry ID of a search result: chunk IDs end in ':<n>', graph entities start with 'entity:'."""
    return result_id.removeprefix("entity:").split(":", 1)[0]


def ids_from(reply: dict) -> list[str]:
    """Entry IDs in the order a tool returned them, each once."""
    raw = [r["id"] for r in reply.get("results", [])]  # hybrid_search
    raw += [e["id"] for e in reply.get("entities", [])]  # search_entities
    sources = reply.get("sources", {})  # query_knowledge_base: chunks first, then graph entities
    raw += [c.get("document_id") or c["id"] for c in sources.get("chunks", [])]
    raw += [e["name"] for e in sources.get("entities", [])]
    return list(dict.fromkeys(doc_id(i) for i in raw))


def score(expected_id: str, returned_ids: list[str]) -> int | None:
    """1-based rank of the expected entry among the returned IDs, or None."""
    want = expected_id.upper()
    return next((i for i, r in enumerate(returned_ids, 1) if r.upper() == want), None)


def run(questions, call) -> list[Row]:
    """Ask every question of every tool; call(tool_name, arguments) returns the tool's parsed reply."""
    rows = []
    for q in questions:
        row = Row(q)
        for t in TOOLS:
            try:
                ids = ids_from(call(t.name, t.args(q.question)))[:TOP_K]
            except Exception as e:  # one failing call must not stop the run
                row.ranks[t.label], row.errors[t.label] = None, " ".join(f"{type(e).__name__}: {e}".split())
                continue
            found = [r for r in (score(e, ids) for e in q.expected) if r is not None]
            row.ranks[t.label] = min(found, default=None)
            row.top[t.label] = ids[:3]
        rows.append(row)
    return rows


def _cell(row: Row, label: str) -> str:
    if label in row.errors:
        return "error"
    if not row.question.expected:
        return ", ".join(row.top.get(label, [])) or "nothing"
    rank = row.ranks.get(label)
    return "miss" if rank is None else str(rank)


def render(rows: list[Row], url: str) -> str:
    labels = [t.label for t in TOOLS]
    out = [
        "# Retrieval test results",
        "",
        f"Instance: `{url}`. Run on {datetime.date.today().isoformat()} with `just eval`; the questions are in "
        f"`eval/questions.tsv`. Each tool was asked for its top {TOP_K}; a number is the rank of the first "
        f"expected entry, `miss` means it was not in the top {TOP_K}. `query_kb` calls use `context_only`, so "
        "they show what retrieval found, not the written answer.",
        "",
        f"## Hits in the top {HIT}",
        "",
        "| Kind | Questions | " + " | ".join(labels) + " |",
        "| --- | --- | " + " | ".join("---" for _ in labels) + " |",
    ]
    for kind in KINDS:
        scored = [r for r in rows if r.question.kind == kind and r.question.expected]
        if not scored:
            continue
        hits = [f"{sum(1 for r in scored if (r.ranks.get(l) or HIT + 1) <= HIT)}/{len(scored)}" for l in labels]
        out.append(f"| {kind} | {len(scored)} | " + " | ".join(hits) + " |")
    out += ["", "## Every question", "",
            "| ID | Kind | Question | Expected | " + " | ".join(labels) + " |",
            "| --- | --- | --- | --- | " + " | ".join("---" for _ in labels) + " |"]
    for r in rows:
        q = r.question
        expected = ", ".join(f"`{e}`" for e in q.expected) or "no ruling expected (top 3 shown)"
        text = q.question.replace("|", "\\|")
        out.append(f"| {q.id} | {q.kind} | {text} | {expected} | " + " | ".join(_cell(r, l) for l in labels) + " |")
    misses = [(r, l) for r in rows for l in labels
              if r.question.expected and l not in r.errors and r.ranks.get(l) is None]
    out += ["", "## Misses and what came back instead", ""]
    out += [f"- {r.question.id} · {l}: {', '.join(r.top.get(l, [])) or 'nothing'}" for r, l in misses] or ["None."]
    errors = [(r, l, m) for r in rows for l, m in r.errors.items()]
    if errors:
        out += ["", "## Errors", ""] + [f"- {r.question.id} · {l}: {m}" for r, l, m in errors]
    return "\n".join(out) + "\n"


class Client:
    """A minimal MCP client over streamable HTTP: initialize once, then tools/call."""

    def __init__(self, url: str, token: str | None = None):
        self.url, self.next_id = url, 0
        self.headers = {"Accept": "application/json, text/event-stream", "mcp-protocol-version": "2025-06-18"}
        if token:
            self.headers["Authorization"] = f"Bearer {token}"
        self.http = httpx.Client(timeout=180)
        reply = self._post("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                          "clientInfo": {"name": "travel-kosher-eval", "version": "1"}})
        if reply.get("session"):
            self.headers["mcp-session-id"] = reply["session"]
        self.http.post(url, headers=self.headers, json={"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _post(self, method: str, params: dict) -> dict:
        self.next_id += 1
        r = self.http.post(self.url, headers=self.headers,
                           json={"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params})
        r.raise_for_status()
        body = r.text
        if r.headers.get("content-type", "").startswith("text/event-stream"):
            body = next(l[5:] for l in body.splitlines() if l.startswith("data:"))
        msg = json.loads(body)
        if "error" in msg:
            raise RuntimeError(msg["error"].get("message", msg["error"]))
        return {**msg["result"], "session": r.headers.get("mcp-session-id")}

    def call(self, name: str, arguments: dict) -> dict:
        result = self._post("tools/call", {"name": name, "arguments": arguments})
        text = "".join(c.get("text", "") for c in result.get("content", []))
        if result.get("isError"):
            raise RuntimeError(text)
        return json.loads(text)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0] if argv else ".")
    url = os.environ.get("KB_MCP_URL") or DEFAULT_URL
    client = Client(url, os.environ.get("KB_MCP_TOKEN"))
    rows = run(read_questions(root / "eval" / "questions.tsv"), client.call)
    (root / "eval" / "results.md").write_text(render(rows, url), encoding="utf-8")
    print(f"wrote eval/results.md: {len(rows)} questions, {sum(len(r.errors) for r in rows)} errors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
