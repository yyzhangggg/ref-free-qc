import json
import re
import anthropic


def scrape_page(url: str) -> str:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=20000, wait_until='networkidle')
        content = page.content()
        browser.close()
    return content[:15000]


def extract_with_ai(html: str, url: str) -> dict | None:
    client = anthropic.Anthropic()
    prompt = f"""
Extract clinic information from this webpage HTML.
Return ONLY a JSON object with these exact keys:
  clinic_name, country (CA or US), region, city, address,
  test_type, price_raw, policy_raw, url

Rules:
- country must be "CA" or "US" — skip if neither
- If no-referral status is unclear, still include the clinic
- price_raw: use "Free" if free, dollar amount if listed, "N/A" if unknown
- policy_raw: opening hours and days as a short string
- Return null if this is clearly not a clinic page

URL: {url}
HTML:
{html}
"""
    message = client.messages.create(
        model='claude-sonnet-4-6',
        max_tokens=1024,
        messages=[{'role': 'user', 'content': prompt}],
    )
    text = message.content[0].text.strip()
    text = re.sub(r'^```json|^```|```$', '', text, flags=re.MULTILINE).strip()
    try:
        data = json.loads(text)
        if data is None:
            return None
        data['url'] = url
        return data
    except json.JSONDecodeError:
        return None


def scrape_and_extract(url: str) -> dict | None:
    try:
        html = scrape_page(url)
        return extract_with_ai(html, url)
    except Exception:
        return None
