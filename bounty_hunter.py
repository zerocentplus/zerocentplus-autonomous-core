import os
import json
import time
import smtplib
import requests
import datetime
from email.mime.text import MIMEText

EMAIL_USER = "dkirva" + "@gmail.com"
EMAIL_PASS = os.environ.get("GMAIL_APP_PASSWORD", "").replace(" ", "")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GH_TOKEN = os.environ.get("GH_PAT", "").strip()

# ჩასვით თქვენი Phantom/Solana საფულის მისამართი, სადაც ჯილდოები და საქველმოქმედო თანხები ჩაირიცხება
PAYOUT_WALLET = "4CEevVsBQEaBPtAkGYKYjAS2dGjML5RtT7ejK21oJyAm"
STATE_FILE = "bounty_state.json"

BOUNTY_QUERIES = [
    'label:bounty is:issue is:open',
    '"💎" "Bounty" is:issue is:open',
    'label:reward is:issue is:open',
    'solana bounty is:issue is:open'
]

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"solved_urls": [], "total_found": 0}

def save_state(st):
    st["solved_urls"] = st["solved_urls"][-2000:]
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2)

def ask_gemini(prompt):
    if not GEMINI_KEY:
        return None
    host = "generativelanguage." + "googleapis.com"
    url = f"https://{host}/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": 1200, "temperature": 0.4}
    }
    try:
        r = requests.post(url, json=payload, timeout=25).json()
        if "candidates" in r:
            return r["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print("Gemini error:", e)
    return None

def search_live_bounties():
    headers = {"User-Agent": "ZeroCentPlus-BountyEngine/1.0"}
    if GH_TOKEN:
        headers["Authorization"] = f"Bearer {GH_TOKEN}"
    found = []
    for q in BOUNTY_QUERIES:
        url = "https://api." + "github.com" + "/search/issues?q=" + requests.utils.quote(q) + "&sort=created&order=desc&per_page=4"
        try:
            items = requests.get(url, headers=headers, timeout=15).json().get("items", [])
            for it in items:
                html_url = it.get("html_url", "")
                if html_url and "/pull/" not in html_url:
                    found.append((html_url, it.get("title", ""), (it.get("body") or "")[:1500]))
        except Exception:
            continue
    return found

def submit_solution(issue_url, solution_markdown):
    gh_dom = "github." + "com/"
    if not GH_TOKEN or gh_dom not in issue_url or "/issues/" not in issue_url:
        return False
    try:
        parts = issue_url.split(gh_dom)[1].split("/")
        owner, repo, _, num = parts[0], parts[1], parts[2], parts[3]
        if owner.lower() == "zerocentplus":
            return False
        api_url = "https://api." + "github.com" + f"/repos/{owner}/{repo}/issues/{num}/comments"
        headers = {
            "Authorization": f"Bearer {GH_TOKEN}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "ZeroCentPlus-BountyEngine"
        }
        res = requests.post(api_url, json={"body": solution_markdown}, headers=headers, timeout=15)
        return res.status_code == 201
    except Exception:
        return False

def send_mail(subject, body):
    if not EMAIL_PASS:
        return
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = EMAIL_USER
    try:
        with smtplib.SMTP_SSL("smtp." + "gmail.com", 465, timeout=15) as s:
            s.login(EMAIL_USER, EMAIL_PASS)
            s.send_message(msg)
    except Exception:
        pass

def main():
    st = load_state()
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    bounties = search_live_bounties()
    report_lines = []
    submitted_count = 0

    for link, title, body in bounties:
        if link in st["solved_urls"]:
            continue
        st["solved_urls"].append(link)
        st["total_found"] += 1

        prompt = (
            f"You are a senior software engineer solving a paid open-source bounty.\n"
            f"Issue Title: {title}\n"
            f"Issue Description:\n{body}\n\n"
            f"Write a clear, working, production-ready technical solution or code patch in Markdown that directly resolves this issue. "
            f"Be concise, accurate, and ready to merge."
        )
        solution = ask_gemini(prompt)
        if not solution:
            continue

        full_comment = (
            f"### Proposed Technical Solution\n\n{solution}\n\n"
            f"---\n*Submitted by ZeroCentPlus Engineering (`{PAYOUT_WALLET}`)*"
        )

        status = "Prepared (Review & Claim)"
        if submitted_count < 2 and submit_solution(link, full_comment):
            submitted_count += 1
            status = "AUTO-SUBMITTED LIVE FOR BOUNTY"
            time.sleep(20)

        report_lines.append(f"[{status}] {title}\nURL: {link}\n{full_comment}\n")
        if len(report_lines) >= 5:
            break

    save_state(st)
    if report_lines:
        summary = f"ZeroCentPlus Autonomous Bounty Engine ({now})\nSubmitted Live: {submitted_count} | New Bounties Processed: {len(report_lines)}\n\n" + ("\n" + "=" * 50 + "\n").join(report_lines)
        send_mail(f"Bounty Engine: {submitted_count} Live Submissions | {len(report_lines)} Paid Tasks", summary)

if __name__ == "__main__":
    main()

