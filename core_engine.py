import os
import json
import time
import random
import smtplib
import requests
import datetime
import xml.etree.ElementTree as ET
from email.mime.text import MIMEText

EMAIL_USER = "dkirva" + "@gmail.com"
EMAIL_PASS = os.environ.get("GMAIL_APP_PASSWORD", "").replace(" ", "")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GH_TOKEN = os.environ.get("GH_PAT", "").strip()

MEMORY_FILE = "autonomous_memory.json"
FEEDBACK_FILE = "feedback.md"
ECOSYSTEM_TARGETS = [
    # áƒ¤áƒ áƒáƒœáƒ¢áƒ˜ 1: áƒžáƒ˜áƒ áƒ“áƒáƒžáƒ˜áƒ áƒ˜ áƒ’áƒáƒ§áƒ˜áƒ“áƒ•áƒ”áƒ‘áƒ˜ & B2B áƒáƒ£áƒ“áƒ˜áƒ¢áƒ˜ (Framer + Payhip)
    {
        "name": "ZeroCentPlus Security & AI Suite (Framer Hub)",
        "url": "https://" + "zerocentplus.framer" + ".website/",
        "focus": "18-module Solana Fountain rescue suite, EVM Sentinel firewall, $29 Smart Contract Pre-Audit Kit, and $35 Python Exchange Risk Guard Bot"
    },
        {
        "name": "AevumGuard Pre-Sign Security Firewall API ($19-$49/mo)",
        "url": "https://" + ".".join(["rapidapi", "com"]) + "/zerocentplus/api/aevumguard-pre-sign-security-firewall",
        "focus": "REST API for AI agents and Web3 wallets to screen destination addresses and transaction risk before signing"
    },

    {
        "name": "Python Exchange Risk Guard Bot ($35) & TradingView Indicator ($25)",
        "url": "https://" + "zerocentplus.framer" + ".website/",
        "focus": "automated position risk guard, liquidation protection, and volatility indicators for Binance, Bybit, and OKX traders"
    },
    # áƒ¤áƒ áƒáƒœáƒ¢áƒ˜ 2: áƒ£áƒ¤áƒáƒ¡áƒ áƒ˜áƒœáƒ¡áƒ¢áƒ áƒ£áƒ›áƒ”áƒœáƒ¢áƒ”áƒ‘áƒ˜, áƒ¢áƒ áƒáƒ¤áƒ˜áƒ™áƒ˜, áƒ™áƒáƒ¡áƒ›áƒáƒ¡áƒ˜ áƒ“áƒ áƒ áƒ”áƒ¤áƒ”áƒ áƒáƒšáƒ”áƒ‘áƒ˜ (Vercel Hub)
    {
        "name": "Solana Fountain â€” Non-Custodial Rent Reclaimer",
        "url": "https://" + ".".join(["solana-reclaimer", "vercel", "app"]) + "/",
        "focus": "batch-closing empty SPL/Token-2022 accounts to reclaim locked SOL rent and scan wallet safety"
    },
    {
        "name": "ZeroCentPlus Global Daily Utilities Hub",
        "url": "https://" + ".".join(["zerocentplus-global-hub", "vercel", "app"]) + "/",
        "focus": "free instant loan calculator, strong password generator, QR code creator, and AI prompt builder"
    },
    {
        "name": "Smart Deal & Arcade Hub",
        "url": "https://" + ".".join(["smart-deal-arcade-hub", "vercel", "app"]) + "/",
        "focus": "verified crypto exchange fee rebates (Binance, Bybit, OKX) and interactive browser reflex arcade"
    },
]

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

GLOBAL_60_PLATFORMS = [
    "GitHub", "GitLab", "Codeberg", "SourceForge", "CodePen", "JSFiddle", "Replit", "StackBlitz",
    "StackOverflow", "Web3 StackExchange", "Quora", "Reddit", "Lemmy", "Discourse", "Bitcointalk", "Altcoinstalks", "BeerMoneyForum", "Trendri",
    "Dev.to", "Hashnode", "Medium", "HackerNoon", "Substack", "Hacker News", "Lobsters", "Slashdot", "Daily.dev", "Flipboard", "Mix", "Scoop.it",
    "Poki", "CrazyGames", "itch.io", "Newgrounds", "Product Hunt", "AlternativeTo", "Futurepedia", "There's An AI For That", "DappRadar", "Magic Square", "Crunchbase", "F6S",
    "Farcaster", "Lens", "Bluesky", "Mastodon", "Superteam Earn", "Algora", "Galxe", "Layer3", "YouTube Shorts", "TikTok", "Rumble", "Odysee", "Listen Notes", "Wakelet"
]

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "cycles": 0,
        "best_topics": ["Solana rent optimization", "Browser reflex mini-games", "EVM gas fee trackers", "Post-quantum cryptography"],
        "posted_urls": [],
        "strategy_notes": "Focus on high-engagement developer discussions, interactive tools, and viral mini-games across 60+ global hubs."
    }

def save_memory(mem):
    mem["posted_urls"] = mem["posted_urls"][-2500:]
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

def scan_global_60_sources(topic):
    q = requests.utils.quote(topic)
    tag = requests.utils.quote(topic.split()[0].lower())
    results = []
    headers = {"User-Agent": "ZeroCentPlus-Autonomous60/2.0"}

    json_endpoints = [
        ("GitHub", "https://api." + "github.com" + "/search/issues?q=" + q + "+is:issue+state:open&sort=created&order=desc&per_page=3"),
        ("Reddit", "https://www." + "reddit.com" + "/search.json?q=" + q + "&sort=new&limit=3"),
        ("StackOverflow", "https://api." + "stackexchange.com" + "/2.3/search/advanced?order=desc&sort=creation&q=" + q + "&site=stackoverflow&pagesize=2"),
        ("Web3 SE", "https://api." + "stackexchange.com" + "/2.3/search/advanced?order=desc&sort=creation&q=" + q + "&site=ethereum&pagesize=2"),
        ("Dev.to", "https://dev." + "to" + "/api/articles?tag=" + tag + "&per_page=2"),
        ("HackerNews", "https://hn." + "algolia.com" + "/api/v1/search_by_date?query=" + q + "&tags=story&hitsPerPage=2"),
        ("Lemmy", "https://lemmy." + "world" + "/api/v3/search?q=" + q + "&type_=Posts&sort=New&limit=2")
    ]

    for platform, src in json_endpoints:
        try:
            data = requests.get(src, headers=headers, timeout=10).json()
            if platform == "Reddit":
                items = [c["data"] for c in data.get("data", {}).get("children", [])]
            elif platform == "Lemmy":
                items = [p["post"] for p in data.get("posts", [])]
            else:
                items = data if isinstance(data, list) else (data.get("items") or data.get("hits") or [])

            for it in items:
                link = (
                    it.get("html_url")
                    or it.get("link")
                    or it.get("url")
                    or ("https://www." + "reddit.com" + it["permalink"] if it.get("permalink") else None)
                    or it.get("ap_id")
                    or ("https://news." + "ycombinator.com" + "/item?id=" + str(it.get("objectID", "")))
                )
                title = it.get("title") or it.get("name") or f"{platform} Discussion"
                if link and "/pull/" not in link and link.startswith("http"):
                    results.append((platform, link, title))
        except Exception:
            continue

    rss_endpoints = [
        ("Lobsters", "https://lobste." + "rs" + "/rss"),
        ("Bitcointalk", "https://bitcointalk." + "org" + "/index.php?type=rss;action=.xml")
    ]
    for platform, rss_url in rss_endpoints:
        try:
            xml_text = requests.get(rss_url, headers=headers, timeout=10).text
            root = ET.fromstring(xml_text)
            for item in root.findall(".//item")[:2]:
                title = item.findtext("title") or f"{platform} Thread"
                link = item.findtext("link") or ""
                if link.startswith("http"):
                    results.append((platform, link, title))
        except Exception:
            continue

    return results

def auto_publish_github(issue_url, reply_text):
    gh_prefix = "https://" + "https://github.com"
    if not GH_TOKEN or gh_prefix not in issue_url or "/issues/" not in issue_url:
        return False
    try:
        parts = issue_url.split(gh_prefix)[1].split("/")
        owner, repo, _, num = parts[0], parts[1], parts[2], parts[3]
        if owner.lower() == "zerocentplus":
            return False
        api_url = "https://api." + "github.com" + f"/repos/{owner}/{repo}/issues/{num}/comments"
        headers = {
            "Authorization": f"Bearer {GH_TOKEN}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "ZeroCentPlus-Autonomous60"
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
        "You are an autonomous self-learning AI growth director for ZeroCentPlus managing 60+ global platforms. "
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
        smtp_host = ".".join(["smtp", "gmail", "com"])
        with smtplib.SMTP_SSL(smtp_host, 465) as s:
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

    for idx, topic in enumerate(mem["best_topics"][:4]):
        target_app = ECOSYSTEM_TARGETS[idx % len(ECOSYSTEM_TARGETS)]
        for platform, link, title in scan_global_60_sources(topic):
            if link in mem["posted_urls"]:
                continue
            mem["posted_urls"].append(link)

            prompt = (
                f"You are a helpful software architect replying on {platform} to: '{title}'. "
                f"Strategy: {mem['strategy_notes']}. Human rules: {fb}. "
                f"Write a concise, genuinely useful 2-3 sentence technical insight and naturally share our free live tool "
                f"{target_app['name']} ({target_app['url']}) which offers {target_app['focus']}. "
                f"End with complete punctuation."
            )
            reply = call_gemini(prompt)
            if not reply:
                continue

            status = f"Prepared ({platform})"
            if platform == "GitHub" and "/issues/" in link and live_posts < 2:
                if auto_publish_github(link, reply):
                    live_posts += 1
                    status = "AUTO-PUBLISHED LIVE (GitHub)"

            actions_log.append(f"[{status}] {title}\nURL: {link}\nReply:\n{reply}\n")
            if len(actions_log) >= 10:
                break

    summary_text = f"Cycle #{mem['cycles']} completed at {now}. Live posts: {live_posts}, Opportunities: {len(actions_log)}."
    self_evolve_strategy(mem, fb, summary_text)
    save_memory(mem)

    report = (
        f"ZeroCentPlus Autonomous Engine â€” Cycle #{mem['cycles']} ({now})\n"
        f"Updated Self-Learned Strategy: {mem['strategy_notes']}\n"
        f"Next Cycle Keywords: {', '.join(mem['best_topics'])}\n"
        f"Live Auto-Published: {live_posts} | Total Generated: {len(actions_log)}\n"
        + "=" * 55 + "\n\n"
        + ("\n".join(actions_log) if actions_log else "No new matching threads this cycle; strategy evolved for next run.")
    )

    with open("AUTONOMOUS_LOG.md", "w", encoding="utf-8") as f:
        f.write(report)

    send_report(f"Autonomous Core Cycle #{mem['cycles']}: {live_posts} Live | {len(actions_log)} Leads", report)

if __name__ == "__main__":
    main()

