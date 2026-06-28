#!/usr/bin/env python3
"""Daily briefing: unread emails + today's calendar events."""
import sys
import json
from datetime import datetime

from .shared import log
from .config import TIMEZONE, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


def build_briefing():
    from zoneinfo import ZoneInfo
    now = datetime.now(ZoneInfo(TIMEZONE))
    date_str = now.strftime("%d.%m.%Y, %A")
    lines = [f"☀️ Утренняя сводка — {date_str}", ""]

    try:
        from .calendar import list_today_events
        events = list_today_events()
        if events:
            lines.append("📅 События сегодня:")
            for e in events:
                start = e["start"].replace("T", " ")[:16] if "T" in e["start"] else e["start"]
                lines.append(f"  • {start} — {e['summary']}")
        else:
            lines.append("📅 Событий на сегодня нет")
    except Exception as ex:
        lines.append(f"📅 Ошибка календаря: {ex}")

    lines.append("")

    try:
        from .gmail import list_unread
        unread = list_unread(max_results=5)
        if unread:
            lines.append(f"📧 Непрочитанных писем: {len(unread)} (показаны первые 5)")
            for m in unread:
                subj = m["subject"][:50] if m["subject"] else "(без темы)"
                sender = m["from"][:30]
                lines.append(f"  • {subj}\n    от: {sender}")
        else:
            lines.append("📧 Непрочитанных писем нет")
    except Exception as ex:
        lines.append(f"📧 Ошибка почты: {ex}")

    lines.append("\nХорошего дня!")
    return "\n".join(lines)


def send_telegram(text):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        log.warning("Telegram not configured.")
        return False
    import requests
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        resp = requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": text}, timeout=30)
        resp.raise_for_status()
        return True
    except Exception as e:
        log.error(f"Failed to send Telegram message: {e}")
        return False


def run_briefing(delivery="stdout"):
    message = build_briefing()
    if delivery == "telegram":
        if send_telegram(message):
            log.info("Briefing sent via Telegram.")
        else:
            print(message)
    else:
        print(message)
    return message


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--telegram", action="store_true")
    args = parser.parse_args()
    run_briefing(delivery="telegram" if args.telegram else "stdout")


if __name__ == "__main__":
    main()
