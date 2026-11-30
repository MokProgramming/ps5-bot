import os
import urllib.request
import urllib.parse
from playwright.sync_api import sync_playwright

# HIER BELIEBIG VIELE SHOPS EINTRAGEN:
SHOPS = [
    {
        "name": "PlayStation®5 Konsole - 1 TB",
        "url": "https://www.playstation.com/de-de/ps5/1-tb-disc/?smcid=pdc:de-de:web-pdc-ps5:buttonblock-buy-now&emcid=ot-ps-456951",
        "ausverkauft_text": "Nicht zum Kauf erhältlich"
    },
    {
        "name": "Paket: PlayStation®5 Konsole 1 TB - zwei DualSense® Wireless Controller",
        "url": "https://www.playstation.com/de-de/ps5/1-tb-disc/product/two-dualsense-wireless-controllers-bundle/",
        "ausverkauft_text": "Nicht zum Kauf erhältlich"
    },
    {
        "name": "PlayStation®5 Pro Konsole - 2 TB",
        "url": "https://www.playstation.com/de-de/ps5/ps5-pro/buy-now/?smcid=pdc:de-de:web-pdc-ps5-ps5-pro:buttonblock-buy-now&emcid=ot-ps-456951",
        "ausverkauft_text": "Nicht zum Kauf erhältlich"
    }
]


# URL = "https://www.playstation.com/de-de/ps5/1-tb-disc/?smcid=pdc:de-de:web-pdc-ps5:buttonblock-buy-now&emcid=ot-ps-456951"
# NICHT_VERFUEGBAR_TEXT = "Nicht zum Kauf erhältlich"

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

    for shop in SHOPS:
        try:
            page.goto(shop["url"], wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(5000)
            seiten_text = page.inner_text("body")
            titel = page.title()

            ist_ausverkauft = shop["ausverkauft_text"].lower() in seiten_text.lower()
            print(f"[{shop['name']}] Titel: {titel[:40]} | Ausverkauft?: {ist_ausverkauft}")

            if not ist_ausverkauft and len(seiten_text) > 500:
                nachricht = f"🚨 PS5 eventuell bei {shop['name']} verfügbar!\n{shop['url']}"
                daten = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": nachricht}).encode()
                req = urllib.request.Request(tg_url, data=daten)
                urllib.request.urlopen(req)
        except Exception as e:
            print(f"[{shop['name']}] Fehler beim Laden: {e}")

    browser.close()
