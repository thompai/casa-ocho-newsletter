"""Create a Google Calendar event and return the created event as JSON."""

import argparse
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from utils import error_exit, get_google_service, load_env, output_result

load_env()

SCOPES = ["https://www.googleapis.com/auth/calendar.events"]


def create_event(
    title: str,
    start: str,
    end: str,
    description: str = "",
    attendees: list[str] | None = None,
    calendar_id: str = "primary",
) -> dict:
    service = get_google_service("calendar", "v3", SCOPES)

    event_body = {
        "summary": title,
        "description": description,
        "start": {"dateTime": start, "timeZone": "UTC"},
        "end": {"dateTime": end, "timeZone": "UTC"},
    }

    if attendees:
        event_body["attendees"] = [{"email": a.strip()} for a in attendees if a.strip()]

    try:
        created = (
            service.events()
            .insert(calendarId=calendar_id, body=event_body, sendUpdates="all")
            .execute()
        )
    except Exception as e:
        error_exit(f"Calendar API error: {e}")

    return {
        "event_id": created.get("id"),
        "title": created.get("summary"),
        "start": created.get("start", {}).get("dateTime"),
        "end": created.get("end", {}).get("dateTime"),
        "attendees": [a.get("email") for a in created.get("attendees", [])],
        "html_link": created.get("htmlLink"),
        "status": created.get("status"),
    }


def main():
    parser = argparse.ArgumentParser(description="Create a Google Calendar event and return JSON.")
    parser.add_argument("--title", required=True, help="Event title")
    parser.add_argument("--start", required=True, help="Start time in ISO 8601 format (e.g. 2025-06-20T14:00:00Z)")
    parser.add_argument("--end", required=True, help="End time in ISO 8601 format")
    parser.add_argument("--description", default="", help="Event description")
    parser.add_argument("--attendees", default="", help="Comma-separated list of attendee emails")
    parser.add_argument("--calendar-id", default="primary", help="Calendar ID (default: primary)")
    parser.add_argument("--output", help="Optional path to write JSON output")
    args = parser.parse_args()

    attendees = [a for a in args.attendees.split(",") if a.strip()] if args.attendees else []

    result = create_event(
        title=args.title,
        start=args.start,
        end=args.end,
        description=args.description,
        attendees=attendees,
        calendar_id=args.calendar_id,
    )
    output_result(result, args.output)


if __name__ == "__main__":
    main()
