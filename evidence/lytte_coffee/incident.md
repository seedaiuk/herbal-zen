# Other Incident — Lytte Coffee, Fulham

**Status:** Separate entry — not related to Neil-Monticelli Harley-Rüdd  
**Date created:** 2026-11-21

## Business details

| Field | Details |
|-------|---------|
| Name | Lytte Coffee (also listed as Listen Coffee) |
| Address | 345 North End Rd, London SW6 1NN |
| Phone | 07462 032169 |
| Hours | Daily, 7 am – 5 pm |

## Domain registration (RDAP)

| Field | Details |
|-------|---------|
| Domain | lytte.co.uk |
| Registrar | Namecheap, Inc. |
| Registered | 2024-05-22 |
| Expires | 2027-05-22 |
| Name servers | dns1.registrar-servers.com., dns2.registrar-servers.com. |
| Status | client transfer prohibited |
| Registrant contact | Redacted (ICANN policy) |

## DNS records

| Record type | Value |
|-------------|-------|
| A | 167.99.196.255 |
| AAAA | 64:ff9b::a763:c4ff (IPv4-mapped IPv6) |
| NS | dns1.registrar-servers.com., dns2.registrar-servers.com. |
| MX | 10 mx1.emailsrvr.com / 20 mx2.emailsrvr.com |
| SPF | v=spf1 a mx include:emailsrvr.com include:_spf.elasticemail.com ~all |
| DMARC | v=DMARC1; p=none; |
| DKIM | Not checked (selector probing requires active enumeration) |

## IP intelligence (167.99.196.255)

| Field | Value |
|-------|-------|
| Hostname | 778215.cloudwaysapps.com |
| Organization | AS14061 DigitalOcean, LLC |
| City | London |
| Region | England |
| Country | GB (United Kingdom) |
| Coordinates | 51.5085, -0.1257 |
| Timezone | Europe/London |

## Email security posture

- **SPF:** `v=spf1 a mx include:emailsrvr.com include:_spf.elasticemail.com ~all` — SoftFail policy; emails failing SPF checks are marked but not outright rejected. Weak policy.
- **DMARC:** `v=DMARC1; p=none;` — Monitoring only; no enforcement. Receivers are instructed to take no action on DMARC failures.
- **DKIM:** Could not be verified without active selector probing.
- **MX provider:** emailsrvr.com (Rackspace), with ElasticEmail also authorized in SPF.
- **Assessment:** These settings suggest the domain's email is not fully hardened against spoofing/phishing.

## Breach check

Not applicable — domain-level lookup only; breach databases (e.g., HaveIBeenPwned) require an email address or username.

## Key findings & conclusion

1. **Domain age:** Registered May 2024 — less than a year old, which can be a risk indicator for newly created domains.
2. **Hosting:** Resolves to 778215.cloudwaysapps.com on DigitalOcean infrastructure in London, UK — a common cloud/managed hosting stack.
3. **Email:** Uses Rackspace (emailsrvr.com) with ElasticEmail also authorized in SPF.
4. **Security gaps:** SPF softfail (~all) and DMARC p=none leave the domain vulnerable to email spoofing. DKIM status unknown.
5. **Registrar:** Namecheap with privacy/redaction enabled for registrant details.

## What happened

[Fill in — date, time, who was involved, what occurred]

## Evidence

| File | Description | Location |
|------|-------------|----------|
| | | |

---

Tell me what happened and I'll fill in the details.
