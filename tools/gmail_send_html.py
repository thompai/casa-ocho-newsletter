"""Create a Gmail draft or send an HTML email with inline CID-embedded images.

The HTML template should reference images via CID directly:
  - Logo:        src="cid:logo@wat"
  - Infographic: src="cid:header@wat"

Pass the corresponding files via --logo and --image flags.
Recipients can be a single address (--to) or a named list from config/recipients.json (--list).
"""

import argparse
import base64
import email.mime.image
import email.mime.multipart
import email.mime.text
import imghdr
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from utils import error_exit, get_google_service, load_env, output_result

load_env()

SCOPES = [
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.send",
]

CONFIG_PATH = Path(__file__).parent.parent / "config" / "recipients.json"


def load_recipients(list_name: str) -> list[dict]:
    if not CONFIG_PATH.exists():
        error_exit(f"Recipients config not found: {CONFIG_PATH}")
    data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    lists = data.get("lists", {})
    if list_name not in lists:
        available = ", ".join(lists.keys()) or "(none)"
        error_exit(f"List '{list_name}' not found in config/recipients.json. Available: {available}")
    recipients = lists[list_name]
    if not recipients:
        error_exit(f"List '{list_name}' is empty in config/recipients.json")
    return recipients


def attach_image(msg: email.mime.multipart.MIMEMultipart, file_path: str, cid: str) -> None:
    data = Path(file_path).read_bytes()
    suffix = Path(file_path).suffix.lower().lstrip(".")
    mime_type = "webp" if suffix == "webp" else (imghdr.what(None, data) or suffix or "png")
    part = email.mime.image.MIMEImage(data, _subtype=mime_type)
    part.add_header("Content-ID", f"<{cid}>")
    part.add_header("Content-Disposition", "inline", filename=Path(file_path).name)
    msg.attach(part)


def build_mime_message(
    to: str,
    subject: str,
    html_body: str,
    text_body: str | None,
    logo_path: str | None,
    image_path: str | None,
) -> email.mime.multipart.MIMEMultipart:
    if logo_path or image_path:
        outer = email.mime.multipart.MIMEMultipart("related")
        outer["to"] = to
        outer["subject"] = subject

        alt = email.mime.multipart.MIMEMultipart("alternative")
        if text_body:
            alt.attach(email.mime.text.MIMEText(text_body, "plain", "utf-8"))
        alt.attach(email.mime.text.MIMEText(html_body, "html", "utf-8"))
        outer.attach(alt)

        if logo_path:
            attach_image(outer, logo_path, "logo@wat")
        if image_path:
            attach_image(outer, image_path, "header@wat")

        return outer

    msg = email.mime.multipart.MIMEMultipart("alternative")
    msg["to"] = to
    msg["subject"] = subject
    if text_body:
        msg.attach(email.mime.text.MIMEText(text_body, "plain", "utf-8"))
    msg.attach(email.mime.text.MIMEText(html_body, "html", "utf-8"))
    return msg


def send_or_draft_one(
    service,
    user_id: str,
    to: str,
    subject: str,
    html_body: str,
    text_body: str | None,
    logo_path: str | None,
    image_path: str | None,
    send: bool,
) -> dict:
    mime_msg = build_mime_message(to, subject, html_body, text_body, logo_path, image_path)
    raw = base64.urlsafe_b64encode(mime_msg.as_bytes()).decode()

    try:
        if send:
            result = service.users().messages().send(
                userId=user_id, body={"raw": raw}
            ).execute()
            return {"sent": True, "message_id": result["id"], "to": to}
        else:
            result = service.users().drafts().create(
                userId=user_id, body={"message": {"raw": raw}}
            ).execute()
            return {"draft_id": result["id"], "message_id": result["message"]["id"], "to": to}
    except Exception as e:
        error_exit(f"Gmail API error sending to {to}: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Create an HTML Gmail draft or send it. "
        "Embed images inline by referencing cid:logo@wat and cid:header@wat in the HTML."
    )

    recipient_group = parser.add_mutually_exclusive_group(required=True)
    recipient_group.add_argument("--to", help="Single recipient email address")
    recipient_group.add_argument(
        "--list",
        metavar="LIST_NAME",
        help="Named recipient list from config/recipients.json (e.g. 'test', 'subscribers')",
    )

    parser.add_argument("--subject", required=True, help="Email subject line")
    parser.add_argument("--html-file", required=True, help="Path to the HTML file for the email body")
    parser.add_argument("--text-file", help="Optional plain-text fallback file path")
    parser.add_argument("--logo", help="Path to the logo image (embedded as cid:logo@wat)")
    parser.add_argument("--image", help="Path to the infographic image (embedded as cid:header@wat)")
    parser.add_argument("--send", action="store_true", help="Send immediately instead of creating a draft")
    parser.add_argument("--output", help="Optional path to write JSON result")
    args = parser.parse_args()

    html_body = Path(args.html_file).read_text(encoding="utf-8")
    text_body = Path(args.text_file).read_text(encoding="utf-8") if args.text_file else None

    # Resolve recipient list
    if args.list:
        recipients = load_recipients(args.list)
    else:
        recipients = [{"email": args.to, "name": ""}]

    service = get_google_service("gmail", "v1", SCOPES)
    user_id = os.getenv("GMAIL_USER_ID", "me")

    results = []
    for r in recipients:
        result = send_or_draft_one(
            service, user_id,
            r["email"], args.subject,
            html_body, text_body,
            args.logo, args.image,
            args.send,
        )
        result["name"] = r.get("name", "")
        results.append(result)

    output_data = results[0] if len(results) == 1 else {"results": results, "count": len(results)}
    output_result(output_data, args.output)


if __name__ == "__main__":
    main()
