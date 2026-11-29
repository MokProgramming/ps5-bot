import os
import urllib.request
import urllib.parse
from playwright.sync_api import sync_playwright

URL = "https://www.playstation.com/de-de/ps5/1-tb-disc/?smcid=pdc:de-de:web-pdc-ps5:buttonblock-buy-now&emcid=ot-ps-456951"
NICHT_VERFUEGBAR_TEXT = "Nicht zum Kauf erhältlich"

TOKEN = os.environ["TELEGRAM_TOKEN"].strip()
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"].strip()

teile = ["https:", "", "api.telegram.org", f"bot{TOKEN}", "sendMessage"]
tg_url = "/".join(teile)

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--disable-blink-features=AutomationControlled"])
    context = browser.new_context(
        locale="de-DE",
        user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
    )
    page = context.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(5000)
    seiten_text = page.inner_text("body")
    titel = page.title()
    browser.close()

print("Seitentitel:", titel)
print("Text-Auszug:", seiten_text[:250].replace("\n", " "))

ist_ausverkauft = NICHT_VERFUEGBAR_TEXT.lower() in seiten_text.lower()
print("Ausverkauft-Text gefunden?:", ist_ausverkauft)

if not ist_ausverkauft and len(seiten_text) > 500:
    daten = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": f"🚨 PS5 eventuell verfügbar!\n{URL}"
    }).encode()
    req = urllib.request.Request(tg_url, data=daten)
    with urllib.request.urlopen(req) as resp:
        print("Telegram Status:", resp.status)
