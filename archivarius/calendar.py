#!/usr/bin/env python3
"""Google Calendar operations: list today, date, upcoming, create, delete."""
import sys
import json
import argparse
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from .shared import get_calendar_service, log
from .config import TIMEZONE


def _parse_date(date_str):
    return datetime.strptime(date_str, "%Y-%m-%d").date()


def _now():
    return datetime.now(ZoneInfo(TIMEZONE))


def _fmt_event(e):
    return {
        "id": e["id"],
        "summary": e.get("summary", "(без названия)"),
        "start": e["start"].get("dateTime", e["start"].get("date", "")),
        "end": e["end"].get("dateTime", e["end"].get("date", "")),
        "location": e.get("location", ""),
        "description": e.get("description", "")[:200],
    }


def list_today_events():
    svc = get_calendar_service()
    now = _now()
    start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    end = now.replace(hour=23, minute=59, second=59, microsecond=0).isoformat()
    res = svc.events().list(
        calendarId="primary",
        timeMin=start,
        timeMax=end,
        singleEvents=True,
        orderBy="startTime",
    ).execute()
    return [_fmt_event(e) for e in res.get("items", [])]


def list_date_events(date_str):
    svc = get_calendar_service()
    target_date = _parse_date(date_str)
    tz = ZoneInfo(TIMEZONE)
    start = datetime.combine(target_date, datetime.min.time(), tz).isoformat()
    end = datetime.combine(target_date, datetime.max.time().replace(microsecond=0), tz).isoformat()
    res = svc.events().list(
        calendarId="primary",
        timeMin=start,
        timeMax=end,
        singleEvents=True,
        orderBy="startTime",
    ).execute()
    return [_fmt_event(e) for e in res.get("items", [])]


def list_upcoming_events(days=7, max_results=20):
    svc = get_calendar_service()
    now = _now()
    time_end = (now + timedelta(days=days)).isoformat()
    res = svc.events().list(
        calendarId="primary",
        timeMin=now.isoformat(),
        timeMax=time_end,
        singleEvents=True,
        orderBy="startTime",
        maxResults=max_results,
    ).execute()
    return [_fmt_event(e) for e in res.get("items", [])]


def create_event(summary, start_dt, end_dt, description="", location=""):
    svc = get_calendar_service()
    event = {
        "summary": summary,
        "location": location,
        "description": description,
        "start": {"dateTime": start_dt, "timeZone": TIMEZONE},
        "end": {"dateTime": end_dt, "timeZone": TIMEZONE},
    }
    created = svc.events().insert(calendarId="primary", body=event).execute()
    return {"status": "created", "id": created["id"], "link": created.get("htmlLink", "")}


def delete_event(event_id):
    svc = get_calendar_service()
    svc.events().delete(calendarId="primary", eventId=event_id).execute()
    return {"status": "deleted", "id": event_id}


def main():
    parser = argparse.ArgumentParser(description="Archivarius Calendar tool")
    parser.add_argument("command", choices=["today", "date", "upcoming", "create", "delete"])
    parser.add_argument("args", nargs="*")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--max", type=int, default=20)
    args = parser.parse_args()

    try:
        if args.command == "today":
            print(json.dumps(list_today_events(), ensure_ascii=False, indent=2))
        elif args.command == "date":
            if not args.args:
                raise ValueError("Provide date: python -m archivarius.calendar date YYYY-MM-DD")
            print(json.dumps(list_date_events(args.args[0]), ensure_ascii=False, indent=2))
        elif args.command == "upcoming":
            print(json.dumps(list_upcoming_events(args.days, args.max), ensure_ascii=False, indent=2))
        elif args.command == "create":
            if len(args.args) < 3:
                raise ValueError("Usage: create <summary> <start_dt> <end_dt> [description] [location]")
            desc = args.args[3] if len(args.args) > 3 else ""
            loc = args.args[4] if len(args.args) > 4 else ""
            print(json.dumps(create_event(args.args[0], args.args[1], args.args[2], desc, loc),
                             ensure_ascii=False, indent=2))
        elif args.command == "delete":
            if not args.args:
                raise ValueError("Provide event id: python -m archivarius.calendar delete <event_id>")
            print(json.dumps(delete_event(args.args[0]), ensure_ascii=False, indent=2))
    except Exception as e:
        log.error(f"Calendar command failed: {e}")
        print(json.dumps({"error": str(e)}, ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
