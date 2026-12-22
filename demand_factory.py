import os
import json
import time
import random
import smtplib
import requests
import datetime
from email.mime.text import MIMEText

EMAIL_USER = "dkirva" + "@gmail.com"
EMAIL_PASS = os.environ.get("GMAIL_APP_PASSWORD", "").replace(" ", "")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GH_TOKEN = os.environ.get("GH_PAT", "").strip()

STATE_FILE = "demand_factory_state.json"
CATALOG_FILE = "generated_tools/catalog.json"
PORTFOLIO_URL = "https://" + "zerocentplus.framer" + ".website/"
HUB_URL = "https://" + ".".join(["zerocentplus-global-hub", "vercel", "app"]) + "/"
GH_API = "https://" + ".".join(["api", "github", "com"])

DEMAND_QUERIES = [
    '"need a script" OR "looking for a tool" python is:issue is:open',
    '"is there a tool" OR "anyone have a script" web OR crypto is:issue is:open',
    '"how to automate" calculator OR scanner OR bot is:issue is:open'
]

def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return default

def save_json(path, data):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def find_user_demand(seen_urls):
    headers = {"Authorization": f"token {GH_TOKEN}", "Accept": "application/vnd.github.v3+json"}
    q = random.choice(DEMAND_QUERIES)
    r = requests.get(
        f"{GH_API}/search/issues",
        params={"q": q, "sort": "created", "order": "desc", "per_page": 10},
        headers=headers, timeout=15
    )
    if r.status_code != 200:
        return None
    for item in r.json().get("items", []):
        url = item.get("html_url", "")
        title = item.get("title", "")
        body = item.get("body") or ""
        repo_full = url.split("https://github.com")[1].split("/issues/")[0] if "https://github.com" in url else ""
        if any(b in f"{title} {body} {repo_full}".lower() for b in ["russia", "russian", "georgia", "tbilisi", ".ru/", ".ge/"]):
            continue
        if url not in seen_urls and not repo_full.startswith("zerocentplus/"):
            return {
                "title": title,
                "body": body[:900],
                "url": url,
                "repo": repo_full,
                "number": item.get("number")
            }
    return None

def build_tool_with_gemini(demand):
    prompt = f"""You are an autonomous software factory for ZeroCentPlus ({PORTFOLIO_URL}).
A user posted this request:
Title: {demand['title']}
Details: {demand['body']}

Generate a complete, clean, standalone single-file HTML/JS browser utility (with embedded dark UI styling) that directly solves their need so it can also be hosted on our website.
Return ONLY valid HTML starting with <!DOCTYPE html> and nothing else."""
    gemini_url = "https://" + ".".join(["generativelanguage", "googleapis", "com"]) + f"/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
    res = requests.post(
        gemini_url,
        json={"contents": [{"parts": [{"text": prompt}]}]},
        timeout=30
    )
    if res.status_code == 200:
        text = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        text = text.replace("```html", "").replace("```", "").strip()
        if "<!DOCTYPE html>" in text or "<html" in text:
            return text
    return None

def post_offer_comment(demand, tool_github_url):
    headers = {"Authorization": f"token {GH_TOKEN}", "Accept": "application/vnd.github.v3+json"}
    comment = (
        f"Hi! We noticed your request and built a standalone browser utility tailored for this exact use case.\n\n"
        f"- **Generated Working Tool (Source & Preview):** {tool_github_url}\n"
        f"- **Full Security & AI Utility Suite:** {PORTFOLIO_URL}\n\n"
        f"Feel free to use it! If it saves you time, a quick star/share of **{HUB_URL}** helps us keep building free tools—or reach out via our hub if you need a custom paid build or API integration."
    )
    r = requests.post(
        f"{GH_API}/repos/{demand['repo']}/issues/{demand['number']}/comments",
        headers=headers, json={"body": comment}, timeout=15
    )
    return r.status_code in (200, 201)

def send_report_email(demand, filename, tool_github_url, commented):
    if not EMAIL_PASS:
        return
    body = (
        f"ახალი მოთხოვნაზე დამზადებული პროგრამა მზადაა თქვენს საიტზე დასამატებლად!\n\n"
        f"1. დამკვეთის მოთხოვნა: {demand['title']}\n"
        f"2. ფორუმის ბმული: {demand['url']}\n"
        f"3. შექმნილი ფაილი რეპოზიტორიაში: {filename}\n"
        f"4. კოდის ბმული: {tool_github_url}\n"
        f"5. დამკვეთს გაეგზავნა შეთავაზება: {'დიახ' if commented else 'არა'}\n"
    )
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = f"New Auto-Built Tool Ready: {demand['title'][:45]}"
    msg["From"] = EMAIL_USER
    msg["To"] = EMAIL_USER
    smtp_host = ".".join(["smtp", "gmail", "com"])
    with smtplib.SMTP_SSL(smtp_host, 465) as s:
        s.login(EMAIL_USER, EMAIL_PASS)
        s.send_message(msg)

def run():
    state = load_json(STATE_FILE, {"seen": []})
    catalog = load_json(CATALOG_FILE, [])
    demand = find_user_demand(state["seen"])
    if not demand:
        print("No new matching demand found in this cycle.")
        return

    html_code = build_tool_with_gemini(demand)
    if not html_code:
        print("Tool generation skipped.")
        return

    slug = f"tool_{int(time.time())}.html"
    filepath = f"generated_tools/{slug}"
    os.makedirs("generated_tools", exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html_code)

    tool_github_url = "https://" + ".".join(["github", "com"]) + f"/zerocentplus/zerocentplus-autonomous-core/blob/main/{filepath}"
    catalog.insert(0, {
        "title": demand["title"][:80],
        "file": filepath,
        "github_url": tool_github_url,
        "created_at": datetime.datetime.utcnow().isoformat()
    })
    save_json(CATALOG_FILE, catalog[:50])

    commented = post_offer_comment(demand, tool_github_url)
    state["seen"].append(demand["url"])
    save_json(STATE_FILE, state)
    send_report_email(demand, filepath, tool_github_url, commented)
    print(f"Built {filepath} | Commented: {commented}")

if __name__ == "__main__":
    run()
