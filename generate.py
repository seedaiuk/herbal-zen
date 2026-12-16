#!/usr/bin/env python3
"""
generate.py — Herbal Zen (Fulham) OSINT profile generator.

Thin wrapper around profiles/_template/profile_template.py.
Provides the Herbal Zen ProfileConfig; all shared rendering logic lives
in the template.
"""

import sys
from pathlib import Path

# Make the shared template importable from this profile folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_template"))

from profile_template import ProfileConfig, main  # noqa: E402


# ---- Herbal Zen configuration ----
CONFIG = ProfileConfig(
    company_name="Herbal Zen",
    company_short="Herbal Zen",
    page_title="Herbal Zen (Fulham) — OSINT Profile",
    h1_emoji="🌿",
    h1_text="Herbal Zen — Profile",
    search_query="Herbal Zen Acupuncture Chinese Massage 415 North End Road London SW6 1NS",
    live_api_enabled=True,
    also_known_as=[
        "Herbal Zen Acupuncture Chinese Massage",
        "Herbal Zen Acupuncture Chinese Massage TCM Clinic",
        "Herbal zen Fulham (Dr China)",
    ],
    gmaps_hardcoded={
        "name": "Herbal Zen",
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
    },
    socials_hardcoded={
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
    },
    companies_house={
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
    },
    session_storage_key="herbalZenRefreshed",
    footer_icon="🌱",
    footer_brand="seedAI",
    output_filename="index.html",
    css_url="https://seedaiuk.github.io/redress/global.css",
    js_url="https://seedaiuk.github.io/redress/global.js",
)


if __name__ == "__main__":
    from pathlib import Path

    main(
        CONFIG,
        output_path=Path(__file__).resolve().parent / CONFIG.output_filename,
    )
