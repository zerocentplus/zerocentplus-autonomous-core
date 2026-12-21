import requests

KEY = "zcp2026indexnow8899aabbccddeeff"
HOST = "smart-deal-arcade-hub." + "vercel.app"
URLS = [
    f"https://{HOST}/",
    "https://zerocentplus-horizon." + "vercel.app/",
    "https://solana-reclaimer." + "vercel.app/",
    "https://zerocentplus-global-hub." + "vercel.app/"
]

payload = {
    "host": HOST,
    "key": KEY,
    "keyLocation": f"https://{HOST}/{KEY}.txt",
    "urlList": URLS
}

try:
    api_url = "https://api." + "indexnow.org" + "/indexnow"
    res = requests.post(api_url, json=payload, timeout=15)
    print("IndexNow Status:", res.status_code)
except Exception as e:
    print("IndexNow Error:", e)
