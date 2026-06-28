#!/usr/bin/env python3
"""Prepare a Gmail draft without sending it."""
import sys
import json
import base64
import argparse
from email.mime.text import MIMEText

from .shared import get_gmail_service, log


def prepare_draft(to, subject, body_text):
    svc = get_gmail_service()
    msg = MIMEText(body_text, _charset="utf-8")
    msg["to"] = to
    msg["subject"] = subject
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    draft = {"message": {"raw": raw}}
    created = svc.users().drafts().create(userId="me", body=draft).execute()
    return {
        "status": "draft_created",
        "id": created.get("id"),
        "message_id": created.get("message", {}).get("id"),
        "to": to,
        "subject": subject,
    }


def main():
    parser = argparse.ArgumentParser(description="Archivarius draft preparation")
    parser.add_argument("to")
    parser.add_argument("subject")
    parser.add_argument("body")
    args = parser.parse_args()

    try:
        result = prepare_draft(args.to, args.subject, args.body)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as e:
        log.error(f"Draft creation failed: {e}")
        print(json.dumps({"error": str(e)}, ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
