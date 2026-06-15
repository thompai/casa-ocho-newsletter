# Workflow: Schedule Meeting

## Objective
Find available time slots on Google Calendar, propose options to the user, and create a calendar event with all attendees once a slot is confirmed.

## Required Inputs
- `duration_minutes` — how long the meeting should be
- `attendees` — comma-separated list of attendee emails
- `window_start` / `window_end` — the date range to search for availability (e.g. "next 5 business days")
- `title` — event title
- `description` (optional) — meeting agenda or notes

## Tools
- `tools/calendar_list.py` — list existing events to find free slots
- `tools/calendar_create.py` — create the confirmed event

## Steps

1. **List existing events in the window**
   ```
   python tools/calendar_list.py --days-ahead <N> --output .tmp/calendar_events.json
   ```

2. **Identify free slots**
   - Parse the event list and find gaps of at least `duration_minutes` during business hours (9 AM–5 PM in the user's timezone).
   - Present 3–5 options to the user with day, time, and duration.

3. **Confirm the slot**
   - Wait for the user to pick a slot (or propose a different time).
   - Do not create the event until the user confirms.

4. **Create the event**
   ```
   python tools/calendar_create.py \
     --title "<title>" \
     --start "<ISO8601 datetime>Z" \
     --end "<ISO8601 datetime>Z" \
     --description "<description>" \
     --attendees "<comma-separated emails>"
   ```

5. **Report back**
   - Confirm the event was created with its `html_link`.
   - Note that attendees will receive email invitations automatically (`sendUpdates=all`).

## Expected Output
```json
{
  "event_id": "abc123xyz",
  "title": "Weekly Sync",
  "start": "2025-06-20T14:00:00Z",
  "end": "2025-06-20T15:00:00Z",
  "attendees": ["alice@company.com", "bob@company.com"],
  "html_link": "https://www.google.com/calendar/event?eid=...",
  "status": "confirmed"
}
```

## Edge Cases

**No free slots in the window**
- Extend the window by 5 more days and try again.
- If still no slots, report back and ask the user how to proceed (extend further, shorten the meeting, or accept a conflict).

**Attendee calendars not visible**
- `calendar_list.py` only reads the authenticated user's calendar. It cannot see other attendees' availability without their explicit sharing.
- For multi-attendee scheduling with visibility, the user would need to share their Google Calendar or use a scheduling tool like Calendly.

**Timezone handling**
- All times passed to `calendar_create.py` should be UTC (append `Z`).
- When presenting slots to the user, convert to their local timezone for readability.

**Duplicate events**
- Before creating, check `calendar_list.py` output for any event with the same title in the same window to avoid accidental duplicates.

## Notes
- `sendUpdates="all"` means all attendees receive a Google Calendar invitation email immediately on event creation.
- To update an existing event, a separate `calendar_update.py` tool would be needed — flag this if the user asks to reschedule.
