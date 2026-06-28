#!/usr/bin/env python3
"""Gmail operations: list unread, read, send, trash, search."""
import sys
import json
import base64
import argparse
from email.mime.text import MIMEText

from .shared import get_gmail_service, log


def _headers(msg):
    return {h["name"]: h["value"] for h in msg["payload"].get("headers", [])}


def _decode_body(payload):
    body = ""
    if "parts" in payload:
        for part in payload["parts"]:
            if part["mimeType"] == "text/plain":
                data = part["body"].get("data", "")
                if data:
                    body = base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="replace")
                    break
    elif payload.get("body", {}).get("data"):
        data = payload["body"]["data"]
        body = base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="replace")
    return body


def list_unread(max_results=10):
    svc = get_gmail_service()
    res = svc.users().messages().list(userId="me", q="is:unread", maxResults=max_results).execute()
    messages = res.get("messages", [])
    result = []
    for m in messages:
        msg = svc.users().messages().get(userId="me", id=m["id"], format="metadata",
              metadataHeaders=["From", "Subject", "Date"]).execute()
        headers = _headers(msg)
        result.append({
            "id": m["id"],
            "from": headers.get("From", ""),
            "subject": headers.get("Subject", ""),
            "date": headers.get("Date", ""),
            "snippet": msg.get("snippet", "")[:120],
        })
    return result


def read_message(msg_id):
    svc = get_gmail_service()
    msg = svc.users().messages().get(userId="me", id=msg_id, format="full").execute()
    headers = _headers(msg)
    body = _decode_body(msg["payload"])
    svc.users().messages().modify(userId="me", id=msg_id, body={"removeLabelIds": ["UNREAD"]}).execute()
    return {
        "id": msg_id,
        "from": headers.get("From", ""),
        "subject": headers.get("Subject", ""),
        "date": headers.get("Date", ""),
        "body": body[:3000],
    }


def send_message(to, subject, body_text):
    svc = get_gmail_service()
    msg = MIMEText(body_text, _charset="utf-8")
    msg["to"] = to
    msg["subject"] = subject
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    sent = svc.users().messages().send(userId="me", body={"raw": raw}).execute()
    return {"status": "sent", "id": sent.get("id"), "to": to, "subject": subject}


def trash_message(msg_id):
    svc = get_gmail_service()
    svc.users().messages().trash(userId="me", id=msg_id).execute()
    return {"status": "trashed", "id": msg_id}


def search_messages(query, max_results=10):
    svc = get_gmail_service()
    res = svc.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
    messages = res.get("messages", [])
    result = []
    for m in messages:
        msg = svc.users().messages().get(userId="me", id=m["id"], format="metadata",
              metadataHeaders=["From", "Subject", "Date"]).execute()
        headers = _headers(msg)
        result.append({
            "id": m["id"],
            "from": headers.get("From", ""),
            "subject": headers.get("Subject", ""),
            "date": headers.get("Date", ""),
            "snippet": msg.get("snippet", "")[:120],
        })
    return result


def main():
    parser = argparse.ArgumentParser(description="Archivarius Gmail tool")
    parser.add_argument("command", choices=["list_unread", "read", "send", "trash", "search"])
    parser.add_argument("args", nargs="*")
    parser.add_argument("--max", type=int, default=10)
    parser.add_argument("--confirm", action="store_true",
                        help="Required for actually sending an email.")
    args = parser.parse_args()

    try:
        if args.command == "list_unread":
            print(json.dumps(list_unread(args.max), ensure_ascii=False, indent=2))
        elif args.command == "read":
            if not args.args:
                raise ValueError("Provide message id: python -m archivarius.gmail read <msg_id>")
            print(json.dumps(read_message(args.args[0]), ensure_ascii=False, indent=2))
        elif args.command == "send":
            if len(args.args) < 3:
                raise ValueError("Usage: python -m archivarius.gmail send --confirm <to> <subject> <body>")
            if not args.confirm:
                raise ValueError(
                    "Sending email requires --confirm flag. "
                    "To prepare a draft instead, use python -m archivarius.draft"
                )
            print(json.dumps(send_message(args.args[0], args.args[1], args.args[2]), ensure_ascii=False, indent=2))
        elif args.command == "trash":
            if not args.args:
                raise ValueError("Provide message id: python -m archivarius.gmail trash <msg_id>")
            print(json.dumps(trash_message(args.args[0]), ensure_ascii=False, indent=2))
        elif args.command == "search":
            if not args.args:
                raise ValueError("Provide search query: python -m archivarius.gmail search <query>")
            print(json.dumps(search_messages(args.args[0], args.max), ensure_ascii=False, indent=2))
    except Exception as e:
        log.error(f"Gmail command failed: {e}")
        print(json.dumps({"error": str(e)}, ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
