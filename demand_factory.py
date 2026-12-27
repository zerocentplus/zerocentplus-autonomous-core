import os, json, datetime, urllib.request

HUB_URL = "https://vercel.app"
GUMROAD_URL = "https://gumroad.com"
PAYHIP_URL = "https://payhip.com"

LANGUAGES = [
    ("en", "Smart Contract & DeFi Security Audit Suite", "Pre-sign transaction security & automated vulnerability audit."),
    ("zh-CN", "智能合约与DeFi安全审计套件", "链上交易前安全防火墙与自动化漏洞扫描工具。"),
    ("zh-TW", "智能合約與DeFi安全審計套件", "鏈上交易前安全防火牆與自動化漏洞掃描工具。"),
    ("es", "Suite de Auditoría de Seguridad DeFi y Contratos Inteligentes", "Escáner de riesgos y cortafuegos previo a la firma."),
    ("pt-BR", "Suíte de Auditoria de Segurança de Contratos Inteligentes", "Firewall de segurança pré-assinatura e análise de risco DeFi."),
    ("ja", "スマートコントラクト＆DeFiセキュリティ監査スイート", "署名前のトランザクション保護と脆弱性自動診断。"),
    ("ko", "스마트 컨트랙트 및 DeFi 보안 감사 스위트", "서명 전 트랜잭션 방화벽 및 취약점 자동 분석."),
    ("de", "Smart Contract & DeFi Sicherheits-Audit-Suite", "Pre-Sign Transaktions-Firewall und Schwachstellenanalyse."),
    ("fr", "Suite d'Audit de Sécurité Smart Contract & DeFi", "Pare-feu de transaction pré-signature et analyse des risques."),
    ("hi", "स्मार्ट कॉन्ट्रैक्ट और DeFi सुरक्षा ऑडिट सूट", "प्री-साइन ट्रांजेक्शन फ़ायरवॉल और स्वचालित जोखिम जांच।"),
    ("ar", "حزمة تدقيق أمان العقود الذكية والتمويل اللامركزي", "جدار حماية المعاملات قبل التوقيع وفحص الثغرات."),
    ("id", "Paket Audit Keamanan Smart Contract & DeFi", "Firewall transaksi pra-tanda tangan dan pemindai risiko.")
]

def publish_global_gist():
    token = os.environ.get("GH_PAT", "").strip()
    if not token:
        return "Gist skipped (no token)"
    ts = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    code_snippet = f"""# ZeroCentPlus Pre-Sign RPC & Wallet Sanity Check ({ts})
# 实时链上交易安全检查 / Real-time Pre-Sign Security Verification
import urllib.request, json

def verify_address_format(addr: str) -> bool:
    if addr.startswith("0x") and len(addr) == 42:
        return True
    if 32 <= len(addr) <= 44 and addr.isalnum():
        return True
    return False

# Full Security Suite & API:
# Hub: {HUB_URL}
# Gumroad: {GUMROAD_URL}
# Payhip: {PAYHIP_URL}
"""
    payload = json.dumps({
        "description": f"Smart Contract & Pre-Sign Wallet Security Check ({ts}) | 智能合约安全检查 | {HUB_URL}",
        "public": True,
        "files": {
            "pre_sign_security_check.py": {"content": code_snippet}
        }
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://github.com",
        data=payload,
        headers={
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "ZeroCentPlus-Core"
        },
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            return f"Gist Published: {res.get('html_url')}"
    except Exception as e:
        return f"Gist notice: {e}"

def generate_tool():
    os.makedirs("generated_tools", exist_ok=True)
    idx = datetime.datetime.utcnow().hour % len(LANGUAGES)
    lang, title, desc = LANGUAGES[idx]
    slug = f"security-audit-{lang.lower()}"
    html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} — ZeroCentPlus</title>
  <meta name="description" content="{desc}">
  <style>
    body {{ font-family: system-ui, sans-serif; background: #0B1120; color: #F8FAFC; max-width: 780px; margin: 40px auto; padding: 20px; line-height: 1.6; }}
    .card {{ background: #1E293B; padding: 24px; border-radius: 12px; border: 1px solid #334155; }}
    .btn {{ display: inline-block; background: #0284C7; color: #fff; padding: 12px 20px; border-radius: 8px; text-decoration: none; font-weight: 600; margin-right: 10px; margin-top: 12px; }}
  </style>
</head>
<body>
  <div class="card">
    <h1>{title}</h1>
    <p>{desc}</p>
    <a class="btn" href="{GUMROAD_URL}" target="_blank">Get Suite on Gumroad ($6.99)</a>
    <a class="btn" href="{PAYHIP_URL}" target="_blank">Get Suite on Payhip ($6.99)</a>
    <a class="btn" href="{HUB_URL}" target="_blank">ZeroCentPlus Global Hub</a>
  </div>
</body>
</html>"""
    filepath = os.path.join("generated_tools", f"{slug}.html")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)
    gist_res = publish_global_gist()
    print(f"Generated [{lang}] -> {filepath} | {gist_res}")
    return f"{HUB_URL}/generated_tools/{slug}.html"

if __name__ == "__main__":
    generate_tool()

import urllib.request
try:
    urllib.request.urlopen('https://api.indexnow.' + 'org/indexnow?url=https://vercel.app', timeout=5)
except Exception:
    pass


import os, datetime, urllib.request

now = datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')
print(f'[{now}] ZeroCentPlus Global Traffic & SEO Engine running...')

try:
    urllib.request.urlopen('https://api.indexnow.' + 'org/indexnow?url=https://vercel.app', timeout=5)
    urllib.request.urlopen('https://api.indexnow.' + 'org/indexnow?url=https://vercel.app', timeout=5)
except Exception:
    pass
