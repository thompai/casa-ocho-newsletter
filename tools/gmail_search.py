"""Search Gmail threads and return summaries as JSON."""

import argparse
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from utils import error_exit, get_google_service, load_env, output_result

load_env()

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def search_threads(query: str, max_results: int = 10) -> list[dict]:
    service = get_google_service("gmail", "v1", SCOPES)
    user_id = __import__("os").getenv("GMAIL_USER_ID", "me")

    try:
        resp = (
            service.users()
            .threads()
            .list(userId=user_id, q=query, maxResults=max_results)
            .execute()
        )
    except Exception as e:
        error_exit(f"Gmail API error: {e}")

    threads = resp.get("threads", [])
    results = []

    for t in threads:
        try:
            thread = (
                service.users()
                .threads()
                .get(userId=user_id, id=t["id"], format="metadata",
                     metadataHeaders=["Subject", "From", "Date"])
                .execute()
            )
        except Exception as e:
            error_exit(f"Failed to fetch thread {t['id']}: {e}")

        first_msg = thread["messages"][0]
        headers = {h["name"]: h["value"] for h in first_msg.get("payload", {}).get("headers", [])}

        results.append({
            "thread_id": t["id"],
            "subject": headers.get("Subject", "(no subject)"),
            "from": headers.get("From", ""),
            "date": headers.get("Date", ""),
            "message_count": len(thread["messages"]),
            "snippet": first_msg.get("snippet", ""),
        })

    return results


def main():
    parser = argparse.ArgumentParser(description="Search Gmail threads and return JSON.")
    parser.add_argument("--query", required=True, help="Gmail search query (same syntax as Gmail search bar)")
    parser.add_argument("--max-results", type=int, default=10, help="Maximum number of threads to return")
    parser.add_argument("--output", help="Optional path to write JSON output")
    args = parser.parse_args()

    results = search_threads(args.query, args.max_results)
    output_result(results, args.output)


if __name__ == "__main__":
    main()
