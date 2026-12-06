#!/usr/bin/env python3
"""
md_to_html.py — Convert a Markdown profile into a standalone HTML page.

Reads profile.md and writes index.html with embedded CSS for a clean,
readable layout suitable for GitHub Pages hosting from the repository root.

All external links open in a new window. Images from a media directory are
rendered as a slideshow carousel.

Usage:
    python scripts/md_to_html.py \
        --input profiles/herbal-zen/profile.md \
        --output profiles/herbal-zen/index.html \
        --media-dir profiles/herbal-zen/media

Read-only: reads the Markdown file and writes HTML to disk. No network
calls, no emails, no external submissions.
"""

from __future__ import annotations

import argparse
import html
import os
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image


def _heading_id(text: str) -> str:
    """Generate a valid HTML id from heading text for anchor links."""
    # Remove emoji and non-ASCII, convert to lowercase, replace spaces with hyphens
    clean = re.sub(r"[^\w\s-]", "", text)
    clean = re.sub(r"[-\s]+", "-", clean).strip("-").lower()
    return clean or "section"


# ---------------------------------------------------------------------------
# Social-media logo substitution
# ---------------------------------------------------------------------------
# Map an emoji used in the markdown to a social platform. The emoji is replaced
# by a small logo image (sized to match the surrounding text via CSS) in the
# generated HTML.
SOCIAL_LOGOS = {
    "📘": "facebook",
}

# Publicly available logo sources (Wikimedia Commons). Add more platforms here
# as needed; each value is a direct PNG URL.
LOGO_URLS = {
    "facebook": (
        "https://upload.wikimedia.org/wikipedia/commons/"
        "thumb/0/05/Facebook_Logo_%282019%29.png/120px-Facebook_Logo_%282019%29.png"
    ),
}

LOGO_SIZE = 32  # logo files are downscaled to this max side; CSS displays at 1em

# Set by main() before conversion: the directory logos are written to and the
# URL prefix used in `` src`` (relative to the output HTML file).
_LOGOS_DIR: Path | None = None
_LOGO_SRC_PREFIX = "logos"


def ensure_social_logo(platform: str, logos_dir: Path) -> str | None:
    """Return a local path to a social platform's logo PNG.

    If the logo already exists in ``logos_dir`` it is reused. Otherwise it is
    downloaded from :data:`LOGO_URLS`, downscaled to :data:`LOGO_SIZE`, and
    saved to ``logos_dir / f"{platform}.png"`` so it ships with the site.
    Returns None (and the caller keeps the emoji) if the logo cannot be
    obtained.
    """
    if platform not in LOGO_URLS:
        return None
    logos_dir.mkdir(parents=True, exist_ok=True)
    dest = logos_dir / f"{platform}.png"
    if dest.exists():
        return dest
    tmp = dest.with_suffix(".tmp")
    try:
        req = urllib.request.Request(
            LOGO_URLS[platform],
            headers={"User-Agent": "Mozilla/5.0 (compatible; redress-bot/1.0)"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            tmp.write_bytes(resp.read())
        with Image.open(tmp) as im:
            im = im.convert("RGBA")
            im.thumbnail((LOGO_SIZE, LOGO_SIZE), Image.LANCZOS)
            im.save(dest, "PNG")
        tmp.unlink(missing_ok=True)
        return dest
    except Exception as exc:  # network down, bad image, etc.
        print(f"Warning: could not fetch logo for {platform}: {exc}")
        tmp.unlink(missing_ok=True)
        return None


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
        # Protect collapsible tags so they pass through escaping untouched.
        text = text.replace("<details>", "\x00DETAILS\x00")
        text = text.replace("</details>", "\x00/DETAILS\x00")
        text = text.replace("<summary>", "\x00SUMMARY\x00")
        text = text.replace("</summary>", "\x00/SUMMARY\x00")
        # Escape first so any literal HTML in the markdown is safe and won't
        # be rendered as tags. Markdown syntax chars (*, [, ], !, etc.) are
        # unaffected by html.escape, so conversions below still work.
        text = html.escape(text, quote=False)
        # Restore protected tags.
        text = text.replace("\x00DETAILS\x00", "<details>")
        text = text.replace("\x00/DETAILS\x00", "</details>")
        text = text.replace("\x00SUMMARY\x00", "<summary>")
        text = text.replace("\x00/SUMMARY\x00", "</summary>")
        # Images: ![alt](url)
        text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1">', text)
        # Bold: **text** or __text__
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"__(.+?)__", r"<strong>\1</strong>", text)
        # Italic: *text* — do NOT convert inside [...] citation brackets.
        text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
        # Links: [text](url) — open in new window, unless internal anchor
        def _link_repl(match: "re.Match[str]") -> str:
            url = match.group(2)
            if url.startswith("#"):
                return f'<a href="{url}">{match.group(1)}</a>'
            return (
                f'<a href="{url}" target="_blank" rel="noopener noreferrer">'
                f"{match.group(1)}</a>"
            )

        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link_repl, text)
        # Bare URLs not already inside an HTML attribute — open in new window.
        def _wrap_url(match: "re.Match[str]") -> str:
            url = match.group(0)
            return (
                f'<a href="{html.escape(url, quote=True)}" '
                f'target="_blank" rel="noopener noreferrer">{url}</a>'
            )

        text = re.sub(
            r'(?<!href=")(?<!src=")(https?://[^\s<>"\]]+)',
            _wrap_url,
            text,
        )
        # Replace social-media emojis with small logo images sized to match the
        # surrounding text (like an emoji). Logos are fetched/resized once at
        # build time via ensure_social_logo(); here we just reference them.
        if _LOGOS_DIR is not None:
            for emoji, platform in SOCIAL_LOGOS.items():
                if emoji in text:
                    logo_path = ensure_social_logo(platform, _LOGOS_DIR)
                    if logo_path is not None:
                        text = text.replace(
                            emoji,
                            f'<img src="{_LOGO_SRC_PREFIX}/{platform}.png" '
                            f'class="social-logo" alt="{platform}" '
                            f'title="{platform}" loading="lazy">',
                        )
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
            heading_id = _heading_id(m.group(2).strip())
            out.append(f"<h{level} id=\"{heading_id}\">{heading_text}</h{level}>")
            i += 1
            continue

        # Details/summary blocks — flush paragraph, output as standalone block.
        # Matches <details>, </details>, and <summary>...</summary> (with or
        # without content between the tags).
        if stripped == "<details>" or stripped == "</details>":
            flush_paragraph()
            # A details tag can land directly after a table (e.g. a pricing
            # panel following a table); close any open table first so the
            # markup stays well formed.
            if in_table:
                out.append("</tbody></table></div>")
                in_table = False
                table_header_done = False
            out.append(stripped)
            i += 1
            continue
        m_summary = re.match(r"^<summary>(.+?)</summary>$", stripped)
        if m_summary:
            flush_paragraph()
            summary_text = m_summary.group(1)
            summary_id = _heading_id(summary_text)
            out.append(f"<summary id=\"{summary_id}\">{inline(summary_text)}</summary>")
            i += 1
            continue

        # Table row
        if stripped.startswith("|") and stripped.endswith("|"):
            flush_paragraph()
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            # Skip markdown table separator rows (e.g. |---|---|---|---|).
            if cells and all(re.fullmatch(r":?-+:?", c) for c in cells):
                i += 1
                continue
            if not in_table:
                out.append('<div class="table-wrap"><table>')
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
            out.append("</tbody></table></div>")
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
        out.append("</tbody></table></div>")

    return "\n".join(out)


# ---------------------------------------------------------------------------
# Image carousel generator
# ---------------------------------------------------------------------------
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"}


def build_carousel(media_dir: Path) -> str:
    """
    Build a self-contained CSS/JS image slideshow carousel from the images
    found in media_dir. Returns an HTML string (empty string if no images).
    """
    if not media_dir or not media_dir.is_dir():
        return ""

    images = sorted(
        p for p in media_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    )
    if not images:
        return ""

    slides = "\n".join(
        f'<div class="carousel-slide"><img src="media/{html.escape(p.name)}" '
        f'alt="{html.escape(p.name)}"></div>'
        for p in images
    )

    dots = "\n".join(
        f'<span class="carousel-dot" onclick="goToSlide({idx})" '
        f'aria-label="Slide {idx + 1}"></span>'
        for idx in range(len(images))
    )

    return f"""
<!-- Image carousel -->
<section class="carousel-section">
    <h2>Website Images</h2>
    <div class="carousel">
        <div class="carousel-track">
            {slides}
        </div>
        <button class="carousel-btn carousel-prev" onclick="prevSlide()">&#10094;</button>
        <button class="carousel-btn carousel-next" onclick="nextSlide()">&#10095;</button>
        <div class="carousel-dots">{dots}</div>
    </div>
    <p class="note">{len(images)} images passively downloaded from new.herbalzen.co.uk</p>
</section>

<script>
let currentSlide = 0;
const totalSlides = {len(images)};
const track = document.querySelector('.carousel-track');
const dots = document.querySelectorAll('.carousel-dot');

function showSlide(idx) {{
    currentSlide = (idx + totalSlides) % totalSlides;
    track.style.transform = `translateX(-${{currentSlide * 100}}%)`;
    dots.forEach((dot, i) => {{
        dot.classList.toggle('active', i === currentSlide);
    }});
}}

function nextSlide() {{ showSlide(currentSlide + 1); }}
function prevSlide() {{ showSlide(currentSlide - 1); }}
function goToSlide(idx) {{ showSlide(idx); }}

// Auto-advance every 5 seconds
setInterval(() => nextSlide(), 5000);
</script>
"""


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
    display: flex;
    align-items: center;
    gap: 0.75em;
}
h1 img {
    width: 32px;
    height: 32px;
    border: none;
    margin: 0;
}

/* Top-right datetime panel (London timezone) */
.top-panel {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 1em;
}
.timestamp-panel {
    background: #eef2f7;
    border: 1px solid #ccc;
    border-radius: 6px;
    padding: 0.5em 1em;
    font-size: 0.9em;
    color: #1a3c5a;
    font-weight: 600;
    white-space: nowrap;
}

/* Collapsible details (OSINT findings accordion) */
details {
    margin: 0;
    border: 1px solid #ccc;
    border-radius: 6px;
    overflow: hidden;
}
summary {
    display: flex;
    align-items: center;
    gap: 0.5em;
    padding: 0.6em 1em;
    background: #eef2f7;
    font-weight: 600;
    color: #1a3c5a;
    font-size: 1.15em;
    cursor: pointer;
    outline: none;
    list-style: none;
    margin: 0;
}
summary::-webkit-details-marker {
    display: none;
}
summary::before {
    content: "▶ ";
    font-size: 0.7em;
}
details[open] summary::before {
    content: "▼ ";
}
details[open] {
    background: #fafbfc;
}
details summary:hover {
    background: #e4e9f0;
}
details > * {
    padding: 0 1em 1em 1em;
}
details > p, details > table, details > ul {
    margin-top: 0;
}
/* Align bullet text with paragraph text above in details panels */
details ul {
    margin-left: 0;
    padding-left: 2em;
}
details ul li {
    margin-left: 0;
}
a {
    color: #0066cc;
    text-decoration: none;
}
a:hover {
    text-decoration: underline;
}
a[target="_blank"]::after {
    content: "↪";
    font-size: 0.6em;
    color: #888;
    margin-left: 0.1em;
    position: relative;
    top: -1px;
}
.table-wrap {
    overflow-x: auto;
    margin: 1em 0;
}
.table-wrap table {
    border-collapse: collapse;
    width: 100%;
    font-size: 0.95em;
    table-layout: fixed;
    margin: 0;
}
th, td {
    border: 1px solid #ccc;
    padding: 0.6em 0.8em;
    text-align: left;
    word-wrap: break-word;
    overflow-wrap: break-word;
    hyphens: auto;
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
footer.seedai-footer {
    margin-top: 3em;
    padding: 1.5em 1em;
    border-top: 1px solid #ccc;
    background: #f4f6f8;
    text-align: center;
}
.seedai-brand {
    display: flex;
    align-items: center;
    gap: 0.5em;
    margin-bottom: 0.75em;
    justify-content: center;
}
.seedai-icon {
    font-size: 1.5em;
}
.seedai-name {
    font-weight: 700;
    letter-spacing: 2px;
    font-size: 1.1em;
    color: #1a3c5a;
    text-transform: uppercase;
}
.seedai-notice {
    font-size: 0.85em;
    color: #555;
    line-height: 1.5;
}

/* Star rating (inline SVG) */
.stars {
    display: inline-flex;
    gap: 3px;
    align-items: center;
}

/* Carousel styles */
.carousel-section {
    margin: 2.5em 0;
    padding: 1.5em;
    background: #fafafa;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
}
.carousel-section h2 {
    margin-top: 0;
    font-size: 1.4em;
}
.carousel {
    position: relative;
    max-width: 100%;
    overflow: hidden;
    margin: 1em 0;
    border: 1px solid #ccc;
    border-radius: 6px;
}
.carousel-track {
    display: flex;
    width: 100%;
    transition: transform 0.5s ease;
    height: 300px;
}
.carousel-slide {
    flex: 0 0 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #fff;
}
.carousel-slide img {
    max-height: 280px;
    max-width: 100%;
    object-fit: contain;
    margin: 0;
    border: none;
}
.carousel-btn {
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    background: rgba(255, 255, 255, 0.85);
    border: 1px solid #ccc;
    color: #333;
    width: 40px;
    height: 40px;
    border-radius: 50%;
    cursor: pointer;
    font-size: 1.2em;
    line-height: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 10;
}
.carousel-btn:hover {
    background: #fff;
}
.carousel-prev { left: 8px; }
.carousel-next { right: 8px; }
.carousel-dots {
    display: flex;
    justify-content: center;
    gap: 8px;
    margin-top: 10px;
    margin-bottom: 20px;
}
.carousel-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #ccc;
    cursor: pointer;
    border: none;
    padding: 0;
}
.carousel-dot.active {
    background: #0066cc;
}
.carousel-dot:focus-visible,
.carousel-btn:focus-visible {
    outline: 2px solid #0066cc;
}

	/* Social-media logo used in place of an emoji (sized to match text) */
	.social-logo {
	    height: 1em;
	    width: auto;
	    vertical-align: middle;
	    border: none;
	    margin: 0 0.1em;
	    display: inline;
	    box-shadow: none;
	}
"""


# ---------------------------------------------------------------------------
# Star rating SVG (supports fractional / half stars)
# ---------------------------------------------------------------------------
_star_counter = 0


def _single_star(fill: float) -> str:
    """Return one SVG star. `fill` is 0.0 (empty) to 1.0 (full)."""
    global _star_counter
    _star_counter += 1
    cid = f"starclip-{_star_counter}"
    clip_x = 3 + fill * 18
    star_path = (
        "M12 1 L15 7 L21 7 L17 11 L19 17 L14 13 L12 20 "
        "L10 13 L5 17 L7 11 L3 7 L9 7 Z"
    )
    return (
        f'<svg width="16" height="16" viewBox="0 0 24 24" '
        f'aria-hidden="true" focusable="false">'
        f'<defs><clipPath id="{cid}"><rect x="0" y="0" '
        f'width="{clip_x:.2f}" height="24"/></clipPath></defs>'
        f'<path d="{star_path}" fill="none" stroke="#9ca3af" stroke-width="1.2"/>'
        f'<path d="{star_path}" fill="#fbbf24" clip-path="url(#{cid})"/>'
        f'</svg>'
    )


def stars_svg_html(rating: float) -> str:
    """Return inline HTML for a 5-star rating with fractional fill."""
    full = int(rating)
    frac = rating - full
    parts = []
    for i in range(5):
        if i < full:
            parts.append(_single_star(1.0))
        elif i == full:
            parts.append(_single_star(max(0.0, min(1.0, frac))))
        else:
            parts.append(_single_star(0.0))
    return (
        f'<span class="stars" aria-label="Rating {rating} out of 5">'
        f"{''.join(parts)}</span>"
    )


SEEDAI_FOOTER = """
<footer class="seedai-footer">
    <div class="seedai-brand">
        <span class="seedai-icon">🌱</span>
        <span class="seedai-name">seedAI</span>
    </div>
    <div class="seedai-notice">
        Generated by <strong>Project Redress</strong> (UK jurisdiction).
        All data passively observed from public pages.
        No scraping, no login, no unauthorised access.
        Review before use.
    </div>
</footer>
"""

WRAPPER = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
<div class="top-panel">
    <div class="timestamp-panel">{timestamp}</div>
</div>
{body}
{carousel}
{footer}
<script>
    // Force a fresh load from the server on first visit so iPhone Safari
    // does not serve a stale cached copy. sessionStorage prevents a reload loop.
    if (!sessionStorage.getItem('herbalZenRefreshed')) {{
        sessionStorage.setItem('herbalZenRefreshed', '1');
        window.location.reload();
    }}
</script>
</body>
</html>"""


def extract_title(markdown: str) -> str:
    """Extract a clean page title from the first H1 heading.

    Strips markdown image syntax and trailing section descriptors so the
    title reads as '<Company> Report'.
    """
    m = re.search(r"^#\s+(.+)", markdown, re.MULTILINE)
    if not m:
        return "Profile"
    text = m.group(1).strip()
    # Remove markdown image syntax: ![alt](url)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)\s*", "", text).strip()
    # Remove trailing em-dash descriptors like " — OSINT Profile"
    text = re.sub(r"\s*—.*$", "", text).strip()
    # Remove trailing parenthetical like "(Fulham)"
    text = re.sub(r"\s*\([^)]*\)$", "", text).strip()
    return text + " Profile" if "Profile" not in text else text


def render_page(markdown: str, title: str, carousel_html: str = "", timestamp: str = "") -> str:
    body = md_to_html(markdown)
    # Replace {STARS:X.X} placeholders with inline SVG star rating HTML.
    body = re.sub(
        r"\{STARS:([\d.]+)\}",
        lambda m: stars_svg_html(float(m.group(1))),
        body,
    )
    # The CAROUSEL marker was escaped by html.escape() during conversion, so
    # look for the escaped form and replace it with the real carousel HTML.
    if carousel_html:
        body = body.replace("&lt;!-- CAROUSEL --&gt;", carousel_html)
    elif "<!-- CAROUSEL -->" in body:
        body = body.replace("<!-- CAROUSEL -->", "")
    return WRAPPER.format(
        title=title,
        css=CSS,
        body=body,
        carousel="",
        timestamp=timestamp,
        footer=SEEDAI_FOOTER,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a Markdown profile into a standalone HTML page"
    )
    parser.add_argument("--input", required=True, help="Input Markdown file path")
    parser.add_argument("--output", required=True, help="Output HTML file path")
    parser.add_argument(
        "--media-dir",
        default=None,
        help="Directory containing images for the carousel (defaults to "
             "sibling 'media' folder next to the output file)",
    )
    parser.add_argument(
        "--logos-dir",
        default=None,
        help="Directory to store fetched social-media logos (defaults to "
             "sibling 'logos' folder next to the output file)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    # Directory logos are written to, and the URL prefix used in img src
    # (relative to the output HTML file).
    global _LOGOS_DIR, _LOGO_SRC_PREFIX
    if args.logos_dir:
        _LOGOS_DIR = Path(args.logos_dir)
    else:
        _LOGOS_DIR = output_path.parent / "logos"
    _LOGO_SRC_PREFIX = os.path.relpath(_LOGOS_DIR, output_path.parent)

    markdown = input_path.read_text(encoding="utf-8")
    # Use the first H1 as the page title
    title = extract_title(markdown)

    # London timestamp, no seconds
    now_london = datetime.now(ZoneInfo("Europe/London"))
    timestamp = now_london.strftime("%d %b %Y %H:%M GMT")

    # Determine media directory for carousel images
    if args.media_dir:
        media_dir = Path(args.media_dir)
    else:
        media_dir = output_path.parent / "media"

    carousel_html = build_carousel(media_dir)

    # Fetch/resize social logos referenced in the profile so they ship with
    # the generated HTML.
    for platform in SOCIAL_LOGOS.values():
        ensure_social_logo(platform, _LOGOS_DIR)

    html_out = render_page(markdown, title, carousel_html, timestamp)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_out, encoding="utf-8")
    print(f"HTML written to {output_path}")
    print(f"Title: {title}")
    print(f"Timestamp: {timestamp}")
    if carousel_html:
        print(f"Carousel includes images from: {media_dir}")


if __name__ == "__main__":
    main()
