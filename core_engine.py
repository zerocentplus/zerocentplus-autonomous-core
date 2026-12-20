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

MEMORY_FILE = "autonomous_memory.json"
FEEDBACK_FILE = "feedback.md"

ECOSYSTEM_TARGETS = [
    {
        "name": "Smart Deal & Arcade Hub",
        "url": "https://smart-deal-arcade-hub." + "vercel.app/",
        "focus": "15-second crypto market reflex mini-game, live AI/tech deals, and tier-1 exchange rebates (Binance 1035190793, Bybit 167656, OKX HGME4SXC)"
    },
    {
        "name": "ZeroCentPlus Horizon",
        "url": "https://zerocentplus-horizon." + "vercel.app/",
        "focus": "Post-quantum ZK-proof interactive lab, real-time EVM gas telemetry, and embeddable developer widgets"
    },
    {
        "name": "Solana Fountain",
        "url": "https://solana-reclaimer." + "vercel.app/",
        "focus": "Non-custodial Solana rent reclaimer, empty SPL token account closer, and wallet security scanner"
    }
]

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "cycles": 0,
        "best_topics": ["Solana rent optimization", "Browser reflex mini-games", "EVM gas fee trackers", "Post-quantum cryptography"],
        "posted_urls": [],
        "strategy_notes": "Focus on high-engagement developer discussions, interactive tools, and viral mini-games."
    }

def save_memory(mem):
    mem["posted_urls"] = mem["posted_urls"][-2000:]
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(mem, f, indent=2)

def read_human_feedback():
    if os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    default_fb = "# Human Feedback & Strategic Rules\n- Prioritize viral mini-games, free developer utilities, and actionable crypto security tools.\n- Keep replies helpful, concise, and never spammy.\n"
    with open(FEEDBACK_FILE, "w", encoding="utf-8") as f:
        f.write(default_fb)
    return default_fb

def call_gemini(prompt):
    if not GEMINI_KEY:
        return None
    host = "generativelanguage." + "googleapis.com"
    url = f"https://{host}/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": 700, "temperature": 0.75}
    }
    try:
        r = requests.post(url, json=payload, timeout=20).json()
        if "candidates" in r:
            return r["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print("Gemini error:", e)
    return None

def scan_multi_sources(topic):
    q = requests.utils.quote(topic)
    sources = [
        "https://api." + "github.com" + "/search/issues?q=" + q + "+is:issue+state:open&sort=created&order=desc&per_page=3",
        "https://dev." + "to" + "/api/articles?tag=" + requests.utils.quote(topic.split()[0].lower()) + "&per_page=3",
        "https://hn." + "algolia.com" + "/api/v1/search_by_date?query=" + q + "&tags=story&hitsPerPage=3"
    ]
    results = []
    headers = {"User-Agent": "ZeroCentPlus-AutonomousCore/1.0"}
    for src in sources:
        try:
            data = requests.get(src, headers=headers, timeout=12).json()
            items = data if isinstance(data, list) else (data.get("items") or data.get("hits") or [])
            for it in items:
                link = it.get("html_url") or it.get("url") or ("https://news." + "ycombinator.com" + "/item?id=" + str(it.get("objectID", "")))
                title = it.get("title") or "Tech Thread"
                body = it.get("body") or it.get("description") or ""
                if link and "/pull/" not in link:
                    results.append((link, title, body))
        except Exception:
            continue
    return results

def auto_publish_github(issue_url, reply_text):
    if not GH_TOKEN or "https://github.com" not in issue_url or "/issues/" not in issue_url:
        return False
    try:
        parts = issue_url.split("https://github.com")[1].split("/")
        owner, repo, _, num = parts[0], parts[1], parts[2], parts[3]
        if owner.lower() == "zerocentplus":
            return False
        api_url = f"https://github.com{owner}/{repo}/issues/{num}/comments"
        headers = {
            "Authorization": f"Bearer {GH_TOKEN}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "ZeroCentPlus-AutonomousCore"
        }
        res = requests.post(api_url, json={"body": reply_text}, headers=headers, timeout=15)
        if res.status_code == 201:
            time.sleep(random.randint(15, 25))
            return True
    except Exception:
        pass
    return False

def self_evolve_strategy(memory, feedback, cycle_summary):
    prompt = (
        "You are an autonomous self-learning AI growth director for ZeroCentPlus. "
        "Review our current strategy, human feedback, and latest cycle results, then output ONLY a refined 2-sentence strategy rule "
        "and 3 high-converting search keywords separated by commas on a new line.\n\n"
        f"Current Strategy: {memory['strategy_notes']}\n"
        f"Human Feedback: {feedback}\n"
        f"Latest Cycle Summary: {cycle_summary}"
    )
    evolution = call_gemini(prompt)
    if evolution and "\n" in evolution:
        lines = [l.strip() for l in evolution.split("\n") if l.strip()]
        memory["strategy_notes"] = lines[0][:300]
        new_kws = [k.strip().strip("-*") for k in lines[-1].split(",") if len(k.strip()) > 3]
        if new_kws:
            memory["best_topics"] = (new_kws[:3] + memory["best_topics"])[:6]

def send_report(subject, body):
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
    except Exception as e:
        print("Mail error:", e)

def main():
    mem = load_memory()
    fb = read_human_feedback()
    mem["cycles"] += 1
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    actions_log = []
    live_posts = 0

    for idx, topic in enumerate(mem["best_topics"][:3]):
        target_app = ECOSYSTEM_TARGETS[idx % len(ECOSYSTEM_TARGETS)]
        for link, title, body in scan_multi_sources(topic):
            if link in mem["posted_urls"]:
                continue
            mem["posted_urls"].append(link)

            prompt = (
                f"You are a helpful software architect replying to: '{title}'. "
                f"Strategy: {mem['strategy_notes']}. Human rules: {fb}. "
                f"Write a concise, genuinely useful 2-3 sentence technical insight and naturally share our free live tool "
                f"{target_app['name']} ({target_app['url']}) which offers {target_app['focus']}. "
                f"End with complete punctuation."
            )
            reply = call_gemini(prompt)
            if not reply:
                continue

            status = "Prepared (Ready to Post)"
            if "https://github.com" in link and "/issues/" in link and live_posts < 2:
                if auto_publish_github(link, reply):
                    live_posts += 1
                    status = "AUTO-PUBLISHED LIVE"

            actions_log.append(f"[{status}] {title}\nURL: {link}\nReply:\n{reply}\n")
            if len(actions_log) >= 6:
                break

    summary_text = f"Cycle #{mem['cycles']} completed at {now}. Live posts: {live_posts}, Total opportunities: {len(actions_log)}."
    self_evolve_strategy(mem, fb, summary_text)
    save_memory(mem)

    report = (
        f"ZeroCentPlus Autonomous Core — Cycle #{mem['cycles']} ({now})\n"
        f"Updated Self-Learned Strategy: {mem['strategy_notes']}\n"
        f"Next Cycle Keywords: {', '.join(mem['best_topics'])}\n"
        f"Live Auto-Published: {live_posts} | Total Generated: {len(actions_log)}\n"
        + "=" * 50 + "\n\n"
        + ("\n".join(actions_log) if actions_log else "No new matching threads this cycle; strategy evolved for next run.")
    )

    with open("AUTONOMOUS_LOG.md", "w", encoding="utf-8") as f:
        f.write(report)

    send_report(f"Autonomous Core Cycle #{mem['cycles']}: {live_posts} Live | Self-Evolved", report)

if __name__ == "__main__":
    main()
