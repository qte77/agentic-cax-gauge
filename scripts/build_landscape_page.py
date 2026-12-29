"""Build site/landscape/index.html from the landscape decision file (plan 009, row L). Stdlib only.

The page holds the two tables of docs/landscape-decisions.md, "### Entry index" and
"### Decision-bearing entries", with their cells copied as written. In a cell, a reference-style
link and inline code are rendered; everything else is HTML-escaped, and an unknown link label is
an error. The same input gives the same bytes: no build time, no commit id.
"""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path
from urllib.parse import urljoin

from build_doc_graph import HUB, _split_row, parse_index  # pyright: ignore[reportPrivateUsage]

OUT_PATH = "site/landscape/index.html"
_HUB_URL = f"https://github.com/qte77/agentic-cax-gauge/blob/main/{HUB}"
_RESEARCH_URL = "https://github.com/qte77/ai-agents-research/tree/main/docs/non-cc/cax"

_DEFINITION = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.M)
# Inline code first, so that brackets inside backticks are never read as a link.
_INLINE = re.compile(r"`([^`]*)`|\[([^\]]*)\]\[([^\]]+)\]")

_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>caxgauge landscape</title>
<link rel="stylesheet" href="../eyerest.css">
<style>
  /* Inter ships with this site only (SIL OFL, ../fonts/LICENSE.txt); no third-party request. */
  @font-face { font-family: "Inter"; font-weight: 400; font-style: normal; font-display: swap;
               src: url("../fonts/Inter-Regular.woff2") format("woff2"); }
  @font-face { font-family: "Inter"; font-weight: 700; font-style: normal; font-display: swap;
               src: url("../fonts/Inter-Bold.woff2") format("woff2"); }
  body { font: 15px/1.55 Inter, system-ui, sans-serif; margin: 0 auto; padding: 16px;
         max-width: 1100px; color: var(--text); background: var(--bg); }
  a { color: var(--link); }
  h1 { font-size: 22px; margin: 8px 0 4px; }
  h2 { font-size: 18px; margin: 20px 0 8px; }
  .label { padding: 8px 12px; border-left: 4px solid var(--data-caution);
           background: var(--surface); }
  table { width: 100%; border-collapse: collapse; }
  th, td { text-align: left; vertical-align: top; padding: 4px 8px;
           border-bottom: 1px solid var(--border); overflow-wrap: anywhere; }
  th { color: var(--text-muted); }
  code { font-size: 13px; }
  /* Tap targets at least 44x44 CSS px (make release_smoke checks this). */
  td a { display: inline-block; min-width: 44px; min-height: 44px; }
  td[data-label="§"] { white-space: nowrap; }
  /* Narrow screens: one compact card per row. The name leads, the section sits at its right,
     and the other cells run on below, each named by its column. */
  @media (max-width: 640px) {
    table, tbody { display: block; }
    thead { position: absolute; width: 1px; height: 1px; overflow: hidden;
            clip-path: inset(50%); }
    tr { display: flow-root; background: var(--surface); border-radius: 6px;
         padding: 3px 10px; margin: 4px 0; line-height: 1.35; }
    td { display: inline; border: 0; padding: 0; font-size: 13px; }
    td:first-child { font-size: 15px; font-weight: 700; }
    /* Every section cell starts with the section sign, so it needs no column name. */
    td:nth-child(2) { float: right; margin-left: 8px; }
    td:nth-child(2) a { text-align: right; }
    td:nth-child(n+3)::before { content: attr(data-label) ": "; color: var(--text-muted); }
    /* A line break ahead of the third cell; the fourth runs on after a gap. The cells abut in
       the markup, so a space between them gives the line a place to break; the fourth name
       stays whole and keeps to its value (no-wrap, no-break space). */
    td:nth-child(3)::before { content: "\\A" attr(data-label) ": "; white-space: pre-wrap; }
    td:nth-child(4)::before { content: attr(data-label) ":\\A0"; white-space: nowrap; }
    td:nth-child(3)::after { content: " "; word-spacing: 6px; }
  }
</style>
</head>
<body>
"""


def definitions(text: str) -> dict[str, str]:
    """Link labels (lower case) to absolute URLs; a relative target resolves beside the file."""
    return {m[1].lower(): urljoin(_HUB_URL, m[2]) for m in _DEFINITION.finditer(text)}


def render_cell(cell: str, links: dict[str, str]) -> str:
    """One table cell as HTML: reference-style links and inline code, the rest escaped."""
    out: list[str] = []
    end = 0
    for m in _INLINE.finditer(cell):
        out.append(html.escape(cell[end : m.start()]))
        code, label, ref = m.groups()
        if code is not None:
            out.append(f"<code>{html.escape(code)}</code>")
        else:
            url = links.get(ref.lower())
            if url is None:
                raise ValueError(f"cell {cell!r}: no link definition for [{ref}]")
            out.append(f'<a href="{html.escape(url)}">{render_cell(label, links)}</a>')
        end = m.end()
    out.append(html.escape(cell[end:]))
    return "".join(out)


def read_table(text: str, heading: str) -> tuple[list[str], list[list[str]]]:
    """Header cells and body rows of the first table under `heading`."""
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines) if ln.strip() == heading), None)
    if start is None:
        raise ValueError(f"no {heading!r} heading")
    table: list[str] = []
    for ln in lines[start + 1 :]:
        if ln.startswith("|"):
            table.append(ln)
        elif table or ln.startswith("#"):
            break
    if len(table) < 3:
        raise ValueError(f"no table rows under {heading!r}")
    header, rows = _split_row(table[0]), [_split_row(ln) for ln in table[2:]]
    bad = next((r for r in rows if len(r) != len(header)), None)
    if bad is not None:
        raise ValueError(f"{heading!r}: row has {len(bad)} cells, want {len(header)}: {bad}")
    return header, rows


def _row(header: list[str], cells: list[str], links: dict[str, str]) -> str:
    tds = "".join(
        f'<td data-label="{html.escape(name)}">{render_cell(cell, links)}</td>'
        for name, cell in zip(header, cells, strict=True)
    )
    return f"<tr>{tds}</tr>"


def _section(title: str, header: list[str], rows: list[list[str]], links: dict[str, str]) -> str:
    head = "".join(f'<th scope="col">{html.escape(name)}</th>' for name in header)
    body = "\n".join(_row(header, cells, links) for cells in rows)
    return (
        f"<h2>{title}</h2>\n<table>\n<thead><tr>{head}</tr></thead>\n"
        f"<tbody>\n{body}\n</tbody>\n</table>\n"
    )


def build_page(text: str) -> str:
    """The whole page from the decision file's text."""
    links = definitions(text)
    index_header, index_rows = read_table(text, "### Entry index")
    entries = parse_index(text)
    if len(index_rows) != len(entries):
        raise ValueError(f"entry index: {len(index_rows)} rows read, {len(entries)} parsed")
    head, rows = read_table(text, "### Decision-bearing entries")
    intro = (
        "<h1>caxgauge landscape</h1>\n"
        "<p>This project's decision index for the CAx landscape: what it noted, ranked and "
        "decided.<br>\n"
        f'The research itself lives in <a href="{_RESEARCH_URL}">ai-agents-research</a>.</p>\n'
        '<p class="label">Ranks and dates are copied from each entry\'s wording; a map, not a '
        "verdict on any tool.</p>\n"
        "<p>Table cells are copied as written from the "
        f'<a href="{_HUB_URL}">decision file</a>; "not stated" means the entry gave none. '
        'See also the <a href="../graph/index.html">landscape graph</a>, or go back to the '
        '<a href="../index.html">sample reports</a>.</p>\n'
    )
    return (
        _PAGE
        + intro
        + _section(f"Entry index ({len(entries)} entries)", index_header, index_rows, links)
        + _section("Decision-bearing entries", head, rows, links)
        + "</body>\n</html>\n"
    )


def main(argv: list[str] | None = None) -> int:
    """CLI: rebuild the page."""
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--out", type=Path, default=None, help=f"default: <root>/{OUT_PATH}")
    args = ap.parse_args(argv)
    page = build_page((args.root / HUB).read_text(encoding="utf-8"))
    out = args.out or args.root / OUT_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"landscape: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
