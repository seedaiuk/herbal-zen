#!/usr/bin/env python3
"""
md_to_html.py — Convert a Markdown profile into a standalone HTML page.

Reads profile.md and writes index.html with embedded CSS for a clean,
readable layout suitable for GitHub Pages hosting from the repository root.

Usage:
    python scripts/md_to_html.py \
        --input evidence/herbal-zen/profile.md \
        --output evidence/herbal-zen/index.html

Read-only: reads the Markdown file and writes HTML to disk. No network
calls, no emails, no external submissions.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Minimal Markdown → HTML converter (no external dependencies required)
# ---------------------------------------------------------------------------
def md_to_html(markdown: str) -> str:
    """Convert basic Markdown to HTML. Handles headings, lists, bold/italic,
    links, images, tables, horizontal rules, paragraphs, and line breaks."""
    lines = markdown.split("\n")
    out: list[str] = []
    in_list = False
    in_table = False
    table_header_done = False
    paragraph_buffer: list[str] = []

    def flush_paragraph() -> None:
        nonlocal paragraph_buffer
        if paragraph_buffer:
            text = " ".join(paragraph_buffer)
            out.append(f"<p>{inline(text)}</p>")
            paragraph_buffer = []

    def inline(text: str) -> str:
        # Escape first so any literal HTML in the markdown is safe and won't
        # be rendered as tags. Markdown syntax chars (*, [, ], !, etc.) are
        # unaffected by html.escape, so conversions below still work.
        text = html.escape(text, quote=False)
        # Images: ![alt](url)
        text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1">', text)
        # Links: [text](url)
        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
        # Bold: **text** or __text__
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"__(.+?)__", r"<strong>\1</strong>", text)
        # Italic: *text* or _text_
        text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
        text = re.sub(r"_(.+?)_", r"<em>\1</em>", text)
        return text

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Horizontal rule
        if re.match(r"^(\*\*\*|---|___)$", stripped):
            flush_paragraph()
            out.append("<hr>")
            i += 1
            continue

        # Headings
        m = re.match(r"^(#{1,6})\s+(.+)", stripped)
        if m:
            flush_paragraph()
            level = len(m.group(1))
            heading_text = inline(m.group(2).strip())
            out.append(f"<h{level}>{heading_text}</h{level}>")
            i += 1
            continue

        # Table row
        if stripped.startswith("|") and stripped.endswith("|"):
            flush_paragraph()
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if not in_table:
                out.append("<table>")
                in_table = True
                table_header_done = False
            if not table_header_done:
                out.append("<thead><tr>")
                for c in cells:
                    out.append(f"<th>{inline(c)}</th>")
                out.append("</tr></thead><tbody>")
                table_header_done = True
            else:
                out.append("<tr>")
                for c in cells:
                    out.append(f"<td>{inline(c)}</td>")
                out.append("</tr>")
            i += 1
            continue

        # End of table
        if in_table and not stripped.startswith("|"):
            out.append("</tbody></table>")
            in_table = False
            table_header_done = False

        # List items
        m = re.match(r"^([*\-])\s+(.+)", stripped)
        if m:
            if not in_list:
                flush_paragraph()
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{inline(m.group(2).strip())}</li>")
            i += 1
            continue

        # End of list
        if in_list and not re.match(r"^([*\-])\s+", stripped):
            out.append("</ul>")
            in_list = False

        # Blank line
        if stripped == "":
            flush_paragraph()
            i += 1
            continue

        # Paragraph text
        paragraph_buffer.append(stripped)
        i += 1

    # Flush any remaining open blocks
    flush_paragraph()
    if in_list:
        out.append("</ul>")
    if in_table:
        out.append("</tbody></table>")

    return "\n".join(out)


# ---------------------------------------------------------------------------
# HTML page wrapper
# ---------------------------------------------------------------------------
CSS = """
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
                 "Helvetica Neue", Arial, sans-serif;
    line-height: 1.6;
    color: #222;
    max-width: 900px;
    margin: 40px auto;
    padding: 0 20px;
    background: #fff;
}
h1, h2, h3, h4, h5, h6 {
    font-weight: 600;
    color: #1a3c5a;
    margin-top: 1.5em;
}
h1 {
    border-bottom: 2px solid #1a3c5a;
    padding-bottom: 0.5em;
}
a {
    color: #0066cc;
    text-decoration: none;
}
a:hover {
    text-decoration: underline;
}
table {
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
    font-size: 0.95em;
}
th, td {
    border: 1px solid #ccc;
    padding: 0.6em 0.8em;
    text-align: left;
}
th {
    background: #f4f4f4;
    font-weight: 600;
}
img {
    max-width: 100%;
    height: auto;
    display: block;
    margin: 1em auto;
    border: 1px solid #ddd;
    border-radius: 4px;
}
.meta, .bottom-line {
    background: #f9f9f9;
    border-left: 4px solid #1a3c5a;
    padding: 1em;
    margin: 1.5em 0;
    font-size: 0.9em;
}
.note {
    font-size: 0.85em;
    color: #666;
    font-style: italic;
}
footer {
    margin-top: 3em;
    padding-top: 1em;
    border-top: 1px solid #ccc;
    font-size: 0.85em;
    color: #666;
}
"""

WRAPPER = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
{body}
<footer>
<p>Generated by Project Redress (UK jurisdiction). All data passively observed
from public pages. No scraping, no login, no unauthorised access. Review before use.</p>
</footer>
</body>
</html>"""


def render_page(markdown: str, title: str) -> str:
    body = md_to_html(markdown)
    return WRAPPER.format(title=title, css=CSS, body=body)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a Markdown profile into a standalone HTML page"
    )
    parser.add_argument("--input", required=True, help="Input Markdown file path")
    parser.add_argument("--output", required=True, help="Output HTML file path")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    markdown = input_path.read_text(encoding="utf-8")
    # Use the first H1 as the page title
    m = re.search(r"^#\s+(.+)", markdown, re.MULTILINE)
    title = m.group(1).strip() if m else "Profile"

    html_out = render_page(markdown, title)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_out, encoding="utf-8")
    print(f"HTML written to {output_path}")


if __name__ == "__main__":
    main()
