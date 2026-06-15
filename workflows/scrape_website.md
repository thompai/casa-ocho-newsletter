# Workflow: Scrape Website

## Objective
Fetch content from one or more URLs and return structured data (title, body text, links) for downstream processing.

## Required Inputs
- `url` — the target URL (or a list of URLs for batch scraping)
- `output` (optional) — path in `.tmp/` to save the JSON result

## Tool
`tools/scrape_single_site.py`

## Steps

1. **Confirm the URL is scrapable**
   - If the URL is a login-protected page, an SPA (React/Vue), or a known bot-blocking site (LinkedIn, Instagram), warn the user before proceeding. Static HTML sites and most news/blog pages work fine.

2. **Run the tool**
   ```
   python tools/scrape_single_site.py --url <URL> --output .tmp/scraped.json
   ```

3. **Check the output**
   - If `text` is empty or very short (< 200 chars), the page is likely JS-rendered. See **Edge Cases** below.
   - If the HTTP status is 403/429, the site blocked the request. See **Edge Cases**.

4. **Pass the result to the next step**
   - Use `text` for summarization, extraction, or classification tasks.
   - Use `links` to discover additional URLs for multi-page scraping.

## Expected Output
```json
{
  "url": "https://example.com",
  "title": "Page Title",
  "text": "Body text stripped of HTML...",
  "links": [{"text": "Link text", "href": "https://..."}],
  "scraped_at": "2025-06-15T10:00:00Z"
}
```

## Edge Cases

**JS-rendered pages (React/Vue/Next.js SPAs)**
- `text` will be near-empty because `requests` doesn't execute JavaScript.
- Solution: Use a browser-based tool (Playwright). Flag this to the user and ask before adding a new dependency.

**Rate limiting / 429 errors**
- Add a delay between requests when scraping multiple pages.
- Check if the site has an official API — prefer that over scraping.

**403 Forbidden**
- Some sites block common scraper user-agents.
- The tool already sets a realistic browser User-Agent, but some sites check more signals.
- Do not attempt to bypass bot detection without user approval.

**Pagination**
- Scrape the first page, extract "next page" links from `links`, and iterate.
- Stop if you've scraped more than 20 pages — confirm with the user before going deeper.

## Notes
- Always save to `.tmp/` — scraped data is intermediate, not a deliverable.
- If the user needs the data in a Google Sheet, use `tools/sheets_write.py` after extracting the relevant fields.
