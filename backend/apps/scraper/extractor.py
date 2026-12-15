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
  test_type, price_raw, policy_raw, url,
  requires_referral (true if a doctor's referral or requisition is needed, otherwise false),
  path (1=direct walk-in no consult needed, 2=virtual consult required, 3=out-of-province lab, null if unclear),
  home_visit (true or false),
  consult_wait_minutes (integer minutes or null),
  results_hours (integer hours until results or null),
  insurance_coverage (short string or empty string),
  restrictions_json (array of restriction objects — each has: type, label_en, label_fr, label_zh, severity),
  notes_en (short English note or empty string),
  notes_fr (short French note or empty string),
  notes_zh (short Chinese note or empty string)

Rules:
- country must be "CA" or "US" — return null if neither
- region: two-letter province or state code, e.g. "QC"
- price_raw: use "Free" if free, dollar amount if listed, "N/A" if unknown
- policy_raw: opening hours and days as a short string
- restrictions_json severity: "warning" = hard constraint, "info" = soft note
- restrictions_json type: "days", "province", "age", "fasting", or "other"
- Return null if this is clearly not a clinic or health-testing page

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
