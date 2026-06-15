# Workflow: Gmail Triage

## Objective
Search a Gmail inbox for relevant threads, classify them, draft replies where appropriate, and surface a summary for the user to review before anything is sent.

## Required Inputs
- `query` — Gmail search query (same syntax as the Gmail search bar, e.g. `is:unread from:boss@company.com`)
- `intent` — what to do with the results (e.g. "summarize", "draft a reply", "flag important ones")

## Tools
- `tools/gmail_search.py` — find threads
- `tools/gmail_draft.py` — create drafts (does NOT send)

## Steps

1. **Search for threads**
   ```
   python tools/gmail_search.py --query "<query>" --max-results 20 --output .tmp/gmail_threads.json
   ```

2. **Classify results**
   Read `.tmp/gmail_threads.json` and group threads by urgency or topic based on subject, sender, and snippet. Present the summary to the user.

3. **Draft replies (only if requested)**
   For each thread that needs a reply, confirm the recipient, subject, and body with the user before creating a draft:
   ```
   python tools/gmail_draft.py --to "<email>" --subject "<subject>" --body "<body>" --output .tmp/draft_result.json
   ```
   - **Never send email directly.** Always create a draft and confirm with the user.

4. **Report back**
   Summarize what was found and what drafts were created. Include Gmail links if available.

## Expected Output
A structured summary of threads plus draft IDs for any emails staged for sending:
```json
[
  {
    "thread_id": "abc123",
    "subject": "Q2 Report",
    "from": "boss@company.com",
    "date": "Mon, 15 Jun 2025 09:00:00 +0000",
    "message_count": 3,
    "snippet": "Please review the attached..."
  }
]
```

## Edge Cases

**Query returns no results**
- Broaden the query (remove date filters, check spelling) and retry once.
- If still empty, report back clearly rather than silently returning nothing.

**Thread has many messages**
- `gmail_search.py` fetches metadata only (subject, from, date, snippet). For full thread content, the tool would need extending — flag this if the user needs body text.

**Draft scope vs. send scope**
- `gmail_draft.py` uses the `gmail.compose` scope, which can only create drafts, not send.
- If the user wants to send directly in the future, a separate `gmail_send.py` tool with explicit user approval in the workflow is needed.

## Notes
- Google OAuth consent will request `gmail.readonly` (search) and `gmail.compose` (drafts) separately on first run.
- The combined token is cached in `token.json`. If scopes change, delete `token.json` to re-authorize.
