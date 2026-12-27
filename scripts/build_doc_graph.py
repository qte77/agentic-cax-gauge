"""Build site/graph/doc-graph.json from the landscape docs (plan 005, row G1a). Stdlib only.

Nodes: one per row of landscape-decisions.md's "### Entry index" (entry name, section, date and
rank copied verbatim) and one per section 3.1-3.8. Edges: each entry -> its section (weight 1),
and section -> section, weighted by how often a section's own text mentions another as "§3.x".

Cross-section rule (pinned by tests/test_doc_graph.py):
- a mention is "§3.<digit>" (so "§3.7.1" counts as 3.7), linked or not, in a line of section text;
- lines inside fenced code and table rows (lines starting with "|") are not counted, so the Entry
  index itself adds no edges;
- the source is the section whose heading the line sits under; text outside sections 3.1-3.8
  (the preamble, "### 3.0") has no source and is skipped;
- a mention of the section's own number, or of a number outside 3.1-3.8, adds nothing.

Pattern after ai-agents-research (.github/scripts/lib/doc_graph.py at 50999bc): deterministic
build_graph, sorted-key to_json, and a stdlib shape check.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

Graph = dict[str, Any]
SCHEMA_VERSION = 1
# The research text of sections 3.1-3.7 moved to ai-agents-research on 2026-12-27; the decision
# file keeps the entry index and a heading per section, and §3.8 stays in the videos file.
HUB = "docs/landscape-decisions.md"
LANDSCAPE_FILES = (HUB, "docs/reference/landscape-videos.md")
SECTION_IDS = tuple(f"3.{n}" for n in range(1, 9))
OUT_PATH = "site/graph/doc-graph.json"

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_SECTION_NUM = re.compile(r"^3\.(\d+)(?:\.\d+)?\b")
# Each "§3.<digit>" is one mention. A range counts per "§": "§3.1-§3.8" is two mentions (3.1 and
# 3.8), while "§3.1-3.8" is one (3.1 only), since the bare "3.8" has no "§".
_MENTION = re.compile(r"§3\.(\d)")
_CELL_SECTION = re.compile(r"§(3\.\d)")
_FENCE = re.compile(r"^\s*(```|~~~)")

# Shape of the output, checked by validate_graph (no jsonschema in this project).
SHAPE = {
    "top": ("schema_version", "nodes", "edges"),
    "node": ("id", "kind", "label", "section"),
    "entry_node": ("date", "rank"),
    "section_node": ("file",),
    "edge": ("source", "target", "kind", "weight"),
}


def _split_row(line: str) -> list[str]:
    """Cells of a Markdown table row, splitting on unescaped pipes."""
    cells = re.split(r"(?<!\\)\|", line.strip())
    return [c.strip().replace("\\|", "|") for c in cells[1:-1]]


def _parse_row(ln: str) -> dict[str, str] | None:
    """One index table row, or None for the header and separator rows."""
    cells = _split_row(ln)
    if len(cells) != 4:
        raise ValueError(f"index row has {len(cells)} cells, want 4: {ln}")
    if cells[0] == "Entry" or all(c and set(c) <= set("-: ") for c in cells):
        return None
    if not cells[0]:
        raise ValueError(f"index row has an empty entry name: {ln}")
    found = _CELL_SECTION.findall(cells[1])
    if len(found) > 1:
        raise ValueError(f"row {cells[0]!r}: § cell {cells[1]!r} names more than one section")
    if not found or found[0] not in SECTION_IDS:
        raise ValueError(f"row {cells[0]!r}: § cell {cells[1]!r} is not one of 3.1-3.8")
    return {"entry": cells[0], "section": found[0], "date": cells[2], "rank": cells[3]}


def parse_index(text: str) -> list[dict[str, str]]:
    """Rows of the "### Entry index" table: entry, section id, date and rank, verbatim."""
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines) if ln.strip() == "### Entry index"), None)
    if start is None:
        raise ValueError("no '### Entry index' heading")
    rows: list[dict[str, str]] = []
    seen_table = False
    for ln in lines[start + 1 :]:
        if ln.startswith("|"):
            seen_table = True
            row = _parse_row(ln)
            if row:
                rows.append(row)
        elif seen_table:
            break
    if not rows:
        raise ValueError("Entry index has no rows")
    names = [r["entry"] for r in rows]
    if len(set(names)) != len(names):
        raise ValueError("duplicate entry names in the index")
    return rows


def _section_of_heading(m: re.Match[str]) -> str | bool | None:
    """Section id for a heading, None for one that closes the section, False to keep the current."""
    level = len(m.group(1))
    num = _SECTION_NUM.match(m.group(2))
    if num and level >= 3:
        sec = f"3.{num.group(1)}"
        if m.group(2).split()[0].count(".") >= 2:
            return False  # 3.7.1 rolls up into the open section
        return sec if sec in SECTION_IDS else None
    return None if level <= 3 else False


def scan_sections(path: str, text: str) -> tuple[dict[str, str], dict[tuple[str, str], int]]:
    """Titles of the sections defined in one file, and "§3.x" mention counts by (source, target)."""
    titles: dict[str, str] = {}
    counts: dict[tuple[str, str], int] = {}
    current: str | None = None
    fenced = False
    for ln in text.splitlines():
        if _FENCE.match(ln):
            fenced = not fenced
            continue
        if fenced:
            continue
        h = _HEADING.match(ln)
        if h:
            sec = _section_of_heading(h)
            if not isinstance(sec, bool):
                current = sec
                if sec:
                    titles[sec] = h.group(2)
            continue
        if current is None or ln.lstrip().startswith("|"):
            continue
        for n in _MENTION.findall(ln):
            target = f"3.{n}"
            if target != current and target in SECTION_IDS:
                counts[(current, target)] = counts.get((current, target), 0) + 1
    return titles, counts


def build_graph(docs: dict[str, str]) -> Graph:
    """Graph dict from {repo-relative path: text}; same output for any input order."""
    rows = parse_index(docs[HUB])
    titles: dict[str, tuple[str, str]] = {}  # section -> (file, title); the longest body wins
    body: dict[str, int] = {}
    counts: dict[tuple[str, str], int] = {}
    for path in sorted(p for p in docs if p in LANDSCAPE_FILES):
        found, mentions = scan_sections(path, docs[path])
        for k, v in mentions.items():
            counts[k] = counts.get(k, 0) + v
        for sec, title in found.items():
            size = _section_size(docs[path], sec)
            if size > body.get(sec, -1):
                body[sec], titles[sec] = size, (path, title)
    missing = [s for s in SECTION_IDS if s not in titles]
    if missing:
        raise ValueError(f"sections without a heading: {missing}")
    nodes = [
        {"id": s, "kind": "section", "label": titles[s][1], "section": s, "file": titles[s][0]}
        for s in SECTION_IDS
    ]
    nodes += [
        {
            "id": f"entry:{r['entry']}",
            "kind": "entry",
            "label": r["entry"],
            "section": r["section"],
            "date": r["date"],
            "rank": r["rank"],
        }
        for r in sorted(rows, key=lambda r: r["entry"])
    ]
    edges = [
        {"source": f"entry:{r['entry']}", "target": r["section"], "kind": "in-section", "weight": 1}
        for r in sorted(rows, key=lambda r: r["entry"])
    ]
    edges += [
        {"source": s, "target": t, "kind": "mentions", "weight": w}
        for (s, t), w in sorted(counts.items())
    ]
    return {"schema_version": SCHEMA_VERSION, "nodes": nodes, "edges": edges}


def _section_size(text: str, sec: str) -> int:
    """Characters of body text under section `sec` in one file (stubs are tiny)."""
    size, inside = 0, False
    for ln in text.splitlines():
        h = _HEADING.match(ln)
        if h:
            r = _section_of_heading(h)
            if r is not False:
                inside = r == sec
                continue
        if inside:
            size += len(ln)
    return size


def validate_graph(graph: Graph) -> list[str]:
    """Problems with the output's shape; empty when valid."""
    problems = [f"missing top-level key {k!r}" for k in SHAPE["top"] if k not in graph]
    ids: set[str] = set()
    nodes: list[dict[str, Any]] = graph.get("nodes", [])
    edges: list[dict[str, Any]] = graph.get("edges", [])
    for n in nodes:
        nid = n.get("id", "?")
        if nid in ids:
            problems.append(f"duplicate node id {nid!r}")
        ids.add(nid)
        extra = SHAPE["entry_node"] if n.get("kind") == "entry" else SHAPE["section_node"]
        problems += [f"node {nid!r} lacks {k!r}" for k in SHAPE["node"] + extra if k not in n]
    for e in edges:
        problems += [f"edge lacks {k!r}" for k in SHAPE["edge"] if k not in e]
        problems += [
            f"edge endpoint {e.get(k)!r} is not a node"
            for k in ("source", "target")
            if e.get(k) not in ids
        ]
    return problems


def to_json(graph: Graph) -> str:
    """Deterministic JSON: sorted keys, trailing newline."""
    return json.dumps(graph, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def load_docs(root: Path) -> dict[str, str]:
    """The decision file and the videos file under root, keyed by repo-relative path."""
    return {p: (root / p).read_text(encoding="utf-8") for p in LANDSCAPE_FILES}


def main(argv: list[str] | None = None) -> int:
    """CLI: rebuild the JSON; non-zero when the shape check fails."""
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--out", type=Path, default=None, help=f"default: <root>/{OUT_PATH}")
    args = ap.parse_args(argv)
    graph = build_graph(load_docs(args.root))
    problems = validate_graph(graph)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    out = args.out or args.root / OUT_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(to_json(graph), encoding="utf-8")
    n_entries = sum(1 for n in graph["nodes"] if n["kind"] == "entry")
    print(f"graph: {n_entries} entries, {len(graph['edges'])} edges -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
