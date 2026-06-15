"""Create a Gmail draft and return the draft ID as JSON."""

import argparse
import base64
import email.mime.text
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from utils import error_exit, get_google_service, load_env, output_result

load_env()

SCOPES = ["https://www.googleapis.com/auth/gmail.compose"]


def create_draft(to: str, subject: str, body: str) -> dict:
    service = get_google_service("gmail", "v1", SCOPES)
    user_id = __import__("os").getenv("GMAIL_USER_ID", "me")

    mime_msg = email.mime.text.MIMEText(body)
    mime_msg["to"] = to
    mime_msg["subject"] = subject

    raw = base64.urlsafe_b64encode(mime_msg.as_bytes()).decode()

    try:
        draft = (
            service.users()
            .drafts()
            .create(userId=user_id, body={"message": {"raw": raw}})
            .execute()
        )
    except Exception as e:
        error_exit(f"Gmail API error creating draft: {e}")

    return {
        "draft_id": draft["id"],
        "message_id": draft["message"]["id"],
        "to": to,
        "subject": subject,
    }


def main():
    parser = argparse.ArgumentParser(description="Create a Gmail draft and return JSON.")
    parser.add_argument("--to", required=True, help="Recipient email address")
    parser.add_argument("--subject", required=True, help="Email subject")
    parser.add_argument("--body", required=True, help="Email body (plain text)")
    parser.add_argument("--output", help="Optional path to write JSON output")
    args = parser.parse_args()

    result = create_draft(args.to, args.subject, args.body)
    output_result(result, args.output)


if __name__ == "__main__":
    main()
