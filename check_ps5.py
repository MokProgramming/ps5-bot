import os
import urllib.request
import urllib.parse
from playwright.sync_api import sync_playwright

URL = "https://playstation.com"
NICHT_VERFUEGBAR_TEXT = "Nicht zum Kauf erhältlich"

TOKEN = os.environ["TELEGRAM_TOKEN"].strip()
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"].strip()

teile = ["https:", "", "api.telegram.org", f"bot{TOKEN}", "sendMessage"]
tg_url = "/".join(teile)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(locale="de-DE")
    page.goto(URL, wait_until="networkidle", timeout=30000)
    page.wait_for_timeout(3000)
    seiten_text = page.inner_text("body")
    browser.close()

ist_ausverkauft = NICHT_VERFUEGBAR_TEXT.lower() in seiten_text.lower()
print("Ausverkauft-Text gefunden?:", ist_ausverkauft)

if not ist_ausverkauft:
    daten = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": f"🚨 PS5 eventuell verfügbar!\n{URL}"
    }).encode()
    req = urllib.request.Request(tg_url, data=daten)
    with urllib.request.urlopen(req) as resp:
        print("Telegram Status:", resp.status)
else:
    print("Status: Weiterhin ausverkauft. Kein Alarm.")
