#!/usr/bin/env python3
"""
herbal_zen_profile.py — Hardcoded OSINT profile for Herbal Zen (Fulham).

Contains hardcoded functions returning the Google Maps business details and
social/directory listings gathered for Herbal Zen, 415 North End Road,
London (Fulham), SW6 1NS.

Read-only: writes files to disk only. Never sends emails, never submits web
forms, never contacts any organisation. No scraping, no active enumeration,
no unauthorised access (Computer Misuse Act 1990 ss.1-3).

Live Places API lookups call the Google Places API via read-only GETs.
Enable the "Places API" in Google Cloud Console, set GOOGLE_PLACES_API_KEY
in your environment, and flip USE_LIVE_API = True.
Until then the functions return the hardcoded observed details.

Usage:
    python scripts/herbal_zen_profile.py \
        --output profiles/herbal-zen/google_maps_and_socials.md

Outputs a Markdown profile ready for your review. Nothing is sent automatically.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo


# ---------------------------------------------------------------------------
# Places API wiring
# ---------------------------------------------------------------------------
# Flip this to True once you have enabled the Places API in Google Cloud and
# set GOOGLE_PLACES_API_KEY in your environment. No Place ID is needed now —
# the script finds Herbal Zen by name + address automatically.
USE_LIVE_API = True

_PLACES_TEXTSEARCH_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"
_PLACES_DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"

_PLACES_DETAILS_FIELDS = (
    "name,formatted_address,formatted_phone_number,"
    "international_phone_number,website,types,rating,opening_hours,place_id"
)

_SEARCH_QUERY = "Herbal Zen Acupuncture Chinese Massage 415 North End Road London SW6 1NS"


def _fetch_places_textsearch(api_key: str, query: str) -> dict[str, Any]:
    """
    Call Places API (New) Text Search via POST.
    Returns the parsed JSON dict, or a dict with an "_error" key.
    """
    url = "https://places.googleapis.com/v1/places:searchText"
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress",
    }
    body = json.dumps({"textQuery": query}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body_text = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body_text = exc.read().decode("utf-8", errors="replace")
        return {"_error": f"HTTP error {exc.code}: {body_text}"}
    except (urllib.error.URLError, OSError) as exc:
        return {"_error": f"network error reaching Google Places API: {exc}"}
    except Exception as exc:  # noqa: BLE001
        return {"_error": f"unexpected error calling Places API: {exc}"}

    try:
        return json.loads(body_text)
    except json.JSONDecodeError as exc:
        return {"_error": f"invalid JSON from Places API: {exc}"}


def _fetch_places_details(api_key: str, place_id: str) -> dict[str, Any]:
    """
    Call Places API (New) Place Details via GET.
    Returns the parsed JSON dict, or a dict with an "_error" key.
    """
    url = f"https://places.googleapis.com/v1/places/{place_id}"
    headers = {
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": "displayName,formattedAddress,internationalPhoneNumber,types,rating,currentOpeningHours,reviews",
    }
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body_text = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body_text = exc.read().decode("utf-8", errors="replace")
        return {"_error": f"HTTP error {exc.code}: {body_text}"}
    except (urllib.error.URLError, OSError) as exc:
        return {"_error": f"network error reaching Google Places API: {exc}"}
    except Exception as exc:  # noqa: BLE001
        return {"_error": f"unexpected error calling Places API: {exc}"}

    try:
        return json.loads(body_text)
    except json.JSONDecodeError as exc:
        return {"_error": f"invalid JSON from Places API: {exc}"}


def _find_place_id(api_key: str) -> dict[str, Any]:
    """
    Use Places API (New) Text Search to find Herbal Zen and return its place_id,
    or a dict with an "_error" key.
    """
    data = _fetch_places_textsearch(api_key, _SEARCH_QUERY)

    if "_error" in data:
        return data

    places = data.get("places", []) or []
    if not places:
        return {"_error": "Places textsearch returned no results for Herbal Zen"}

    # Pick the first result — it should be the Herbal Zen clinic in Fulham.
    first = places[0]
    display_name = first.get("displayName", {})
    name = display_name.get("text") if isinstance(display_name, dict) else display_name
    return {"place_id": first.get("id"), "name": name}


def _fetch_place_details(api_key: str, place_id: str) -> dict[str, Any]:
    """
    Fetch detailed info for a place_id via the Places API (New) Place Details.
    Returns the parsed 'result' dict, or a dict with an "_error" key.
    """
    return _fetch_places_details(api_key, place_id)


def _map_place_result(result: dict[str, Any]) -> dict[str, Any]:
    """Map a Google Places API (New) 'result' object onto the detail schema."""
    opening = result.get("currentOpeningHours") or {}
    place_id = result.get("name", "")
    # New API returns "places/ChIJ..." — strip the prefix.
    if place_id.startswith("places/"):
        place_id = place_id[len("places/"):]
    display_name = result.get("displayName", {})
    name = display_name.get("text") if isinstance(display_name, dict) else display_name
    # New API uses weekdayDescriptions instead of weekdayText.
    weekday_text = opening.get("weekdayDescriptions") or opening.get("weekdayText")
    # Summarise up to 3 most recent reviews.
    reviews = result.get("reviews", []) or []
    review_summary = []
    for rv in reviews[:3]:
        text = rv.get("text", "")
        rating = rv.get("rating", 0)
        if text:
            review_summary.append(f"{rating}/5 — {text[:200]}")
    return {
        "name": name,
        "address": result.get("formattedAddress"),
        "postcode": None,
        "phone": result.get("internationalPhoneNumber"),
        "international_phone": result.get("internationalPhoneNumber"),
        "website": result.get("website"),
        "category": (
            ", ".join(result.get("types", [])) if result.get("types") else None
        ),
        "rating": result.get("rating"),
        "place_id": place_id,
        "google_maps_url": (
            f"https://www.google.com/maps/place/?q=place_id:{place_id}"
            if place_id
            else None
        ),
        "hours": weekday_text,
        "review_summary": review_summary,
        "live": True,
        "source": "live Places API",
        "collected_on": date.today().isoformat(),
    }


# ---------------------------------------------------------------------------
# Hardcoded Google Maps business details (observed via public listings).
# ---------------------------------------------------------------------------
# These values were observed from public directory/listing pages
# (All In London, Fresha, chamberofcommerce.uk). They are the fallback when
# the live Places API is unavailable or not configured.

GOOGLE_MAPS_DETAILS_HARDCODED: dict[str, Any] = {
    "name": "Herbal Zen",
    "also_known_as": [
        "Herbal Zen Acupuncture Chinese Massage",
        "Herbal Zen Acupuncture Chinese Massage TCM Clinic",
        "Herbal zen Fulham (Dr China)",
    ],
    "address": "415 North End Road, West Kensington / Fulham Broadway, London, SW6 1NS, United Kingdom",
    "street_number": "415",
    "road": "North End Road",
    "area": "Fulham Broadway / West Kensington",
    "postcode": "SW6 1NS",
    "country": "United Kingdom",
    "phone": "020 7386 0888",
    "international_phone": "+44 20 7386 0888",
    "website": "https://www.herbalzen.co.uk/",
    "about_us_url": "https://new.herbalzen.co.uk/about-us/",
    "category": "Acupuncture Clinic / Alternative & Complementary Medicines",
    "traditional_chinese_medicine": True,
    "services_observed": [
        "Acupuncture",
        "Chinese Massage",
        "Herbal Remedies",
        "Chinese Herbal Therapy",
        "Moxibustion",
        "Cupping Therapy",
        "Pregnancy Massage",
        "Medical Massage (Acupressure)",
        "Hypnotherapy",
        "Ear Candle Treatment",
        "Reflexology",
        "FREE Consultation",
        "21 Day Metabolic Cleanse",
    ],
    "hours_observed": {
        "note": "Hours vary across listings; treat as approximate.",
        "fresha": "Open daily, Monday through Sunday, 10:00 AM - 11:00 PM",
        "chamberofcommerce": {
            "sunday": "10:00 AM - 10:00 AM (likely data error)",
            "monday": "10:00 AM - 7:00 PM",
            "tuesday": "10:00 AM - 7:00 PM",
            "wednesday": "10:00 AM - 10:00 AM (likely data error)",
            "thursday": "10:00 AM - 10:00 AM (likely data error)",
            "friday": "10:00 AM - 10:00 AM (likely data error)",
            "saturday": "10:00 AM - 10:00 AM (likely data error)",
        },
    },
    "place_id": None,
    "rating": None,
    "reviews": None,
    "google_maps_url": None,
    "source": "hardcoded (observed from public listings; not live Places API)",
    "collected_on": "2026-12-06",
}


def _load_dotenv() -> None:
    """
    Load GOOGLE_PLACES_API_KEY from a .env file in the project root if not
    already set in the environment. This lets you store your key once in
    C:/Users/vivobook/Projects/redress/.env and never have to set it again.
    """
    if os.getenv("GOOGLE_PLACES_API_KEY"):
        return
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent
    env_file = project_root / ".env"
    if not env_file.exists():
        return
    try:
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key == "GOOGLE_PLACES_API_KEY" and value:
                os.environ["GOOGLE_PLACES_API_KEY"] = value
    except OSError:
        pass


def get_google_maps_details() -> dict[str, Any]:
    """
    Return Google Maps business details for Herbal Zen.

    When GOOGLE_PLACES_API_KEY is set (via environment or .env file) and
    USE_LIVE_API is True, this calls the Google Places API to find Herbal
    Zen by name+address (text search) and then fetch its details. No Place
    ID is needed from you.

    Otherwise returns the hardcoded observed details, flagged as such.
    Any live-lookup failure falls back silently to the hardcoded details and
    records the error.
    """
    _load_dotenv()
    api_key = os.getenv("GOOGLE_PLACES_API_KEY", "")

    if USE_LIVE_API and api_key:
        found = _find_place_id(api_key)
        if "_error" in found:
            details = dict(GOOGLE_MAPS_DETAILS_HARDCODED)
            details["live"] = False
            details["source"] = (
                "hardcoded (live Places API failed: "
                f"{found['_error']}); observed from public listings"
            )
            details["live_error"] = found["_error"]
            return details

        place_id = found.get("place_id")
        if not place_id:
            details = dict(GOOGLE_MAPS_DETAILS_HARDCODED)
            details["live"] = False
            details["source"] = "hardcoded (live Places API found no place_id); observed from public listings"
            details["live_error"] = "no place_id returned by text search"
            return details

        result = _fetch_place_details(api_key, place_id)
        if "_error" in result:
            details = dict(GOOGLE_MAPS_DETAILS_HARDCODED)
            details["live"] = False
            details["source"] = (
                "hardcoded (live Places details failed: "
                f"{result['_error']}); observed from public listings"
            )
            details["live_error"] = result["_error"]
            return details

        mapped = _map_place_result(result)
        mapped["services_observed"] = GOOGLE_MAPS_DETAILS_HARDCODED[
            "services_observed"
        ]
        mapped["also_known_as"] = GOOGLE_MAPS_DETAILS_HARDCODED["also_known_as"]
        return mapped

    details = dict(GOOGLE_MAPS_DETAILS_HARDCODED)
    details["live"] = False
    if USE_LIVE_API and not api_key:
        details["note"] = (
            "USE_LIVE_API=True but GOOGLE_PLACES_API_KEY not set. "
            "Returned hardcoded observed details. Enable the Places API in "
            "Google Cloud, set GOOGLE_PLACES_API_KEY, and flip USE_LIVE_API to "
            "use live data (no Place ID needed)."
        )
    else:
        details["note"] = (
            "Returned hardcoded observed details. Set USE_LIVE_API=True and "
            "provide GOOGLE_PLACES_API_KEY to call the live Places API "
            "(no Place ID needed)."
        )
    return details


# ---------------------------------------------------------------------------
# Hardcoded socials & directory listings (observed via public pages).
# ---------------------------------------------------------------------------
SOCIALS_HARDCODED: dict[str, dict[str, Any]] = {
    "facebook": {
        "url": "https://www.facebook.com/herbalzenuk/",
        "handle": "herbalzenuk",
        "visible_name": "Herbal Zen | London",
        "visible_details": (
            "Only the page name is visible. Address, phone, hours, description, "
            "posts, website, and category are behind Facebook's login wall."
        ),
        "source": "observed (public page, behind login wall)",
    },
    "about_us": {
        "url": "https://new.herbalzen.co.uk/about-us/",
        "type": "subdomain",
        "visible_details": (
            "Traditional Chinese Medicine (TCM) clinic. Services: acupuncture, "
            "massage, herbal remedies, Chinese herbal therapy, moxibustion, "
            "cupping therapy, pregnancy massage, medical massage (acupressure), "
            "hypnotherapy, ear candle treatment, reflexology, FREE consultation, "
            "21 Day Metabolic Cleanse. Staff: 'highly experienced Chinese medical "
            "doctors and massage therapists' (no individual names). Location given "
            "as 'London and Surrey' (no street address)."
        ),
        "source": "observed (public page)",
    },
    "all_in_london": {
        "url": "https://www.allinlondon.co.uk/directory/alternative-complementary-medicines/254621-herbal-zen",
        "address": "415 North End Road, West Kensington, London, SW6 1NS",
        "phone": "020 7386 0888",
        "website": "http://www.herbalzen.co.uk",
        "category": "Alternative & Complementary Medicines",
        "visible_details": "Listed near Fulham Broadway Tube Station (0.27 miles). No hours or reviews shown.",
        "source": "observed (public directory)",
    },
    "fresha": {
        "url": "https://www.fresha.com/lvp/herbal-zen-acupuncture-chinese-massage-north-end-road-A8518K",
        "address": "415 North End Rd, London SW6 1NS, United Kingdom",
        "phone": "+442073860888",
        "website": "https://www.herbalzen.co.uk/",
        "hours": "Open daily, Monday through Sunday, 10:00 AM - 11:00 PM",
        "visible_details": (
            "Acupuncture listed; Chinese Massage in business name. Note: 'The "
            "business is not currently affiliated with or partnered with Fresha.' "
            "No prices, description, reviews, or socials."
        ),
        "source": "observed (public listing)",
    },
    "treatwell": {
        "url": "https://www.treatwell.co.uk/place/herbal-zen-acupuncture-chinese-massage-london/",
        "visible_details": "No content returned (page empty).",
        "source": "observed (no content)",
    },
    "chamberofcommerce_uk": {
        "url": (
            "https://www.chamberofcommerce.uk/business-directory/england/"
            "fulham-broadway/acupuncture-clinic/3145166-herbal-zen-fulham-dr-china-"
            "acupuncture-chinese-massage-tcm-clinic-sw6"
        ),
        "name": "Herbal zen Fulham (Dr China) Acupuncture Chinese Massage TCM Clinic SW6",
        "address": "415a North End Rd, Fulham Broadway, SW6 1NS",
        "phone": "(207) 386-0888",
        "website": "https://www.herbalzen.co.uk/",
        "category": "Acupuncture Clinic",
        "visible_details": "Hours listed (Sunday and Wed-Sat show 10:00 AM-10:00 AM, likely a data error).",
        "source": "observed (public directory)",
    },
    "findglocal": {
        "url": "https://www.findglocal.com/GB/London/109511008096903/Herbal-Zen",
        "visible_details": "Link only; not fetched.",
        "source": "link only",
    },
    "trustpilot": {
        "url": "https://www.trustpilot.com/review/www.herbalzen.co.uk",
        "company_name": "Herbalzen",
        "website": "www.herbalzen.co.uk",
        "trust_score": "3.7 (displayed as 3.5 out of 5 stars)",
        "total_reviews": 1,
        "star_breakdown": "5-star: 1 of 1 (100%), 4-star: 0 of 1 (0%), 3-star: 0 of 1 (0%), 2-star: 0 of 1 (0%), 1-star: 0 of 1 (0%)",
        "recent_review": (
            "Tomasz Karasiewicz (GB), posted Feb 20, 2026 — 5 stars — "
            "'We will definitely come back – highly recommended acupuncture and massage.' "
            "Attended the Hackney clinic at 419 Mare Street for several weeks; combined "
            "massage with acupuncture for spine and joint pain, muscle tension, and "
            "adhesions. Recommended Marie for massage and Dr Wong for acupuncture; "
            "called prices reasonable for the quality provided."
        ),
        "source": "observed (Trustpilot public page)",
    },
}


COMPANIES_HOUSE_HARDCODED: dict[str, Any] = {
    "company_name": "HERBAL ZEN LTD",
    "company_number": "13421282",
    "incorporation_date": "26 May 2021",
    "registered_office_address": "419 Mare Street, London, England, E8 1HY",
    "company_status": "Dissolved (21 March 2023)",
    "nature_of_business": "86900 — Other human health activities",
    "latest_accounts_made_up_to": "30 November 2022",
    "officers": [
        {
            "name": "LAM, Yu Fang",
            "role": "Director",
            "date_of_birth": "May 1971",
            "appointed": "26 May 2021",
            "resigned": "None",
            "nationality": "British",
            "country_of_residence": "England",
            "occupation": "Not stated",
        },
    ],
    "total_officers": "1 (0 resignations)",
    "company_secretary": "None listed",
    "management_changes": "None recorded — single director appointed at incorporation, no resignations or changes",
    "source": "Companies House [find-and-update.company-information.service.gov.uk/company/13421282] and [find-and-update.company-information.service.gov.uk/company/13421282/officers]",
}


# ---------------------------------------------------------------------------
# HTML rendering (direct py → html, no Markdown intermediate)
# ---------------------------------------------------------------------------

HTML_CSS = """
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

/* Collapsible details (accordion) */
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
    font-size: 0.7em;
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
details ul {
    margin-left: 0;
    padding-left: 2em;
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

/* Star rating (inline SVG, supports fractional) */
.stars {
    display: inline-flex;
    gap: 3px;
    align-items: center;
}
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


def _single_star(fill: float) -> str:
    """Return one SVG star. `fill` is 0.0 (empty) to 1.0 (full)."""
    star_path = (
        "M12 1 L15 7 L21 7 L17 11 L19 17 L14 13 L12 20 "
        "L10 13 L5 17 L7 11 L3 7 L9 7 Z"
    )
    clip_x = 3 + fill * 18
    return (
        f'<svg width="16" height="16" viewBox="0 0 24 24" '
        f'aria-hidden="true" focusable="false">'
        f'<defs><clipPath id="starclip"><rect x="0" y="0" '
        f'width="{clip_x:.2f}" height="24"/></clipPath></defs>'
        f'<path d="{star_path}" fill="none" stroke="#9ca3af" stroke-width="1.2"/>'
        f'<path d="{star_path}" fill="#fbbf24" clip-path="url(#starclip)"/>'
        f'</svg>'
    )


def stars_svg_html(rating: float | None) -> str:
    """Return inline HTML for a 5-star rating with fractional fill."""
    if rating is None:
        return "<em>Not retrieved</em>"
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
        f' <span style="font-size:0.9em;color:#666;">({rating} out of 5)</span>'
    )


def _esc(text: str | None | int | float) -> str:
    """Escape a string for safe HTML insertion."""
    return html.escape(str(text or ""), quote=False)


def _link(text: str, url: str | None) -> str:
    """Render a link, opening in a new tab unless it's an internal anchor."""
    if not url:
        return _esc(text)
    if url.startswith("#"):
        return f'<a href="{html.escape(url, quote=True)}">{_esc(text)}</a>'
    return (
        f'<a href="{html.escape(url, quote=True)}" '
        f'target="_blank" rel="noopener noreferrer">{_esc(text)}</a>'
    )


def render_html(gmaps: dict[str, Any], socials: dict[str, Any]) -> str:
    """Render a complete standalone HTML page from gmaps + socials data.

    No Markdown intermediate — direct Python → HTML output.
    """
    now_london = datetime.now(ZoneInfo("Europe/London"))
    timestamp = now_london.strftime("%d %b %Y %H:%M GMT")

    lines: list[str] = []
    lines.append("<!DOCTYPE html>")
    lines.append('<html lang="en">')
    lines.append("<head>")
    lines.append('<meta charset="utf-8">')
    lines.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
    lines.append('<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">')
    lines.append('<meta http-equiv="Pragma" content="no-cache">')
    lines.append('<meta http-equiv="Expires" content="0">')
    lines.append("<title>Herbal Zen (Fulham) — OSINT Profile</title>")
    lines.append("<style>")
    lines.append(HTML_CSS)
    lines.append("</style>")
    lines.append("</head>")
    lines.append("<body>")
    lines.append('<div class="top-panel">')
    lines.append(f'    <div class="timestamp-panel">{_esc(timestamp)}</div>')
    lines.append("</div>")

    # ---- Header ----
    lines.append('<h1>🌿 Herbal Zen — Profile</h1>')
    lines.append(f'<p><strong>Source:</strong> {_esc(gmaps.get("source"))}</p>')
    lines.append(f'<p><strong>Live API:</strong> {gmaps.get("live")}</p>')
    if gmaps.get("live_error"):
        lines.append(f'<p><strong>Live error:</strong> {_esc(gmaps.get("live_error"))}</p>')
    lines.append("")

    # ---- Google Maps Business Details ----
    lines.append('<h2 id="google-maps-business-details">📍 Google Maps Business Details</h2>')
    lines.append(f'<p><strong>Name:</strong> {_esc(gmaps.get("name"))}</p>')
    if gmaps.get("also_known_as"):
        lines.append(f'<p><strong>Also known as:</strong> {_esc(", ".join(gmaps.get("also_known_as", [])))}</p>')
    lines.append(f'<p><strong>Address:</strong> {_esc(gmaps.get("address"))}</p>')
    if gmaps.get("postcode"):
        lines.append(f'<p><strong>Postcode:</strong> {_esc(gmaps.get("postcode"))}</p>')
    if gmaps.get("phone"):
        lines.append(f'<p><strong>Phone:</strong> {_esc(gmaps.get("phone"))} ({_esc(gmaps.get("international_phone"))})</p>')
    if gmaps.get("website"):
        lines.append(f'<p><strong>Website:</strong> {_link("website", gmaps.get("website"))}</p>')
    if gmaps.get("about_us_url"):
        lines.append(f'<p><strong>About Us:</strong> {_link("About Us", gmaps.get("about_us_url"))}</p>')
    if gmaps.get("category"):
        lines.append(f'<p><strong>Category:</strong> {_esc(gmaps.get("category"))}</p>')
    if gmaps.get("place_id"):
        lines.append(f'<p><strong>Place ID:</strong> {_esc(gmaps.get("place_id"))}</p>')
    if gmaps.get("google_maps_url"):
        lines.append(f'<p><strong>Google Maps URL:</strong> {_link("Google Maps", gmaps.get("google_maps_url"))}</p>')
    if gmaps.get("rating") is not None:
        lines.append(f'<p><strong>Rating:</strong> {stars_svg_html(gmaps.get("rating"))}</p>')
    if gmaps.get("review_summary"):
        lines.append("<h3>Recent Google Maps reviews</h3>")
        for rv in gmaps["review_summary"]:
            lines.append(f'<p>{_esc(rv)}</p>')
    if gmaps.get("services_observed"):
        lines.append("<h3>Services observed</h3>")
        lines.append("<ul>")
        for svc in gmaps["services_observed"]:
            lines.append(f"<li>{_esc(svc)}</li>")
        lines.append("</ul>")
    if gmaps.get("hours"):
        lines.append("<h3>Hours (from live Places API)</h3>")
        lines.append("<ul>")
        for entry in gmaps["hours"]:
            lines.append(f"<li>{_esc(entry)}</li>")
        lines.append("</ul>")

    # ---- Companies House ----
    lines.append('<h2 id="companies-house">🏢 Companies House — HERBAL ZEN LTD</h2>')
    lines.append("<p>Registered at Companies House (UK):</p>")
    lines.append(f'<p><strong>Company name:</strong> {_esc(COMPANIES_HOUSE_HARDCODED["company_name"])}</p>')
    lines.append(f'<p><strong>Company number:</strong> {_esc(COMPANIES_HOUSE_HARDCODED["company_number"])}</p>')
    lines.append(f'<p><strong>Incorporation date:</strong> {_esc(COMPANIES_HOUSE_HARDCODED["incorporation_date"])}</p>')
    lines.append(f'<p><strong>Registered office address:</strong> {_esc(COMPANIES_HOUSE_HARDCODED["registered_office_address"])}</p>')
    lines.append(f'<p><strong>Company status:</strong> {_esc(COMPANIES_HOUSE_HARDCODED["company_status"])}</p>')
    lines.append(f'<p><strong>Nature of business (SIC):</strong> {_esc(COMPANIES_HOUSE_HARDCODED["nature_of_business"])}</p>')
    lines.append(f'<p><strong>Latest accounts made up to:</strong> {_esc(COMPANIES_HOUSE_HARDCODED["latest_accounts_made_up_to"])}</p>')
    lines.append("")
    lines.append("<h3>Company officers</h3>")
    lines.append('<div class="table-wrap"><table>')
    lines.append("<thead><tr>")
    lines.append("<th>Officer</th><th>Role</th><th>Date of birth</th><th>Appointed</th><th>Resigned</th><th>Nationality</th><th>Country of residence</th><th>Occupation</th>")
    lines.append("</tr></thead><tbody>")
    for officer in COMPANIES_HOUSE_HARDCODED["officers"]:
        lines.append("<tr>")
        lines.append(f"<td>{_esc(officer['name'])}</td>")
        lines.append(f"<td>{_esc(officer['role'])}</td>")
        lines.append(f"<td>{_esc(officer['date_of_birth'])}</td>")
        lines.append(f"<td>{_esc(officer['appointed'])}</td>")
        lines.append(f"<td>{_esc(officer['resigned'])}</td>")
        lines.append(f"<td>{_esc(officer['nationality'])}</td>")
        lines.append(f"<td>{_esc(officer['country_of_residence'])}</td>")
        lines.append(f"<td>{_esc(officer['occupation'])}</td>")
        lines.append("</tr>")
    lines.append("</tbody></table></div>")
    lines.append(f'<p><strong>Total officers:</strong> {_esc(COMPANIES_HOUSE_HARDCODED["total_officers"])}</p>')
    lines.append(f'<p><strong>Company secretary:</strong> {_esc(COMPANIES_HOUSE_HARDCODED["company_secretary"])}</p>')
    lines.append(f'<p><strong>Changes in company management:</strong> {_esc(COMPANIES_HOUSE_HARDCODED["management_changes"])}</p>')
    lines.append(f'<p><strong>Source:</strong> {_esc(COMPANIES_HOUSE_HARDCODED["source"])}</p>')

    # ---- Socials & Directory Listings ----
    lines.append('<h2 id="socials-directory-listings">📱 Socials & Directories</h2>')
    lines.append("<p>All fetched passively; no login, no scraping, no active enumeration.</p>")
    for platform, info in socials.items():
        if platform == "_meta":
            continue
        lines.append(f'<details><summary>{_esc(platform)}</summary>')
        lines.append(f'<p><strong>URL:</strong> {_link(_esc(info.get("url")), info.get("url"))}</p>')
        if info.get("handle"):
            lines.append(f'<p><strong>Handle:</strong> {_esc(info.get("handle"))}</p>')
        if info.get("address"):
            lines.append(f'<p><strong>Address:</strong> {_esc(info.get("address"))}</p>')
        if info.get("phone"):
            lines.append(f'<p><strong>Phone:</strong> {_esc(info.get("phone"))}</p>')
        if info.get("website"):
            lines.append(f'<p><strong>Website:</strong> {_link("Website", info.get("website"))}</p>')
        if info.get("category"):
            lines.append(f'<p><strong>Category:</strong> {_esc(info.get("category"))}</p>')
        if info.get("hours"):
            lines.append(f'<p><strong>Hours:</strong> {_esc(info.get("hours"))}</p>')
        if info.get("visible_name"):
            lines.append(f'<p><strong>Visible name:</strong> {_esc(info.get("visible_name"))}</p>')
        if info.get("visible_details"):
            lines.append(f'<p><strong>Visible details:</strong> {_esc(info.get("visible_details"))}</p>')
        if info.get("name") and info.get("name") != socials.get(platform, {}).get("visible_name"):
            lines.append(f'<p><strong>Listing name:</strong> {_esc(info.get("name"))}</p>')
        lines.append(f'<p><strong>Source:</strong> {_esc(info.get("source"))}</p>')
        if platform == "trustpilot":
            lines.append(f'<p><strong>Company:</strong> {_esc(info.get("company_name"))}</p>')
            lines.append(f'<p><strong>Website:</strong> {_link("Website", info.get("website"))}</p>')
            lines.append(f'<p><strong>TrustScore:</strong> {_esc(info.get("trust_score"))}</p>')
            lines.append(f'<p><strong>Total reviews:</strong> {_esc(info.get("total_reviews"))}</p>')
            lines.append(f'<p><strong>Star rating breakdown:</strong> {_esc(info.get("star_breakdown"))}</p>')
            lines.append(f'<p><strong>Recent review:</strong> {_esc(info.get("recent_review"))}</p>')
        lines.append("</details>")

    # ---- Footer ----
    lines.append("")
    lines.append('<footer class="seedai-footer">')
    lines.append('    <div class="seedai-brand">')
    lines.append('        <span class="seedai-icon">🌱</span>')
    lines.append('        <span class="seedai-name">seedAI</span>')
    lines.append("    </div>")
    lines.append('    <div class="seedai-notice">')
    lines.append("        Generated by <strong>Project Redress</strong> (UK jurisdiction).")
    lines.append("        All data passively observed from public pages.")
    lines.append("        No scraping, no login, no unauthorised access.")
    lines.append("        Review before use.")
    lines.append("    </div>")
    lines.append("</footer>")

    # ---- Cache-busting reload for iOS Safari ----
    lines.append("<script>")
    lines.append("    // Force a fresh load from the server on first visit so iPhone Safari")
    lines.append("    // does not serve a stale cached copy. sessionStorage prevents a reload loop.")
    lines.append("    if (!sessionStorage.getItem('herbalZenRefreshed')) {")
    lines.append("        sessionStorage.setItem('herbalZenRefreshed', '1');")
    lines.append("        window.location.reload();")
    lines.append("    }")
    lines.append("</script>")
    lines.append("</body>")
    lines.append("</html>")

    return "\n".join(lines)


def get_socials() -> dict[str, dict[str, Any]]:
    """
    Return hardcoded socials & directory listings for Herbal Zen.

    All entries were observed from public pages. None required login or scraping.
    Entries marked 'behind login wall' or 'no content' reflect what was actually
    visible at collection time.
    """
    socials = dict(SOCIALS_HARDCODED)
    socials["_meta"] = {
        "collected_on": "2026-12-06",
        "method": "passive observation of public pages",
        "note": "No scraping, no login, no active enumeration. Some platforms return "
        "little or no content without authentication.",
    }
    return socials


# ---------------------------------------------------------------------------
# Output rendering
# ---------------------------------------------------------------------------
def render_markdown(gmaps: dict[str, Any], socials: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Herbal Zen (Fulham) — Google Maps & Socials Profile")
    lines.append("")
    lines.append(
        f"_Generated {date.today().strftime('%d %B %Y')} by Project Redress "
        "(UK jurisdiction). Read-only profile; nothing is sent automatically._"
    )
    lines.append("")

    lines.append("## Google Maps Business Details")
    lines.append("")
    lines.append(f"- **Source:** {gmaps.get('source')}")
    lines.append(f"- **Live API:** {gmaps.get('live')}")
    if gmaps.get("live_error"):
        lines.append(f"- **Live error:** {gmaps.get('live_error')}")
    lines.append(f"- **Name:** {gmaps.get('name')}")
    lines.append(f"- **Also known as:** {', '.join(gmaps.get('also_known_as', []))}")
    lines.append(f"- **Address:** {gmaps.get('address')}")
    lines.append(f"- **Postcode:** {gmaps.get('postcode')}")
    lines.append(f"- **Phone:** {gmaps.get('phone')}  ({gmaps.get('international_phone')})")
    lines.append(f"- **Website:** {gmaps.get('website')}")
    lines.append(f"- **About Us:** {gmaps.get('about_us_url')}")
    lines.append(f"- **Category:** {gmaps.get('category')}")
    lines.append(f"- **Place ID:** {gmaps.get('place_id')}")
    if gmaps.get("google_maps_url"):
        lines.append(f"- **Google Maps URL:** {gmaps.get('google_maps_url')}")
    if gmaps.get("rating") is not None:
        stars = "⭐" * int(round(gmaps.get("rating")))
        lines.append(f"- **Rating:** {gmaps.get('rating')}/5 {stars}")
    if gmaps.get("review_summary"):
        lines.append("")
        lines.append("### Recent Google Maps reviews")
        for rv in gmaps["review_summary"]:
            lines.append(f"- {rv}")
    lines.append("")
    if gmaps.get("services_observed"):
        lines.append("### Services observed")
        for svc in gmaps["services_observed"]:
            lines.append(f"- {svc}")
        lines.append("")
    if gmaps.get("hours_observed"):
        lines.append("### Hours observed (approximate, varies by listing)")
        hours = gmaps["hours_observed"]
        lines.append(f"- Note: {hours.get('note')}")
        lines.append(f"- Fresha: {hours.get('fresha')}")
        com = hours.get("chamberofcommerce", {})
        for day in ("sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"):
            if com.get(day):
                lines.append(f"- {day.capitalize()}: {com[day]}")
        lines.append("")
    if gmaps.get("hours"):
        lines.append("### Hours (from live Places API)")
        for entry in gmaps["hours"]:
            lines.append(f"- {entry}")
        lines.append("")

    lines.append("## 📋 Companies House — HERBAL ZEN LTD")
    lines.append("")
    lines.append("Registered at Companies House (UK):")
    lines.append("")
    lines.append(f"- **Company name:** {COMPANIES_HOUSE_HARDCODED['company_name']}")
    lines.append(f"- **Company number:** {COMPANIES_HOUSE_HARDCODED['company_number']}")
    lines.append(f"- **Incorporation date:** {COMPANIES_HOUSE_HARDCODED['incorporation_date']}")
    lines.append(f"- **Registered office address:** {COMPANIES_HOUSE_HARDCODED['registered_office_address']} (same as Hackney Clinic branch)")
    lines.append(f"- **Company status:** {COMPANIES_HOUSE_HARDCODED['company_status']}")
    lines.append(f"- **Nature of business (SIC):** {COMPANIES_HOUSE_HARDCODED['nature_of_business']}")
    lines.append(f"- **Latest accounts made up to:** {COMPANIES_HOUSE_HARDCODED['latest_accounts_made_up_to']}")
    lines.append("")
    lines.append("### Company officers")
    lines.append("")
    lines.append("| Officer | Role | Date of birth | Appointed | Resigned | Nationality | Country of residence | Occupation |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for officer in COMPANIES_HOUSE_HARDCODED["officers"]:
        lines.append(
            f"| {officer['name']} | {officer['role']} | {officer['date_of_birth']} | "
            f"{officer['appointed']} | {officer['resigned']} | {officer['nationality']} | "
            f"{officer['country_of_residence']} | {officer['occupation']} |"
        )
    lines.append("")
    lines.append(f"- **Total officers:** {COMPANIES_HOUSE_HARDCODED['total_officers']}")
    lines.append(f"- **Company secretary:** {COMPANIES_HOUSE_HARDCODED['company_secretary']}")
    lines.append(f"- **Changes in company management:** {COMPANIES_HOUSE_HARDCODED['management_changes']}")
    lines.append(f"- **Source:** {COMPANIES_HOUSE_HARDCODED['source']}")
    lines.append("")

    lines.append("## Socials & Directory Listings")
    lines.append("")
    for platform, info in socials.items():
        if platform == "_meta":
            continue
        lines.append(f"### {platform}")
        lines.append(f"- **URL:** {info.get('url')}")
        if info.get("handle"):
            lines.append(f"- **Handle:** {info.get('handle')}")
        if info.get("address"):
            lines.append(f"- **Address:** {info.get('address')}")
        if info.get("phone"):
            lines.append(f"- **Phone:** {info.get('phone')}")
        if info.get("website"):
            lines.append(f"- **Website:** {info.get('website')}")
        if info.get("category"):
            lines.append(f"- **Category:** {info.get('category')}")
        if info.get("hours"):
            lines.append(f"- **Hours:** {info.get('hours')}")
        if info.get("visible_name"):
            lines.append(f"- **Visible name:** {info.get('visible_name')}")
        if info.get("visible_details"):
            lines.append(f"- **Visible details:** {info.get('visible_details')}")
        if info.get("name") and info.get("name") != socials.get(platform, {}).get("visible_name"):
            lines.append(f"- **Listing name:** {info.get('name')}")
        lines.append(f"- **Source:** {info.get('source')}")
        if platform == "trustpilot":
            lines.append(f"- **Company:** {info.get('company_name')}")
            lines.append(f"- **Website:** {info.get('website')}")
            lines.append(f"- **TrustScore:** {info.get('trust_score')}")
            lines.append(f"- **Total reviews:** {info.get('total_reviews')}")
            lines.append(f"- **Star rating breakdown:** {info.get('star_breakdown')}")
            lines.append(f"- **Recent review:** {info.get('recent_review')}")
        lines.append("")

    lines.append("## Meta")
    lines.append(f"- Collected on: {socials.get('_meta', {}).get('collected_on')}")
    lines.append(f"- Method: {socials.get('_meta', {}).get('method')}")
    lines.append(f"- Note: {socials.get('_meta', {}).get('note')}")
    lines.append("")
    lines.append(
        "*All data passively observed from public pages. No scraping, no login, "
        "no unauthorised access. Review before use.*"
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render a hardcoded Google Maps + socials profile for Herbal Zen (Fulham)"
    )
    default_output = Path(__file__).resolve().parent.parent.parent / "index.html"
    parser.add_argument(
        "--output",
        default=str(default_output),
        help="Output HTML file path (defaults to repo-root index.html for GitHub Pages)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    gmaps = get_google_maps_details()
    socials = get_socials()

    html_out = render_html(gmaps, socials)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")

    print(f"HTML written to {out_path}")
    print(f"Business: {gmaps['name']} — {gmaps.get('address')}")
    print(f"Phone: {gmaps.get('phone')}  Website: {gmaps.get('website')}")
    print(f"Live API: {gmaps.get('live')}  Source: {gmaps.get('source')}")
    if gmaps.get("live_error"):
        print(f"Live error: {gmaps['live_error']}")
    print(f"Socials entries: {len([k for k in socials if k != '_meta'])}")
    print("\nNext steps (you must do these yourself):")
    print("  1. Review the output file")
    print("  2. For live Google Maps data, enable the Places API in Google Cloud Console,")
    print("     then set GOOGLE_PLACES_API_KEY and flip USE_LIVE_API = True at the top")
    print("     of this script. No Place ID is needed.")


if __name__ == "__main__":
    main()
