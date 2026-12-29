"""site/landscape/index.html: the decision file's two tables as a page (plan 009, row L).

Green here is necessary, not sufficient: phone-width layout still needs a look by eye.
"""

import html
import re
from pathlib import Path

import pytest

# isort: split
import build_doc_graph as g
import build_landscape_page as page_mod

ROOT = Path(__file__).resolve().parents[1]
BLOB = "https://github.com/qte77/agentic-cax-gauge/blob/main/docs/"
_EXTERNAL = re.compile(r"https?://|//[A-Za-z0-9.-]+|@import", re.I)


def _source() -> str:
    return (ROOT / g.HUB).read_text(encoding="utf-8")


def _real() -> str:
    return page_mod.build_page(_source())


def _bodies(page: str) -> list[list[list[str]]]:
    """Each table body as rows of cells, tags stripped and entities decoded."""
    return [
        [
            [
                html.unescape(re.sub(r"<[^>]+>", "", cell))
                for cell in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
            ]
            for row in re.findall(r"<tr>(.*?)</tr>", body, re.S)
        ]
        for body in re.findall(r"<tbody>(.*?)</tbody>", page, re.S)
    ]


def _doc(entry: str = "a", section: str = "[§3.1][ref]", why: str = "w") -> str:
    """A minimal decision file: one row per table and two link definitions."""
    return "\n".join(
        [
            "### Entry index",
            "",
            "| Entry | § | Added or read at source | Rank |",
            "|---|---|---|---|",
            f"| {entry} | {section} | d | r |",
            "",
            "### Decision-bearing entries",
            "",
            "| Entry | § | Why it bears on a decision | Recorded in |",
            "|---|---|---|---|",
            f"| b | §3.2 | {why} | p |",
            "",
            "[ref]: https://example.org/x?a=1&b=2#s",
            "[s38]: reference/landscape-videos.md#38-videos",
            "",
        ]
    )


def test_every_index_row_appears_exactly_once_in_file_order() -> None:
    names = [r["entry"].replace("`", "") for r in g.parse_index(_source())]
    index, decisions = _bodies(_real())
    assert [row[0] for row in index] == names
    assert all(len(row) == 4 for row in index + decisions)
    assert decisions


def test_every_section_cell_starts_with_the_section_sign() -> None:
    # The phone layout shows these cells without their column name.
    assert all(row[1].startswith("§") for body in _bodies(_real()) for row in body)


def test_section_cell_link_resolves_through_the_definitions() -> None:
    page = page_mod.build_page(_doc())
    assert '<a href="https://example.org/x?a=1&amp;b=2#s">§3.1</a>' in page


def test_unknown_link_label_is_an_error() -> None:
    with pytest.raises(ValueError, match="nope"):
        page_mod.build_page(_doc(section="[§3.1][nope]"))


def test_relative_definition_becomes_a_github_url() -> None:
    page = page_mod.build_page(_doc(section="[§3.8][s38]"))
    assert f'href="{BLOB}reference/landscape-videos.md#38-videos"' in page
    assert f'href="{BLOB}reference/landscape-videos.md#38-' in _real()


def test_inline_code_renders_and_everything_else_is_escaped() -> None:
    page = page_mod.build_page(_doc(entry="x `<a>.md` <script>", why='1 < 2 & "q"'))
    index, decisions = _bodies(page)
    assert "x <code>&lt;a&gt;.md</code> &lt;script&gt;" in page
    assert "<script" not in page
    assert index[0][0] == "x <a>.md <script>"
    assert decisions[0][2] == '1 < 2 & "q"'
    assert "<code>vendor-ai.md</code>" in _real()


def test_text_before_markup_link_labels_urls_and_headers_are_escaped() -> None:
    doc = _doc(entry="1<2 `c` [x<y][q]").replace("| Rank |", '| Rank<"r"> |', 1)
    page = page_mod.build_page(doc + '[q]: https://example.org/?a="b"\n')
    assert "1&lt;2 <code>c</code> " in page
    assert '<a href="https://example.org/?a=&quot;b&quot;">x&lt;y</a>' in page
    assert 'data-label="Rank&lt;&quot;r&quot;&gt;"' in page
    assert '<th scope="col">Rank&lt;&quot;r&quot;&gt;</th>' in page


def test_a_missing_table_is_an_error() -> None:
    with pytest.raises(ValueError, match="Decision-bearing"):
        page_mod.build_page(_doc().replace("### Decision-bearing entries", "### Other"))


def test_output_is_the_same_on_every_run() -> None:
    assert _real() == _real()


def test_page_loads_nothing_from_another_host_and_has_no_script() -> None:
    page = _real()
    assert 'href="../eyerest.css"' in page
    assert "../fonts/Inter-Regular.woff2" in page
    assert "../fonts/Inter-Bold.woff2" in page
    assert "<script" not in page
    loads = re.sub(r"<a\s[^>]*>", "", page).replace("<!doctype html>", "")
    loads = re.sub(r"/\*.*?\*/", "", loads, flags=re.S)
    assert not _EXTERNAL.search(re.sub(r"<tbody>.*?</tbody>", "", loads, flags=re.S))
    assert not re.search(r"<(img|iframe|link[^>]+href=\"https?:)", page)


def test_page_links_the_index_the_graph_the_decision_file_and_the_research() -> None:
    page = _real()
    for href in (
        "../index.html",
        "../graph/index.html",
        f"{BLOB}landscape-decisions.md",
        "https://github.com/qte77/ai-agents-research/tree/main/docs/non-cc/cax",
    ):
        assert f'href="{href}"' in page


def test_fixed_text_is_labelled_as_copied_and_claims_no_verification() -> None:
    page = _real()
    fixed = re.sub(r"<tbody>.*?</tbody>", "", page, flags=re.S)
    assert "a map, not a verdict on any tool" in fixed
    assert "verified" not in fixed.lower()
    # A source cell that uses the word is copied as written, never reworded.
    assert "figures re-verified 2026-07-25" in page


def test_committed_page_equals_a_fresh_build() -> None:
    committed = (ROOT / page_mod.OUT_PATH).read_text(encoding="utf-8")
    assert committed == _real(), "decision file changed: run `make landscape` and commit the page"
