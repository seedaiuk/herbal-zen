#!/usr/bin/env python3
r"""
read_gmail_seedai.py

Reads and exports Gmail messages involving darren@seedai.uk from YOUR account.
Read-only OAuth2 scope — it never sends, deletes, or modifies anything.

Setup (do this BEFORE running):
    1. Google Cloud Console: enable Gmail API for your project
    2. Configure OAuth consent screen (Internal is fine for personal use)
    3. Create OAuth 2.0 Desktop app credentials, download as credentials.json
    4. Save credentials.json to:
       C:\Users\vivobook\my-redress-project\credentials\credentials.json
    5. pip install google-auth-oauthlib google-api-python-client

Run:
    python "C:\Users\vivobook\my-redress-project\scripts\read_gmail_seedai.py"

Outputs:
    - gmail_export/messages/   : one .json file per message
    - gmail_export/index.csv   : summary of every matching message
    - gmail_export/token.json  : your OAuth token (keep this private!)
"""

from __future__ import annotations

import base64
import csv
import json
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
CREDENTIALS_FILE = Path.home() / "my-redress-project" / "credentials" / "credentials.json"
TOKEN_FILE = Path.home() / "my-redress-project" / "credentials" / "token.json"
EXPORT_DIR = Path.home() / "my-redress-project" / "gmail_export"
MESSAGES_DIR = EXPORT_DIR / "messages"
INDEX_FILE = EXPORT_DIR / "index.csv"

TARGET_EMAIL = "darren@seedai.uk"
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
MAX_RESULTS = 500


def authenticate() -> Credentials:
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                print(f"ERROR: credentials.json not found at {CREDENTIALS_FILE}")
                print("See setup steps at the top of this file.")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0, prompt="consent")

        TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        with TOKEN_FILE.open("w", encoding="utf-8") as f:
            f.write(creds.to_json())

    return creds


def get_header(headers: list[dict], name: str) -> str:
    for h in headers:
        if h.get("name", "").lower() == name.lower():
            return h.get("value", "")
    return ""


def decode_body(part: dict) -> str:
    data = part.get("body", {}).get("data")
    if not data:
        return ""
    return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")


def collect_text_parts(payload: dict) -> list[str]:
    parts: list[str] = []

    def walk(node: dict):
        mime = node.get("mimeType", "")
        body = node.get("body", {})
        if mime == "text/plain" and body.get("data"):
            parts.append(decode_body(body))
        for sub in node.get("parts", []) or []:
            walk(sub)

    walk(payload)
    return parts


def export_message(service, msg_id: str, messages_dir: Path) -> dict | None:
    try:
        msg = service.users().messages().get(userId="me", id=msg_id, format="full").execute()
    except HttpError as exc:
        print(f"  [warn] could not fetch {msg_id}: {exc}")
        return None

    payload = msg.get("payload", {})
    headers = payload.get("headers", [])

    subject = get_header(headers, "Subject")
    sender = get_header(headers, "From")
    recipient = get_header(headers, "To")
    date_str = get_header(headers, "Date")
    snippet = msg.get("snippet", "")

    body_parts = collect_text_parts(payload)
    body = "\n".join(body_parts)

    out_path = messages_dir / f"{msg_id}.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(msg, f, indent=2, ensure_ascii=False)

    return {
        "id": msg_id,
        "threadId": msg.get("threadId"),
        "date": date_str,
        "from": sender,
        "to": recipient,
        "subject": subject,
        "snippet": snippet,
        "body_len": len(body),
        "file": out_path.name,
    }


def main() -> None:
    print("=== Gmail Export: messages with darren@seedai.uk ===")
    print(f"Export dir: {EXPORT_DIR}")
    MESSAGES_DIR.mkdir(parents=True, exist_ok=True)

    creds = authenticate()
    service = build("gmail", "v1", credentials=creds)

    query = f'from:{TARGET_EMAIL} OR to:{TARGET_EMAIL}'
    print(f"\nSearch query: {query}")

    all_messages: list[dict] = []
    page_token = None

    while True:
        try:
            result = (
                service.users()
                .messages()
                .list(
                    userId="me",
                    q=query,
                    maxResults=min(500, MAX_RESULTS - len(all_messages)),
                    pageToken=page_token,
                )
                .execute()
            )
        except HttpError as exc:
            print(f"ERROR: Gmail API request failed: {exc}")
            sys.exit(1)

        batch = result.get("messages", [])
        all_messages.extend(batch)
        page_token = result.get("nextPageToken")
        if not page_token or len(all_messages) >= MAX_RESULTS:
            break

    if not all_messages:
        print("No matching messages found.")
        return

    print(f"Found {len(all_messages)} message(s). Exporting...\n")

    rows: list[dict] = []
    for i, m in enumerate(all_messages, 1):
        info = export_message(service, m["id"], MESSAGES_DIR)
        if info:
            rows.append(info)
            print(
                f"  [{i}/{len(all_messages)}] {info['date']} | "
                f"{info['from']} -> {info['to']} | {info['subject'][:60]}"
            )

    with INDEX_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "id", "threadId", "date", "from", "to",
                "subject", "snippet", "body_len", "file",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nDone. {len(rows)} message(s) exported to {MESSAGES_DIR}")
    print(f"Index saved to {INDEX_FILE}")
    print(f"OAuth token saved to {TOKEN_FILE} — keep this private.")


if __name__ == "__main__":
    main()
