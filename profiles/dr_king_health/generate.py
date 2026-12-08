#!/usr/bin/env python3
"""
generate.py — Dr King Health OSINT profile generator (template).

Thin wrapper around profiles/_template/profile_template.py.
Provides a placeholder Dr King Health ProfileConfig — all data is empty
until lookups are run. All shared rendering logic lives in the template.
"""

import sys
from pathlib import Path

# Make the shared template importable from this profile folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_template"))

from profile_template import ProfileConfig, main  # noqa: E402


# ---- Dr King Health configuration (placeholder — fill in when ready) ----
CONFIG = ProfileConfig(
    company_name="Dr King Health",
    company_short="Dr King Health",
    page_title="Dr King Health — OSINT Profile",
    h1_emoji="🏥",
    h1_text="Dr King Health — Profile",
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
    session_storage_key="drKingHealthRefreshed",
    footer_icon="🌱",
    footer_brand="seedAI",
    output_filename="index.html",
)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Render Dr King Health OSINT profile")
    parser.add_argument("--output", default=None, help="Output HTML file path")
    args = parser.parse_args()
    main(CONFIG, args.output)
