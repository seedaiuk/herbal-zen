#!/usr/bin/env python3
"""
generate.py — md OSINT profile generator (template).
Thin wrapper around profiles/_template/profile_template.py.
"""

import argparse
import sys
from pathlib import Path
from typing import Any

# Make the shared template importable (profiles/_template/).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_template"))

from profile_template import ProfileConfig, main  # noqa: E402


# ---- md configuration ----
CONFIG = ProfileConfig(
    company_name="md",
    company_short="md",
    page_title="md — OSINT Profile",
    h1_emoji="📄",
    h1_text="md — Profile",
    search_query="",
    live_api_enabled=False,
    also_known_as=[],
    gmaps_hardcoded={
        "name": None,
        "address": None,
        "postcode": None,
        "phone": None,
        "international_phone": None,
        "website": None,
        "about_us_url": None,
        "category": None,
        "services_observed": [],
        "place_id": None,
        "rating": None,
        "reviews": None,
        "google_maps_url": None,
        "source": "not yet gathered",
        "collected_on": None,
    },
    socials_hardcoded={},
    companies_house=None,
    session_storage_key="mdRefreshed",
    footer_icon="🌱",
    footer_brand="seedAI",
    output_filename="index.html",
)


def _prompt(label: str, default: str | None = None) -> str:
    """Prompt the user for input, with an optional default value."""
    suffix = f" [{default}]" if default else ""
    value = input(f"{label}{suffix}: ").strip()
    return value or default or ""


def _prompt_bool(label: str, default: bool = False) -> bool:
    """Prompt for a yes/no answer."""
    suffix = "Y/n" if default else "y/N"
    value = input(f"{label} [{suffix}]: ").strip().lower()
    if not value:
        return default
    return value in ("y", "yes", "true", "1")


def _prompt_list(label: str) -> list[str]:
    """Prompt for a comma-separated list."""
    raw = input(f"{label} (comma-separated): ").strip()
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def interactive_config() -> ProfileConfig:
    """Collect md profile data interactively from the terminal."""
    print("\n=== md — Interactive Profile Setup ===\n")

    company_name = _prompt("Company name", CONFIG.company_name)
    page_title = _prompt("Page title", f"{company_name} — OSINT Profile")
    h1_text = _prompt("H1 heading text", company_name)
    search_query = _prompt("Google Places search query", company_name)

    print("\n--- Google Maps details (press Enter to skip) ---")
    gmaps_name = _prompt("Business name", company_name)
    gmaps_address = _prompt("Address")
    gmaps_postcode = _prompt("Postcode")
    gmaps_phone = _prompt("Phone")
    gmaps_international = _prompt("International phone (e.g. +44...)")
    gmaps_website = _prompt("Website URL")
    gmaps_category = _prompt("Category")
    gmaps_services = _prompt_list("Services observed")
    gmaps_source = _prompt("Source note", "placeholder — run live lookup to confirm")

    print("\n--- Socials & Directories ---")
    social_url = _prompt("Primary social/directory URL (press Enter to skip)")
    socials: dict[str, dict[str, Any]] = {}
    if social_url:
        social_name = _prompt("Platform name (e.g. Facebook, Treatwell)", "Website")
        socials[social_name.lower()] = {
            "url": social_url,
            "visible_name": _prompt("Visible name", social_name),
            "visible_details": _prompt("Visible details"),
            "source": "observed (public page)",
        }

    print("\n--- Companies House (press Enter to skip) ---")
    ch_name = _prompt("Company name")
    companies_house = None
    if ch_name:
        companies_house = {
            "company_name": ch_name,
            "company_number": _prompt("Company number"),
            "incorporation_date": _prompt("Incorporation date"),
            "registered_office_address": _prompt("Registered office address"),
            "company_status": _prompt("Company status"),
            "nature_of_business": _prompt("Nature of business (SIC)"),
            "latest_accounts_made_up_to": _prompt("Latest accounts made up to"),
            "officers": [],
            "total_officers": "0",
            "company_secretary": "None listed",
            "management_changes": "None recorded",
            "source": "Companies House",
        }

    print("\n--- Live API ---")
    live_api = _prompt_bool("Enable live Places API lookup?", False)

    print("\n--- Output ---")
    output_filename = _prompt("Output filename", CONFIG.output_filename)

    print("\n=== Configuration complete ===\n")

    return ProfileConfig(
        company_name=company_name,
        company_short=company_name,
        page_title=page_title,
        h1_emoji="📄",
        h1_text=h1_text,
        search_query=search_query,
        live_api_enabled=live_api,
        also_known_as=_prompt_list("Also known as (aliases)"),
        gmaps_hardcoded={
            "name": gmaps_name,
            "address": gmaps_address,
            "postcode": gmaps_postcode,
            "phone": gmaps_phone,
            "international_phone": gmaps_international,
            "website": gmaps_website,
            "about_us_url": None,
            "category": gmaps_category,
            "services_observed": gmaps_services,
            "place_id": None,
            "rating": None,
            "reviews": None,
            "google_maps_url": None,
            "source": gmaps_source,
            "collected_on": None,
        },
        socials_hardcoded=socials,
        companies_house=companies_house,
        session_storage_key="mdRefreshed",
        footer_icon="🌱",
        footer_brand="seedAI",
        output_filename=output_filename,
    )


if __name__ == "__main__":
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Render md OSINT profile")
    parser.add_argument(
        "--output",
        default=None,
        help="Output HTML file path (defaults to index.html next to this script)",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Prompt for profile data interactively in the terminal",
    )
    args = parser.parse_args()

    if args.interactive:
        config = interactive_config()
    else:
        config = CONFIG

    output_path = args.output or Path(__file__).resolve().parent / config.output_filename
    main(config, output_path)
