import os
import json
import time
import base64
import smtplib
import requests
import datetime
from email.mime.text import MIMEText

EMAIL_USER = "dkirva" + "@gmail.com"
EMAIL_PASS = os.environ.get("GMAIL_APP_PASSWORD", "").replace(" ", "")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GH_TOKEN = os.environ.get("GH_PAT", "").strip()

# ჩასვით თქვენი Phantom/Solana საფულის მისამართი:
PAYOUT_WALLET = "4CEevVsBQEaBPtAkGYKYjAS2dGjML5RtT7ejK21oJyAm"
STATE_FILE = "bounty_state.json"
BOUNTY_QUERIES = [
    'label:bounty is:issue is:open',
    '"💎" "Bounty" is:issue is:open',
    'label:reward is:issue is:open',
    'solana bounty is:issue is:open',
    'org:code-423n4 is:issue is:open',
    'org:sherlock-audit is:issue is:open',
    '"audit" "prize pool" solidity OR rust is:issue is:open'
]

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"solved_urls": [], "total_found": 0, "prs_opened": 0}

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
        "generationConfig": {"maxOutputTokens": 1400, "temperature": 0.35}
    }
    try:
        r = requests.post(url, json=payload, timeout=25).json()
        if "candidates" in r:
            return r["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print("Gemini error:", e)
    return None

def search_live_bounties():
    headers = {"User-Agent": "ZeroCentPlus-BountyPR/2.0"}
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
                    found.append((html_url, it.get("title", ""), (it.get("body") or "")[:1600]))
        except Exception:
            continue
    return found

def gh_headers():
    return {
        "Authorization": f"Bearer {GH_TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "ZeroCentPlus-BountyPR"
    }

def auto_fork_and_open_pr(issue_url, title, solution_markdown):
    gh_dom = "github." + "com/"
    if not GH_TOKEN or gh_dom not in issue_url or "/issues/" not in issue_url:
        return None
    try:
        parts = issue_url.split(gh_dom)[1].split("/")
        owner, repo, _, num = parts[0], parts[1], parts[2], parts[3]
        if owner.lower() == "zerocentplus":
            return None

        api_base = "https://api." + "github.com"
        # 1. Fork target repo
        fork_res = requests.post(f"{api_base}/repos/{owner}/{repo}/forks", headers=gh_headers(), timeout=20)
        if fork_res.status_code not in (200, 202):
            return None
        fork_data = fork_res.json()
        my_login = fork_data.get("owner", {}).get("login", "zerocentplus")
        default_branch = fork_data.get("default_branch", "main")
        time.sleep(15)

        # 2. Get base branch SHA
        ref_res = requests.get(f"{api_base}/repos/{my_login}/{repo}/git/ref/heads/{default_branch}", headers=gh_headers(), timeout=15)
        if ref_res.status_code != 200:
            return None
        base_sha = ref_res.json()["object"]["sha"]

        # 3. Create new fix branch
        branch_name = f"zcp-bounty-fix-{num}-{int(time.time()) % 10000}"
        br_res = requests.post(
            f"{api_base}/repos/{my_login}/{repo}/git/refs",
            json={"ref": f"refs/heads/{branch_name}", "sha": base_sha},
            headers=gh_headers(),
            timeout=15
        )
        if br_res.status_code != 201:
            return None

        # 4. Commit solution patch file
        file_path = f"solutions/bounty_{num}_solution.md"
        content_b64 = base64.b64encode(solution_markdown.encode("utf-8")).decode("utf-8")
        put_res = requests.put(
            f"{api_base}/repos/{my_login}/{repo}/contents/{file_path}",
            json={
                "message": f"Add technical solution for bounty #{num}",
                "content": content_b64,
                "branch": branch_name
            },
            headers=gh_headers(),
            timeout=15
        )
        if put_res.status_code not in (200, 201):
            return None

        # 5. Open Pull Request on upstream repo
        pr_body = (
            f"Resolves #{num}\n\n{solution_markdown}\n\n"
            f"---\n**Payout Wallet (Solana / USDC):** `{PAYOUT_WALLET}`"
        )
        pr_res = requests.post(
            f"{api_base}/repos/{owner}/{repo}/pulls",
            json={
                "title": f"Fix #{num}: {title[:65]}",
                "head": f"{my_login}:{branch_name}",
                "base": default_branch,
                "body": pr_body
            },
            headers=gh_headers(),
            timeout=20
        )
        if pr_res.status_code == 201:
            return pr_res.json().get("html_url")
    except Exception as e:
        print("PR flow error:", e)
    return None

def submit_comment_fallback(issue_url, solution_markdown):
    gh_dom = "github." + "com/"
    try:
        parts = issue_url.split(gh_dom)[1].split("/")
        owner, repo, _, num = parts[0], parts[1], parts[2], parts[3]
        if owner.lower() == "zerocentplus":
            return False
        api_url = "https://api." + "github.com" + f"/repos/{owner}/{repo}/issues/{num}/comments"
        res = requests.post(api_url, json={"body": solution_markdown}, headers=gh_headers(), timeout=15)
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
    live_actions = 0

    for link, title, body in bounties:
        if link in st["solved_urls"]:
            continue
        st["solved_urls"].append(link)
        st["total_found"] += 1

        prompt = (
            f"You are a senior software engineer solving a paid open-source bounty.\n"
            f"Issue Title: {title}\n"
            f"Issue Description:\n{body}\n\n"
            f"Write a clear, working, production-ready technical solution and code patch in Markdown that directly resolves this issue."
        )
        solution = ask_gemini(prompt)
        if not solution:
            continue

        full_doc = (
            f"### Proposed Technical Solution\n\n{solution}\n\n"
            f"---\n*Submitted by ZeroCentPlus Engineering (`{PAYOUT_WALLET}`)*"
        )

        status = "Prepared"
        if live_actions < 2:
            pr_url = auto_fork_and_open_pr(link, title, full_doc)
            if pr_url:
                live_actions += 1
                st["prs_opened"] = st.get("prs_opened", 0) + 1
                status = f"AUTO-OPENED PULL REQUEST: {pr_url}"
                time.sleep(20)
            elif submit_comment_fallback(link, full_doc):
                live_actions += 1
                status = "AUTO-SUBMITTED COMMENT"
                time.sleep(15)

        report_lines.append(f"[{status}] {title}\nIssue: {link}\n{full_doc}\n")
        if len(report_lines) >= 5:
            break

    save_state(st)
    if report_lines:
        summary = f"ZeroCentPlus Autonomous Bounty & PR Engine ({now})\nLive PRs/Submissions: {live_actions} | Processed: {len(report_lines)}\n\n" + ("\n" + "=" * 50 + "\n").join(report_lines)
        send_mail(f"Bounty PR Engine: {live_actions} Live PRs/Submissions", summary)

if __name__ == "__main__":
    main()
