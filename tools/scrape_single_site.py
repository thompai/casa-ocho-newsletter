"""Fetch a URL and return cleaned text, title, and links as JSON."""

import argparse
import datetime
import sys

import requests
from bs4 import BeautifulSoup

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from utils import error_exit, load_env, output_result

load_env()

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def scrape(url: str, timeout: int = 15) -> dict:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
    except requests.exceptions.HTTPError as e:
        error_exit(f"HTTP error fetching {url}: {e}")
    except requests.exceptions.RequestException as e:
        error_exit(f"Request failed for {url}: {e}")

    soup = BeautifulSoup(resp.text, "html.parser")

    # Remove noise
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    title = soup.title.get_text(strip=True) if soup.title else ""
    text = soup.get_text(separator="\n", strip=True)
    links = [
        {"text": a.get_text(strip=True), "href": a.get("href", "")}
        for a in soup.find_all("a", href=True)
        if a.get("href", "").startswith("http")
    ]

    return {
        "url": url,
        "title": title,
        "text": text,
        "links": links[:50],  # cap to avoid runaway output
        "scraped_at": datetime.datetime.now(datetime.UTC).isoformat(),
    }


def main():
    parser = argparse.ArgumentParser(description="Scrape a single URL and return JSON.")
    parser.add_argument("--url", required=True, help="URL to scrape")
    parser.add_argument("--output", help="Optional path to write JSON output")
    parser.add_argument("--timeout", type=int, default=15, help="Request timeout in seconds")
    args = parser.parse_args()

    result = scrape(args.url, timeout=args.timeout)
    output_result(result, args.output)


if __name__ == "__main__":
    main()
