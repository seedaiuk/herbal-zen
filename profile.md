# Herbal Zen (Fulham) — OSINT Profile

## Target identification

- **Name:** Herbal Zen (also "Herbal Zen Acupuncture Chinese Massage TCM Clinic")
- **Location:** 415 North End Road, London (Fulham), SW6
- **Business:** Acupuncture, massage, herbal remedies / TCM clinic
- **Domain resolved:** `herbalzen.co.uk` (the input "herbal zen fulham" is not a valid domain name, so the domain chain was run against `herbalzen.co.uk`)
- **Related subdomain:** `new.herbalzen.co.uk` (About Us page)
- **Social / directory listings:**
  - Facebook: https://www.facebook.com/herbalzenuk/
  - All In London: https://www.allinlondon.co.uk/directory/alternative-complementary-medicines/254621-herbal-zen
  - Fresha: https://www.fresha.com/lvp/herbal-zen-acupuncture-chinese-massage-north-end-road-A8518K
  - Treatwell: https://www.treatwell.co.uk/place/herbal-zen-acupuncture-chinese-massage-london/
  - mimoji: https://mimoji.com/gb-en/listing/herbal-zen-fulham-dr-china-acupuncture-chinese-massage-tcm-clinic-sw6/270999
  - chamberofcommerce.uk: https://www.chamberofcommerce.uk/business-directory/england/fulham-broadway/acupuncture-clinic/3145166-herbal-zen-fulham-dr-china-acupuncture-chinese-massage-tcm-clinic-sw6
  - findglocal: https://www.findglocal.com/GB/London/109511008096903/Herbal-Zen

## Socials & directory listings — visible content

All fetched passively; no login, no scraping, no active enumeration.

| Source | Visible info |
|---|---|
| **Facebook** (`facebook.com/herbalzenuk/`) | Only the page name "Herbal Zen | London" is visible. No address, phone, hours, description, posts, website, or category — the rest is behind Facebook's login wall. |
| **About Us** (`new.herbalzen.co.uk/about-us/`) | Business: Herbal Zen, a Traditional Chinese Medicine (TCM) clinic "reconnect[ing] you with your optimal health" using "techniques from ancient Chinese medicine and philosophy." Services: acupuncture, massage, herbal remedies, Chinese herbal therapy, moxibustion, cupping therapy, pregnancy massage, medical massage (acupressure), hypnotherapy, ear candle treatment, reflexology, FREE consultation, 21 Day Metabolic Cleanse. Staff: "highly experienced Chinese medical doctors and massage therapists" (no individual names). Location given as "London and Surrey" (no street address). No phone, email, hours, or social links visible. |
| **All In London** | Address: 415 North End Road, West Kensington, London, SW6 1NS. Phone: 020 7386 0888. Website: http://www.herbalzen.co.uk. Category: Alternative & Complementary Medicines. Listed near Fulham Broadway Tube Station (0.27 miles). No hours or reviews shown. |
| **Fresha** | Address: 415 North End Rd, London SW6 1NS. Phone: +442073860888 ("Call to book"). Website: https://www.herbalzen.co.uk/. Hours: open daily Mon–Sun, 10:00 AM – 11:00 PM. Services: acupuncture listed; Chinese Massage in business name. Note: "The business is not currently affiliated with or partnered with Fresha." No prices, description, reviews, or socials. |
| **Treatwell** | No content returned (page empty). |
| **chamberofcommerce.uk** | Name: "Herbal zen Fulham (Dr China) Acupuncture Chinese Massage TCM Clinic SW6". Address: 415a North End Rd, Fulham Broadway, SW6 1NS. Phone: (207) 386-0888. Website: https://www.herbalzen.co.uk/. Category: Acupuncture Clinic. Hours listed (Sunday and Wed–Sat show "10:00 AM – 10:00 AM", likely a data error). |
| **findglocal** | Not fetched beyond the search-result link. |

## OSINT findings (passive, keyless)

**Exposure grade: D — score 52/100** [exposure herbalzen.co.uk]

| Finding | Severity | Evidence | Citation |
|---|---|---|---|
| No SPF record | high | no `v=spf1` TXT at `herbalzen.co.uk` — domain is spoofable | [exposure spf_missing]; [dns herbalzen.co.uk] |
| No DMARC record | high | no `v=DMARC1` TXT at `_dmarc.herbalzen.co.uk` | [exposure dmarc_missing]; [dns herbalzen.co.uk] |
| DKIM not found on common selectors | info | best-effort only; a custom selector would not be found | [exposure dkim_not_found_common_selectors] |
| HSTS header missing | low | header not present in HTTP response | [exposure hsts_missing] |
| CSP header missing | low | header not present in HTTP response | [exposure csp_missing] |
| X-Content-Type-Options: nosniff missing | low | header not present in HTTP response | [exposure x_content_type_options_missing] |
| No clickjacking protection | low | no X-Frame-Options / CSP frame-ancestors | [exposure frame_protection_missing] |
| Referrer-Policy header missing | info | header not present in HTTP response | [exposure referrer_policy_missing] |
| Domain age | info | registered 2020-03-02 (~6.8 years), registrar One.com A/S, DNSSEC signed, expires 2027-03-02 | [exposure domain_age]; [rdap herbalzen.co.uk] |
| TLS | ok | TLSv1.3, Let's Encrypt, SANs `*.herbalzen.co.uk` + `herbalzen.co.uk`, ~36 days remaining | [exposure tls] |
| MX records | — | four records to `mx1-4.pub.mailpod10-cph3.one.com.` (One.com mail) | [exposure email]; [dns herbalzen.co.uk] |
| Name servers | — | `ns01.one.com.`, `ns02.one.com.` | [rdap herbalzen.co.uk]; [dns herbalzen.co.uk] |
| A record | — | `195.47.247.18` | [dns herbalzen.co.uk] |
| AAAA record | — | `64:ff9b::c32f:f712` | [dns herbalzen.co.uk] |
| Google site-verification TXT | — | `google-site-verification=L09dNAc5-kRgh7xUCZSK9rUhtMwjtZOQ8tqplxmg12w` | [dns herbalzen.co.uk] |

## Tools used

All passive and keyless, run via `uvx --from openosint==2.38.2 openosint --json <tool> <target>`:

- `exposure herbalzen.co.uk` — grade D, email/registration/TLS/HTTP-header checks
- `dns herbalzen.co.uk` — A, AAAA, NS, SOA, MX, TXT records
- `rdap herbalzen.co.uk` — registrar, dates, name servers, status
- `whois herbalzen.co.uk` — **returned no output** (command failed); registration details sourced from RDAP instead
- `dorks herbalzen.co.uk` — builds Google dork search URLs only; sends nothing to the target

**Deliberately not done:** active scanning, subdomain brute-forcing, scraping, social-media lookups beyond the web-search results already returned, and keyed tools (Shodan, Censys, VirusTotal, AbuseIPDB, HIBP breach).

## Errors / not checked

- **whois** — `Whois command returned no output` for `herbalzen.co.uk` [whois herbalzen.co.uk]. Registration details above come from RDAP instead, so nothing is lost.
- **GDELT news search** — unavailable; SSL/EOF error reaching `data.gdeltproject.org` [gdelt "herbal zen fulham": service_unavailable]. No news-layer data gathered.
- **Keyed tools not run:** `search_shodan`, `search_censys`, `search_virustotal`, `search_abuseipdb`, `search_breach` — none keyed here; not needed for this passive look-up.
- **DKIM active probing** — not performed (enumeration; requires `--allow-active`).

## Leads to verify

1. Open the passive dork URLs for `herbalzen.co.uk` manually if deeper footprinting is wanted (they only build Google search URLs; they send nothing): [dorks herbalzen.co.uk]
2. Inspect subdomain `new.herbalzen.co.uk` directly (About Us page found in search results).
3. Review the Facebook page `facebook.com/herbalzenuk/` and the directory listings (Fresha, Treatwell, All In London, chamberofcommerce.uk, findglocal) for contact details and hours.
4. Consider re-running GDELT news search once the service recovers.

## Bottom line

Herbal Zen is a small Fulham TCM/acupuncture clinic whose domain is ~6.8 years old on One.com with working TLS, but its email authentication is weak — **no SPF and no DMARC**, so `@herbalzen.co.uk` is spoofable, and several basic HTTP security headers are missing. That is the clearest actionable exposure.

*Generated as part of the Project Redress evidence folder (UK jurisdiction). All gathering passive and lawful under the Computer Misuse Act 1990 — no unauthorised access, no hack-back.*
