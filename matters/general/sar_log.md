# SAR Log — Subject Access Requests (UK GDPR Art. 15)

**Project:** Project Redress (UK, England & Wales)  
**Statutory basis:** UK GDPR Art. 15 (right of access), Art. 12(3) (1-month response)  
**Prepared by:** Project Redress drafting agent (`04-notice-drafter`)  
**Dispatch gate:** `06-service-tracker` — no SAR is sent without explicit user approval

## Instructions

Each SAR entry below records a draft letter ready for your review.  
**You must review, sign, and send each SAR yourself.** Nothing is sent automatically.

When you send one, update this log with: date sent, method, proof of delivery, and the statutory deadline (1 calendar month from sending).

---

## SAR entries

| # | Organisation | Date drafted | Date sent | Method | Deadline | Status | Proof ref |
|---|-------------|--------------|-----------|--------|----------|--------|-----------|
|   |             |              |           |        |          |        |           |

---

## How to add a new SAR

Run the generator:

```powershell
python "C:\Users\vivobook\my-redress-project\scripts\sar_generator.py" ^
  --organisation "Example Organisation" ^
  --address "123 Example Street, London, SW1A 1AA" ^
  --data-types "email logs, CCTV footage, HR records" ^
  --requester-name "Your Full Name" ^
  --requester-address "Your Address" ^
  --requester-email "you@example.com" ^
  --output "sar_drafts/sar_ExampleOrg_20261121.md"
```

Then review the generated `.md` file, sign it, and send it yourself.  
Update this log once sent.

---

## Escalation if no response

- **Day 30+**: Send a follow-up chaser referencing the original SAR and the missed deadline.
- **Day 60+ (no satisfactory response)**: Consider complaining to the Information Commissioner's Office (ICO) via ico.org.uk/make-a-complaint.
- Keep copies of all correspondence for CPR Part 31 / PD 57AD disclosure readiness.
