# Newsletter Automation Workflow

## Objective
Given a topic, research it, write a styled HTML newsletter, generate infographic images, and deliver it to the recipient's inbox (or draft for review).

## Required Inputs
- **Topic**: The newsletter subject (provided by the user each run)
- **Recipient**: Default `thomasferacero@gmail.com` (testing); update for real sends

## Prerequisites
- No API key needed for research or writing — Claude handles those steps directly in the conversation
- `OPENAI_API_KEY` or `GEMINI_API_KEY` in `.env` — only needed for image generation (optional)
- Gmail is sent via the **MCP Gmail connection** (already authenticated — no setup needed)
- `gmail_send_html.py` is available for inline image embedding once you have a Google Cloud OAuth client, but is not required for the current workflow

---

## Step-by-Step Execution

### Step 1 — Research & write (Claude does this directly)
No tool to run. Claude researches the topic from knowledge and any provided URLs, then writes all content in the conversation. No API call needed.

Content structure to produce:
1. **Hook** — 1-2 sentences of intrigue or a surprising fact
2. **Why it matters** — context and relevance to the reader
3. **Key insights** — 3-5 bullets with stats and specifics
4. **Deep dive** — 2-3 paragraphs on the most interesting angle
5. **What to watch** — forward-looking trends
6. **Sources** — 2-3 credible links

If the user provides a reference URL (e.g. brand site, article), use WebFetch to pull it first for accuracy and voice alignment.

### Step 3 — Generate infographic image *(optional — requires paid API credits)*
Image generation requires either OpenAI (gpt-image-1) or Gemini (Imagen). Skip this step if credits are unavailable — the newsletter looks great without an image.

**Prompt formula**: `"Clean infographic illustration of [topic]. [Key visual elements]. Minimal style, bold colors, no text overlays."`

```
python tools/generate_image.py \
  --prompt "<IMAGE_PROMPT>" \
  --provider openai \
  --size 1536x1024 \
  --output .tmp/newsletter_image.png
```

- `--provider gemini` uses Gemini 2.5 Flash Image (check quota first)
- OpenAI `1536x1024` is landscape — works well as a newsletter header
- If skipping: omit `--image` from the Step 5 command and remove `<img class="hero-img">` from the HTML

### Step 4 — Build the HTML email

Write the HTML newsletter to `.tmp/newsletter.html` using the **Casa Ocho branded template** below.

**Brand tokens:**
| Token | Value |
|---|---|
| Background | `#F9F8F3` (warm cream) |
| Primary / headings | `#66818B` (muted teal) |
| Secondary / dividers | `#ADC8D9` (sky blue) |
| Tertiary / subtle bg | `#DEE5E8` |
| Body text | `#2d2d2d` |
| Headline font | Noto Serif → fallback `Georgia, serif` |
| Body font | Manrope → fallback `-apple-system, Arial, sans-serif` |
| Logo CID | `cid:logo@wat` (attached via `--logo` in Step 5) |
| Infographic CID | `cid:header@wat` (attached via `--image` in Step 5) |

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>[NEWSLETTER TITLE]</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Serif:wght@400;600&family=Manrope:wght@400;500;600&display=swap');
    body {
      font-family: 'Manrope', -apple-system, Arial, sans-serif;
      max-width: 620px;
      margin: 0 auto;
      padding: 0;
      background: #F9F8F3;
      color: #2d2d2d;
    }
    .wrapper { padding: 32px 32px 0; }

    /* Logo header */
    .logo-block {
      text-align: center;
      padding: 28px 0 20px;
      border-bottom: 1px solid #ADC8D9;
      margin-bottom: 28px;
    }
    .logo-block img {
      max-width: 180px;
      height: auto;
      display: block;
      margin: 0 auto;
    }

    /* Title area */
    h1 {
      font-family: 'Noto Serif', Georgia, serif;
      font-size: 28px;
      font-weight: 600;
      line-height: 1.25;
      color: #66818B;
      margin: 0 0 8px;
    }
    .meta {
      font-size: 13px;
      color: #8a9fac;
      margin: 0 0 24px;
      letter-spacing: 0.02em;
    }

    /* Hero image */
    .hero-img {
      width: 100%;
      border-radius: 8px;
      display: block;
      margin: 0 0 28px;
    }

    /* Body */
    h2 {
      font-family: 'Noto Serif', Georgia, serif;
      font-size: 17px;
      font-weight: 600;
      color: #66818B;
      margin: 28px 0 6px;
      padding-bottom: 4px;
      border-bottom: 1px solid #DEE5E8;
    }
    p { line-height: 1.75; margin: 0 0 16px; font-size: 15px; }
    ul { padding-left: 20px; margin: 0 0 16px; }
    li { line-height: 1.75; margin-bottom: 6px; font-size: 15px; }
    a { color: #66818B; text-decoration: underline; }

    /* Sources */
    .sources {
      margin-top: 36px;
      padding-top: 16px;
      border-top: 2px solid #ADC8D9;
      font-size: 13px;
      color: #66818B;
    }
    .sources ul { margin: 8px 0 0; padding-left: 16px; }
    .sources li { margin-bottom: 4px; }

    /* Footer */
    .footer {
      margin-top: 40px;
      padding: 20px 32px;
      background: #DEE5E8;
      text-align: center;
      font-size: 11px;
      color: #66818B;
      letter-spacing: 0.03em;
    }
  </style>
</head>
<body>
  <div class="wrapper">

    <!-- Logo — embedded inline via cid:logo@wat -->
    <div class="logo-block">
      <img src="cid:logo@wat" alt="Casa Ocho">
    </div>

    <h1>[NEWSLETTER TITLE]</h1>
    <p class="meta">[DATE] &nbsp;·&nbsp; [X] min read</p>

    <!-- Infographic — embedded inline via cid:header@wat -->
    <img class="hero-img" src="cid:header@wat" alt="[ALT TEXT]">

    [NEWSLETTER BODY — use <h2>, <p>, <ul><li> tags]

    <div class="sources">
      <strong>Sources</strong>
      <ul>
        [SOURCES as <li><a href="URL">Title</a></li>]
      </ul>
    </div>

  </div>

  <div class="footer">
    CASA OCHO &nbsp;·&nbsp; natural skincare
    &nbsp;&nbsp;|&nbsp;&nbsp;
    You're receiving this newsletter because you subscribed.
  </div>
</body>
</html>
```

Key rules:
- Do **not** change `src="cid:logo@wat"` or `src="cid:header@wat"` — the tool matches these exact values
- `@import` for Google Fonts works in Apple Mail and some webmail; Gmail falls back to Georgia/Arial (still looks correct)
- Keep total HTML under ~100KB to avoid Gmail clipping

### Step 5 — Send via MCP Gmail (default — no credentials needed)
Claude calls the MCP Gmail tool directly to create a draft in your inbox. Recipients and subject come from the conversation context.

- Logo is referenced via the casaocho.co CDN URL (already in the HTML template)
- Review the draft in Gmail, then hit Send manually
- To send to the full subscriber list, loop the MCP call over `config/recipients.json → lists.subscribers`

**Alternative — Python tool with inline CID images** (requires Google Cloud OAuth `credentials.json`):
```
python tools/gmail_send_html.py \
  --list test \
  --subject "[Newsletter subject line]" \
  --html-file .tmp/newsletter.html \
  --logo "brand_assets/C8 logo.webp" \
  --image .tmp/newsletter_image.png \
  --output .tmp/send_result.json
```

---

## Edge Cases & Notes

| Issue | Fix |
|---|---|
| OpenAI rate limit | Wait 30s and retry |
| Gmail auth prompt on first run | Normal — browser OAuth opens once; token is cached afterward |
| Gmail scope error | Delete `token.json` and re-run; this forces re-auth with expanded scopes |
| Gemini image generation fails | Model `gemini-2.0-flash-exp-image-generation` may need allowlisting; fall back to `--provider openai` |
| Image not embedding in Gmail | Gmail blocks some CID images in preview; it renders correctly when opened |
| gpt-image-1 returns URL instead of base64 | The tool handles both; URL is downloaded automatically |

## Output Files
| File | Description |
|---|---|
| `.tmp/research.json` | Raw OpenAI research output (content + citations) |
| `.tmp/newsletter_content.md` | Written newsletter content (reference) |
| `.tmp/newsletter_image.png` | Generated infographic image |
| `.tmp/newsletter.html` | Final HTML email |
| `.tmp/send_result.json` | Draft ID or message ID from Gmail |

All files in `.tmp/` are regenerated each run and can be safely deleted.
