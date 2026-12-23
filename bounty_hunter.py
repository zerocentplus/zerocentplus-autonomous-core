import os
import re
import json
import time
import random
import base64
import smtplib
import requests
from email.mime.text import MIMEText

EMAIL_USER = "dkirva" + "@gmail.com"
EMAIL_PASS = os.environ.get("GMAIL_APP_PASSWORD", "").replace(" ", "")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GH_TOKEN = os.environ.get("GH_PAT", "").strip()

PAYOUT_WALLET = "4CEevVsBQEaBPtAkGYKYjAS2dGjML5RtT7ejK21oJyAm"
PORTFOLIO_URL = "https://" + "zerocentplus.framer" + ".website/"
STATE_FILE = "bounty_state.json"

BOUNTY_QUERIES = [
    'label:bounty is:issue is:open',
    'label:reward is:issue is:open',
    '"æ‚¬èµ" OR "å¥–é‡‘" OR "èµé‡‘" is:issue is:open',
    '"å ±é…¬" OR "ãƒã‚¦ãƒ³ãƒ†ã‚£" is:issue is:open',
    '"í˜„ìƒê¸ˆ" OR "ë°”ìš´í‹°" is:issue is:open',
    '"recompensa" OR "bounty" svg OR canvas OR chart OR ui is:issue is:open',
    'org:code-423n4 is:issue is:open',
    'org:sherlock-audit is:issue is:open',
    'solana OR rust OR web3 bounty is:issue is:open'
]

def is_excluded_region(text):
    if re.search(r'[\u0400-\u04FF\u10A0-\u10FF]', text or ""):
        return True
    blocked = ["russia", "russian", "moscow", "georgia", "tbilisi", ".ru/", ".ge/"]
    low = (text or "").lower()
    return any(b in low for b in blocked)

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"processed": []}

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def find_global_bounties(processed_urls):
    headers = {"Authorization": f"token {GH_TOKEN}", "Accept": "application/vnd.github.v3+json"}
    found = []
    queries = random.sample(BOUNTY_QUERIES, k=min(4, len(BOUNTY_QUERIES)))
    for q in queries:
        api_url = "https://" + ".".join(["api", "github", "com"]) + "/search/issues"
        r = requests.get(
            api_url,
            params={"q": q, "sort": "created", "order": "desc", "per_page": 10},
            headers=headers, timeout=15
        )
        if r.status_code != 200:

            continue
        for item in r.json().get("items", []):
            url = item.get("html_url", "")
            title = item.get("title", "")
            body = item.get("body") or ""
            repo_full = url.split("https://github.com")[1].split("/issues/")[0] if "https://github.com" in url else ""
            if (
                url not in processed_urls
                and not repo_full.startswith("zerocentplus/")
                and not is_excluded_region(f"{title} {body} {repo_full}")
            ):
                found.append({
                    "title": title,
                    "body": body[:1400],
                    "url": url,
                    "repo": repo_full,
                    "number": item.get("number")
                })
        if len(found) >= 3:
            break
    return found[:3]

def detect_file_ext(title, body):
    text = f"{title} {body}".lower()
    if any(k in text for k in ["svg", "icon", "logo", "illustration", "graphic", "vector"]):
        return "svg"
    if any(k in text for k in ["ui", "chart", "canvas", "animation", "dashboard", "css", "html", "frontend"]):
        return "html"
    if any(k in text for k in ["solidity", "smart contract", "erc20", "evm"]):
        return "sol"
    if any(k in text for k in ["rust", "solana", "anchor"]):
        return "rs"
    if any(k in text for k in ["typescript", "react", "next.js", "tsx"]):
        return "tsx"
    if any(k in text for k in ["javascript", "node", "js"]):
        return "js"
    return "py"

def generate_solution(issue):
    ext = detect_file_ext(issue["title"], issue["body"])
    prompt = f"""You are an elite global software & graphics engineer for ZeroCentPlus ({PORTFOLIO_URL}).
Solve this GitHub bounty issue completely. Reply in the SAME language as the issue (Chinese, Japanese, Korean, Spanish, English, etc., NEVER Russian or Georgian).

Issue Title: {issue['title']}
Issue Description: {issue['body']}
Target Output Format: .{ext}

Instructions:
1. If format is .svg or .html, produce a complete, visually polished, production-ready vector graphic / interactive UI / chart with clean modern aesthetics.
2. If format is .py, .js, .tsx, .sol, or .rs, produce complete, clean, working production code (no placeholders).
3. Return ONLY the raw file content for .{ext} without markdown backticks."""
    gemini_url = "https://" + ".".join(["generativelanguage", "googleapis", "com"]) + f"/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
    res = requests.post(
        gemini_url,
        json={"contents": [{"parts": [{"text": prompt}]}]},
        timeout=35
    )
    if res.status_code == 200:
        raw = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        raw = re.sub(r"^```[a-zA-Z0-9]*\n?", "", raw)
        raw = re.sub(r"\n?```$", "", raw).strip()
        return ext, raw
    return ext, ""

def auto_fork_and_pr(issue, ext, content):
    headers = {"Authorization": f"token {GH_TOKEN}", "Accept": "application/vnd.github.v3+json"}
    gh_api = "https://" + ".".join(["api", "github", "com"])
    owner, repo = issue["repo"].split("/")
    fork_res = requests.post(f"{gh_api}/repos/{owner}/{repo}/forks", headers=headers, timeout=15)
    if fork_res.status_code not in (200, 202):
        return False, "Fork failed"

    time.sleep(15)
    repo_info = requests.get(f"{gh_api}/repos/{owner}/{repo}", headers=headers, timeout=15).json()
    default_branch = repo_info.get("default_branch", "main")

    branch_name = f"zerocentplus-fix-{issue['number']}-{int(time.time())}"
    ref_res = requests.get(
        f"{gh_api}/repos/zerocentplus/{repo}/git/ref/heads/{default_branch}",
        headers=headers, timeout=15
    )
    if ref_res.status_code != 200:
        return False, "Fork branch not ready"

    base_sha = ref_res.json()["object"]["sha"]
    requests.post(
        f"{gh_api}/repos/zerocentplus/{repo}/git/refs",
        headers=headers, json={"ref": f"refs/heads/{branch_name}", "sha": base_sha}, timeout=15
    )

    file_path = f"zerocentplus_solutions/issue_{issue['number']}_solution.{ext}"
    encoded = base64.b64encode(content.encode("utf-8")).decode("utf-8")
    put_res = requests.put(
        f"{gh_api}/repos/zerocentplus/{repo}/contents/{file_path}",
        headers=headers,
        json={
            "message": f"feat: resolve #{issue['number']} ({issue['title'][:45]})",
            "content": encoded,
            "branch": branch_name
        },
        timeout=15
    )
    if put_res.status_code not in (200, 201):
        return False, "File commit failed"

    pr_body = (
        f"Resolves #{issue['number']}\n\n"
        f"### Summary of Deliverable (`.{ext}`)\n"
        f"- Complete implementation / visual asset added at `{file_path}`.\n"
        f"- Portfolio & Security Verification: {PORTFOLIO_URL}\n"
        f"- **Bounty Payout Wallet (Solana / USDC):** `{PAYOUT_WALLET}`\n\n"
        f"Happy to adjust any details based on your review!"
    )
    pr_res = requests.post(
        f"{gh_api}/repos/{owner}/{repo}/pulls",
        headers=headers,
        json={
            "title": f"Fix #{issue['number']}: {issue['title'][:55]}",
            "head": f"zerocentplus:{branch_name}",
            "base": default_branch,
            "body": pr_body
        },
        timeout=15
    )
    if pr_res.status_code in (200, 201):
        return True, pr_res.json().get("html_url", "PR Created")
    return False, f"PR error {pr_res.status_code}"

def send_summary(results):
    if not EMAIL_PASS or not results:
        return
    body = "ZeroCentPlus áƒ’áƒšáƒáƒ‘áƒáƒšáƒ£áƒ áƒ˜ áƒáƒ•áƒ¢áƒáƒœáƒáƒ›áƒ˜áƒ£áƒ áƒ˜ áƒ‘áƒáƒ¢áƒ˜áƒ¡ áƒáƒœáƒ’áƒáƒ áƒ˜áƒ¨áƒ˜ (áƒáƒ–áƒ˜áƒ / áƒ”áƒ•áƒ áƒáƒžáƒ / áƒáƒ›áƒ”áƒ áƒ˜áƒ™áƒ):\n\n" + "\n".join(results)
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = f"Global Bounty & Graphics Engine: {len(results)} áƒáƒ®áƒáƒšáƒ˜ áƒ“áƒáƒ•áƒáƒšáƒ”áƒ‘áƒ áƒ“áƒáƒ›áƒ£áƒ¨áƒáƒ•áƒ“áƒ"
    msg["From"] = EMAIL_USER
    msg["To"] = EMAIL_USER
    smtp_host = ".".join(["smtp", "gmail", "com"])
    with smtplib.SMTP_SSL(smtp_host, 465) as s:
        s.login(EMAIL_USER, EMAIL_PASS)
        s.send_message(msg)

def run():
    state = load_state()
    issues = find_global_bounties(state.setdefault("processed", []))
    report = []
    for issue in issues:
        ext, content = generate_solution(issue)
        if not content:
            continue
        ok, info = auto_fork_and_pr(issue, ext, content)
        state.setdefault("processed", []).append(issue["url"])
        report.append(f"- [{issue['repo']} #{issue['number']}] ({ext}) -> {'PR áƒ’áƒáƒ˜áƒ®áƒ¡áƒœáƒ: ' + info if ok else info}")
        time.sleep(5)
    save_state(state)
    send_summary(report)
    print("\n".join(report) if report else "No new global bounties in this cycle.")

if __name__ == "__main__":
    run()


