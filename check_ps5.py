import os
import re
import urllib.request
import urllib.parse
from playwright.sync_api import sync_playwright

SHOPS = [
    # --- PLAYSTATION DIRECT (Immer offizielle UVP) ---
    {
        "name": "PS Direct - PS5 Konsole (1 TB Disc)",
        "url": "https://www.playstation.com/de-de/ps5/1-tb-disc/",
        "ausverkauft_text": "Nicht zum Kauf erhältlich",
        "kaufbar_text": "In den Einkaufswagen"
    },
    {
        "name": "PS Direct - PS5 Bundle (2 Controller)",
        "url": "https://www.playstation.com/de-de/ps5/1-tb-disc/product/two-dualsense-wireless-controllers-bundle/",
        "ausverkauft_text": "Nicht zum Kauf erhältlich",
        "kaufbar_text": "In den Einkaufswagen"
    },
    {
        "name": "PS Direct - PS5 Pro (2 TB)",
        "url": "https://www.playstation.com/de-de/ps5/ps5-pro/buy-now/",
        "ausverkauft_text": "Nicht zum Kauf erhältlich",
        "kaufbar_text": "In den Einkaufswagen"
    },

    # --- MEDIAMARKT (Mit UVP-Filter gegen teure Drittanbieter) ---
    {
        "name": "MediaMarkt - PS5 Digital Bundle (2 Controller)",
        "url": "https://www.mediamarkt.de/de/product/_sony-playstationr5-digital-edition-2x-dualsenser-wireless-controller-bundle-3020826.html",
        "ausverkauft_text": "Online nicht verfügbar|Lieferung nicht möglich|Keine Lieferung|Online ausverkauft|Derzeit nicht lieferbar|Dieser Artikel ist bald wieder verfügbar",
        "kaufbar_text": "In den Warenkorb",
        "max_preis": 670.00
    },
    {
        "name": "MediaMarkt - PS5 Disc Bundle (2 Controller)",
        "url": "https://www.mediamarkt.de/de/product/_sony-playstationr5-2x-dualsenser-wireless-controller-bundle-3020823.html",
        "ausverkauft_text": "Online nicht verfügbar|Lieferung nicht möglich|Keine Lieferung|Online ausverkauft|Derzeit nicht lieferbar|Dieser Artikel ist bald wieder verfügbar"",
        "kaufbar_text": "In den Warenkorb",
        "max_preis": 705.00
    },

    # --- SATURN (Mit UVP-Filter gegen teure Drittanbieter) ---
    {
        "name": "Saturn - PS5 Digital Bundle (2 Controller)",
        "url": "https://www.saturn.de/de/product/_sony-playstationr5-digital-edition-2x-dualsenser-wireless-controller-bundle-3020826.html",
        "ausverkauft_text": "Online nicht verfügbar|Lieferung nicht möglich|Keine Lieferung|Online ausverkauft|Derzeit nicht lieferbar|Dieser Artikel ist bald wieder verfügbar"",
        "kaufbar_text": "In den Warenkorb",
        "max_preis": 670.00
    },
    {
        "name": "Saturn - PS5 Disc Bundle (2 Controller)",
        "url": "https://www.saturn.de/de/product/_sony-playstationr5-2x-dualsenser-wireless-controller-bundle-3020823.html",
        "ausverkauft_text": "Online nicht verfügbar|Lieferung nicht möglich|Keine Lieferung|Online ausverkauft|Derzeit nicht lieferbar|Dieser Artikel ist bald wieder verfügbar"",
        "kaufbar_text": "In den Warenkorb",
        "max_preis": 705.00
    },
     # --- OTTO (Mit UVP-Filter gegen teure Drittanbieter) ---
    {
        "name": "OTTO - PS5 im Bestand (Verkäufer OTO)",
        "url": "https://www.otto.de/suche/playstation%205/?kategorien~sind=spielekonsolen&marke=playstation-5&verkaeufer=otto",
        "ausverkauft_text": "Leider konnten wir|0 Artikel|Keine treffer",
        "kaufbar_text": "Playstation|bis bei dir|€",
        "max_preis": 805.00
    }
]

TOKEN = os.environ["TELEGRAM_TOKEN"].strip().replace("\n", "").replace("\r", "")
if TOKEN.startswith("bot"):
    TOKEN = TOKEN[3:]

CHAT_ID = os.environ["TELEGRAM_CHAT_ID"].strip().replace("\n", "").replace("\r", "")
TG_URL = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

def sende_telegram(text):
    daten = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": text,
        "disable_web_page_preview": "false"
    }).encode()
    req = urllib.request.Request(TG_URL, data=daten)
    urllib.request.urlopen(req)

def finde_preis(text):
    treffer = re.findall(r'(\d{3,4})[.,](\d{2})\s*€|€\s*(\d{3,4})[.,](\d{2})', text)
    preise = []
    for t in treffer:
        if t[0]:
            preise.append(float(f"{t[0]}.{t[1]}"))
        elif t[2]:
            preise.append(float(f"{t[2]}.{t[3]}"))
    konsolen_preise = [p for p in preise if p >= 350]
    return min(konsolen_preise) if konsolen_preise else None

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--disable-blink-features=AutomationControlled"])
    context = browser.new_context(
        locale="de-DE",
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    )
    page = context.new_page()

    for shop in SHOPS:
        try:
            page.goto(shop["url"], wait_until="domcontentloaded", timeout=45000)
            page.wait_for_timeout(5000)
            
            seiten_text = page.inner_text("body")
            ist_ausverkauft = any(t.strip().lower() in seiten_text.lower() for t in shop["ausverkauft_text"].split("|"))
            ist_kaufbar = shop["kaufbar_text"].lower() in seiten_text.lower()

            if "max_preis" in shop:
                aktueller_preis = finde_preis(seiten_text)
                preis_ok = (aktueller_preis is not None) and (aktueller_preis <= shop["max_preis"])
                preis_info = f" | Preis: {aktueller_preis} € (Limit: {shop['max_preis']} €)"
            else:
                aktueller_preis = None
                preis_ok = True
                preis_info = ""

            print(f"[{shop['name']}] Ausverkauft: {ist_ausverkauft} | Kaufbar: {ist_kaufbar}{preis_info}")

            if ist_kaufbar and not ist_ausverkauft and preis_ok:
                preis_zeile = f"\n💰 Preis: {aktueller_preis:.2f} €" if aktueller_preis else ""
                nachricht = (
                    f"🚨 VERFÜGBAR: {shop['name']}{preis_zeile}\n\n"
                    f"Jetzt schnell zugreifen:\n{shop['url']}"
                )
                sende_telegram(nachricht)
                
        except Exception as e:
            print(f"[{shop['name']}] Fehler beim Laden: {e}")

    browser.close()

