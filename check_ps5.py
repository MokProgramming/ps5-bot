import os
import urllib.request
import urllib.parse
from playwright.sync_api import sync_playwright

SHOPS = [
    {
        "name": "PlayStation®5 Konsole - 1 TB",
        "url": "https://www.playstation.com/de-de/ps5/1-tb-disc/",
        "ausverkauft_text": "Nicht zum Kauf erhältlich",
        "kaufbar_text": "In den Einkaufswagen"
    },
    {
        "name": "Paket: PlayStation®5 Konsole 1 TB - zwei DualSense Controller",
        "url": "https://www.playstation.com/de-de/ps5/1-tb-disc/product/two-dualsense-wireless-controllers-bundle/",
        "ausverkauft_text": "Nicht zum Kauf erhältlich",
        "kaufbar_text": "In den Einkaufswagen"
    },
    {
        "name": "PlayStation®5 Pro Konsole - 2 TB",
        "url": "https://www.playstation.com/de-de/ps5/ps5-pro/buy-now/",
        "ausverkauft_text": "Nicht zum Kauf erhältlich",
        "kaufbar_text": "In den Einkaufswagen"
    },
    {
        "name": "SONY PlayStation®5 - Digital-Edition - 2x DualSense® Wireless-Controller Bundle",
        "url": "https://www.mediamarkt.de/de/product/_sony-playstationr5-digital-edition-2x-dualsenser-wireless-controller-bundle-3020826.html",
        "ausverkauft_text": "Leider keine Lieferung möglich",
        "kaufbar_text": "Lieferung nach Hause"
    },
    {
        "name": "SONY PlayStation®5 - Digital-Edition - 2x DualSense® Wireless-Controller Bundle",
        "url": "https://www.mediamarkt.de/de/product/_sony-playstationr5-2x-dualsenser-wireless-controller-bundle-3020823.html",
        "ausverkauft_text": "Leider keine Lieferung möglich",
        "kaufbar_text": "Lieferung nach Hause"
    },
    {
        "name": "SONY PlayStation®5 - Digital-Edition - 2x DualSense® Wireless-Controller Bundle",
        "url": "https://www.saturn.de/de/product/_sony-playstationr5-digital-edition-2x-dualsenser-wireless-controller-bundle-3020826.html",
        "ausverkauft_text": "Leider keine Lieferung möglich",
        "kaufbar_text": "Lieferung nach Hause"
    },
    {
        "name": "SONY PlayStation®5 - Digital-Edition - 2x DualSense® Wireless-Controller Bundle",
        "url": "https://www.saturn.de/de/product/_sony-playstationr5-2x-dualsenser-wireless-controller-bundle-3020823.html",
        "ausverkauft_text": "Leider keine Lieferung möglich",
        "kaufbar_text": "Lieferung nach Hause"
    }
]

TOKEN = os.environ["TELEGRAM_TOKEN"].strip()
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"].strip()
TG_URL = f"https://telegram.org{TOKEN}/sendMessage"

def sende_telegram(text):
    daten = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": text,
        "disable_web_page_preview": "false"
    }).encode()
    req = urllib.request.Request(TG_URL, data=daten)
    urllib.request.urlopen(req)

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--disable-blink-features=AutomationControlled"])
    context = browser.new_context(
        locale="de-DE",
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    )
    
    context.route("**/*.{png,jpg,jpeg,gif,webp,svg,mp4,woff,woff2}", lambda route: route.abort())
    page = context.new_page()

    for shop in SHOPS:
        try:
            page.goto(shop["url"], wait_until="domcontentloaded", timeout=25000)
            page.wait_for_timeout(3000)
            
            seiten_text = page.inner_text("body")
            ist_ausverkauft = shop["ausverkauft_text"].lower() in seiten_text.lower()
            ist_kaufbar = shop["kaufbar_text"].lower() in seiten_text.lower()

            print(f"[{shop['name']}] Ausverkauft: {ist_ausverkauft} | Kauf-Button da: {ist_kaufbar}")

            if ist_kaufbar and not ist_ausverkauft:
                nachricht = (
                    f"🚨 VERFÜGBAR: {shop['name']}\n\n"
                    f"Jetzt schnell zugreifen:\n{shop['url']}"
                )
                sende_telegram(nachricht)
                
        except Exception as e:
            print(f"[{shop['name']}] Fehler beim Laden: {e}")

    browser.close()
