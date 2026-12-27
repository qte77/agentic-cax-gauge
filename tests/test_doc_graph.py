"""The doc graph builder (plan 005 row G1a): index rows, cross-section edges, determinism, shape."""

from pathlib import Path

import pytest

# isort: split
import build_doc_graph as g

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = "docs/reference/landscape-videos.md"


def _fixture() -> dict[str, str]:
    hub = "\n".join(
        [
            "# Landscape",
            "Intro mentions §3.4 and is outside any section.",
            "### Entry index",
            "",
            "| Entry | § | Added or read at source | Rank |",
            "|---|---|---|---|",
            "| alpha | [§3.1](#31-a) | 2026-01-01 (read) | adjacent (low) |",
            "| beta | [§3.2](https://example.org/adjacent.md#32-b) | not stated | not stated |",
            "| gamma | [§3.3](#33-c) | 2026-02-02 | high |",
            "",
            "### 3.0 Sweep",
            "Mentions §3.1 but 3.0 is not a section.",
            "### 3.1 Alpha section",
            "See §3.3 and §3.3 again, and §3.1 itself.",
            "| row | mentions §3.2 |",
            "```",
            "§3.2 in code",
            "```",
            "### 3.2 Adjacent projects",
            "Stub, see sibling.",
            "### 3.3 Gamma section",
            "Links to [§3.1](#31-a), §3.9 is no section, §3.7.1 rolls up.",
            "#### 3.3.1 Sub",
            "Sub text cites §3.2.",
            "## Next part",
            "§3.1 here belongs to no section.",
        ]
    )
    adj = "\n".join(
        [
            "### 3.2 Adjacent projects",
            "A long body with real content. It cites §3.1 twice: §3.1.",
            "### 3.4 Delta",
        ]
    )
    stub = "\n".join(f"### 3.{n} Stub {n}\nbody" for n in (4, 5, 6, 7, 8))
    return {g.HUB: hub, VIDEOS: adj + "\n" + stub}


def _edges(graph: dict, kind: str) -> dict[tuple[str, str], int]:
    return {(e["source"], e["target"]): e["weight"] for e in graph["edges"] if e["kind"] == kind}


def test_cross_section_edge_rule_on_fixture() -> None:
    graph = g.build_graph(_fixture())
    assert _edges(graph, "mentions") == {
        (
            "3.1",
            "3.3",
        ): 2,  # two plain mentions; the self mention, table row and fenced code add none
        ("3.2", "3.1"): 2,  # counted in the sibling file's body
        ("3.3", "3.1"): 1,  # a linked mention counts
        ("3.3", "3.2"): 1,  # a sub-section's text rolls up into 3.3
        ("3.3", "3.7"): 1,  # §3.7.1 counts as 3.7; §3.9 is dropped
    }


def test_every_index_row_is_exactly_one_entry_node() -> None:
    graph = g.build_graph(_fixture())
    entries = [n for n in graph["nodes"] if n["kind"] == "entry"]
    assert [n["label"] for n in entries] == ["alpha", "beta", "gamma"]
    alpha = entries[0]
    assert (alpha["date"], alpha["rank"]) == ("2026-01-01 (read)", "adjacent (low)")
    assert len({n["id"] for n in graph["nodes"]}) == len(graph["nodes"])


def test_unresolvable_section_is_an_error() -> None:
    docs = _fixture()
    docs[g.HUB] = docs[g.HUB].replace("[§3.3](#33-c)", "[§3.9](#39-c)")
    with pytest.raises(ValueError, match=r"not one of 3\.1-3\.8"):
        g.build_graph(docs)


def test_output_is_deterministic_regardless_of_input_order() -> None:
    docs = _fixture()
    first = g.to_json(g.build_graph(docs))
    assert g.to_json(g.build_graph(docs)) == first
    keys = list(docs)
    keys.reverse()
    assert g.to_json(g.build_graph({k: docs[k] for k in keys})) == first
    lines = docs[g.HUB].split("\n")
    rows = [
        i for i, ln in enumerate(lines) if ln.startswith("| ") and "[§3." in ln and "row" not in ln
    ]
    flipped = list(lines)
    for i, j in zip(rows, reversed(rows), strict=True):
        flipped[i] = lines[j]
    assert flipped != lines
    assert g.to_json(g.build_graph({**docs, g.HUB: "\n".join(flipped)})) == first


def test_blank_entry_name_is_an_error() -> None:
    docs = _fixture()
    docs[g.HUB] = docs[g.HUB].replace("| alpha |", "|  |")
    with pytest.raises(ValueError, match="empty entry name"):
        g.build_graph(docs)


def test_section_cell_with_two_sections_is_an_error() -> None:
    docs = _fixture()
    docs[g.HUB] = docs[g.HUB].replace("[§3.1](#31-a) |", "[§3.1](#31-a) and §3.2 |", 1)
    with pytest.raises(ValueError, match="more than one"):
        g.build_graph(docs)


def test_builds_from_the_decision_file_and_the_videos_file_alone(tmp_path: Path) -> None:
    # The research files moved to ai-agents-research; the graph must not need them.
    for path, text in _fixture().items():
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(text, encoding="utf-8")
    assert g.HUB == "docs/landscape-decisions.md"
    graph = g.build_graph(g.load_docs(tmp_path))
    assert graph == g.build_graph(_fixture())


def test_real_docs_resolve_every_row_to_one_of_eight_sections() -> None:
    graph = g.build_graph(g.load_docs(ROOT))
    sections = {n["id"] for n in graph["nodes"] if n["kind"] == "section"}
    assert sections == set(g.SECTION_IDS)
    entries = [n for n in graph["nodes"] if n["kind"] == "entry"]
    rows = g.parse_index((ROOT / g.HUB).read_text(encoding="utf-8"))
    assert len(entries) == len(rows) > 0
    by_name = sorted(rows, key=lambda r: r["entry"])
    got = [(n["label"], n["section"], n["date"], n["rank"]) for n in entries]
    assert got == [(r["entry"], r["section"], r["date"], r["rank"]) for r in by_name]
    assert all(n["section"] in sections for n in entries)
    in_section = {e["source"]: e["target"] for e in graph["edges"] if e["kind"] == "in-section"}
    assert len(in_section) == len(entries)
    assert in_section == {f"entry:{r['entry']}": r["section"] for r in rows}


def test_committed_json_equals_a_fresh_build() -> None:
    fresh = g.to_json(g.build_graph(g.load_docs(ROOT)))
    committed = (ROOT / g.OUT_PATH).read_text(encoding="utf-8")
    assert committed == fresh, "decision file changed: run `make graph` and commit site/graph/"


def test_json_shape() -> None:
    graph = g.build_graph(g.load_docs(ROOT))
    assert g.validate_graph(graph) == []
    assert set(graph) == set(g.SHAPE["top"])
    assert all(set(e) == set(g.SHAPE["edge"]) for e in graph["edges"])
    bad = {"schema_version": 1, "nodes": [{"id": "x", "kind": "entry"}], "edges": [{"source": "x"}]}
    assert g.validate_graph(bad)
