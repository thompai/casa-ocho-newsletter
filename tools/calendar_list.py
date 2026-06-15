"""List upcoming Google Calendar events and return them as JSON."""

import argparse
import datetime
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from utils import error_exit, get_google_service, load_env, output_result

load_env()

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def list_events(calendar_id: str, days_ahead: int = 7, max_results: int = 50) -> list[dict]:
    service = get_google_service("calendar", "v3", SCOPES)

    now = datetime.datetime.now(datetime.UTC)
    time_min = now.isoformat()
    time_max = (now + datetime.timedelta(days=days_ahead)).isoformat()

    try:
        result = (
            service.events()
            .list(
                calendarId=calendar_id,
                timeMin=time_min,
                timeMax=time_max,
                maxResults=max_results,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
    except Exception as e:
        error_exit(f"Calendar API error: {e}")

    events = []
    for e in result.get("items", []):
        start = e.get("start", {})
        end = e.get("end", {})
        events.append({
            "event_id": e.get("id"),
            "title": e.get("summary", "(no title)"),
            "start": start.get("dateTime", start.get("date", "")),
            "end": end.get("dateTime", end.get("date", "")),
            "location": e.get("location", ""),
            "description": e.get("description", ""),
            "attendees": [a.get("email") for a in e.get("attendees", [])],
            "html_link": e.get("htmlLink", ""),
        })

    return events


def main():
    parser = argparse.ArgumentParser(description="List upcoming calendar events and return JSON.")
    parser.add_argument("--calendar-id", default="primary", help="Calendar ID (default: primary)")
    parser.add_argument("--days-ahead", type=int, default=7, help="How many days to look ahead")
    parser.add_argument("--max-results", type=int, default=50, help="Max events to return")
    parser.add_argument("--output", help="Optional path to write JSON output")
    args = parser.parse_args()

    events = list_events(args.calendar_id, args.days_ahead, args.max_results)
    output_result(events, args.output)


if __name__ == "__main__":
    main()
