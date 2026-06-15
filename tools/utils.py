"""Shared helpers for all WAT tools."""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv


def load_env():
    """Load .env from project root. Call once at the top of each tool."""
    root = Path(__file__).parent.parent
    load_dotenv(root / ".env")


def get_google_service(service_name: str, version: str, scopes: list[str]):
    """
    Return an authenticated Google API service client.

    Auth strategy (in order):
    1. credentials.json (OAuth 2.0 Desktop App from Google Cloud Console) + cached token.json
    2. Application Default Credentials via `gcloud auth application-default login`

    First run with either strategy opens a browser for OAuth consent.
    Subsequent runs reuse the cached token automatically.
    """
    from googleapiclient.discovery import build

    creds_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
    token_path = os.getenv("GOOGLE_TOKEN_PATH", "token.json")

    # Strategy 1: credentials.json + token.json
    if Path(creds_path).exists() or Path(token_path).exists():
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow

        creds = None
        if Path(token_path).exists():
            creds = Credentials.from_authorized_user_file(token_path, scopes)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(creds_path, scopes)
                creds = flow.run_local_server(port=0)
            Path(token_path).write_text(creds.to_json())

        return build(service_name, version, credentials=creds)

    # Strategy 2: Application Default Credentials (gcloud auth application-default login)
    try:
        import google.auth
        creds, _ = google.auth.default(scopes=scopes)
        return build(service_name, version, credentials=creds)
    except Exception as e:
        error_exit(
            f"No Google credentials found.\n"
            f"Double-click setup_google_auth.bat in the project root to authenticate.\n"
            f"Original error: {e}"
        )


def output_result(data, output_path: str | None = None):
    """Print result as JSON and optionally write to a file."""
    text = json.dumps(data, indent=2, default=str)
    print(text)
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_text(text, encoding="utf-8")


def error_exit(message: str):
    """Print a structured error and exit with code 1."""
    print(json.dumps({"error": message}), file=sys.stderr)
    sys.exit(1)
