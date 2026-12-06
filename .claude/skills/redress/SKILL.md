---
name: redress
description: Runs the 7-agent UK legal redress and defense pipeline on a new incident or target.
---

When the user invokes this skill (`/redress`), execute the 7-agent pipeline in strict sequence:

1. Delegate to `evidence-preserver` to hash and log raw inputs.
2. Delegate to `osint-investigator` to identify the entity/host/registrar.
3. Delegate to `uk-statutory-mapper` to map facts to UK law.
4. Delegate to `notice-drafter` to generate Pre-Action Protocol letters or GDPR erasure notices.
5. **STOP AND REQUEST USER APPROVAL.** Present all drafted notices and filing targets to the user. Never send emails, submit web forms, or trigger external APIs without explicit confirmation.
6. Upon approval, delegate to `regulatory-filer` and `service-tracker`.
7. Finish with `hardening-monitor` to update ongoing watchlists.

Guardrails enforced at every step:
- No hack-back, retaliatory, or unauthorised access (Computer Misuse Act 1990).
- HITL approval required for Letters Before Claim, s.5 Notices, police/ICO/Ofcom referrals, and court filings.
- No demands with menaces (Theft Act 1968 s.21); no blackmail.
- All correspondence objective, factual, and SRA-compliant.
- Full audit trail maintained for CPR Part 31 / PD 57AD disclosure.
