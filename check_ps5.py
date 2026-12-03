import os
import re
import json
import urllib.request
import urllib.parse
from playwright.sync_api import sync_playwright

SHOPS = [
    # --- PLAYSTATION DIRECT (Immer offizielle UVP) ---
    {
        "name": "PS Direct - PS5 Konsole (1 TB Disc)",
        "url": "https://www.playstation.com/de-de/ps5/1-tb-disc/",
        "ausverkauft_text": "Nicht zum Kauf erhältlich",
        "kaufbar_text": "In den Einkaufswagen|Warteschlange|Warteraum|an der Reihe"
    },
    {
        "name": "PS Direct - PS5 Bundle (2 Controller)",
        "url": "https://www.playstation.com/de-de/ps5/1-tb-disc/product/two-dualsense-wireless-controllers-bundle/",
        "ausverkauft_text": "Nicht zum Kauf erhältlich",
        "kaufbar_text": "In den Einkaufswagen|Warteschlange|Warteraum|an der Reihe"
    },
    {
        "name": "PS Direct - PS5 Pro (2 TB)",
        "url": "https://www.playstation.com/de-de/ps5/ps5-pro/buy-now/",
        "ausverkauft_text": "Nicht zum Kauf erhältlich",
        "kaufbar_text": "In den Einkaufswagen|Warteschlange|Warteraum|an der Reihe"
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
        "ausverkauft_text": "Online nicht verfügbar|Lieferung nicht möglich|Keine Lieferung|Online ausverkauft|Derzeit nicht lieferbar|Dieser Artikel ist bald wieder verfügbar",
        "kaufbar_text": "In den Warenkorb",
        "max_preis": 705.00
    },

        # --- Saturn (Mit UVP-Filter gegen teure Drittanbieter) ---
    {
        "name": "Saturn - PS5 Digital Edition",
        "url": "https://www.saturn.de/de/product/_sony-playstationr5-digital-edition-slim-825-gb-3012188.htmlplaystation/playstation-konsolen",
        "ausverkauft_text": "Online nicht verfügbar|Lieferung nicht möglich|Keine Lieferung|Online ausverkauft|Derzeit nicht lieferbar|Dieser Artikel ist bald wieder verfügbar",
        "kaufbar_text": "In den Warenkorb|Online verfügbar",
        "max_preis": 805.00
    },
    
    {
        "name": "Saturn - PS5 Disc Bundle (2 Controller)",
        "url": "https://www.saturn.de/de/product/_sony-playstationr5-2x-dualsenser-wireless-controller-bundle-3020823.html",
        "ausverkauft_text": "Online nicht verfügbar|Lieferung nicht möglich|Keine Lieferung|Online ausverkauft|Derzeit nicht lieferbar|Dieser Artikel ist bald wieder verfügbar",
        "kaufbar_text": "In den Warenkorb|Online verfügbar",
        "max_preis": 705.00
    },    
    
        # --- EXPERT (Direkte Produktseiten) ---
    {
        "name": "Expert - PS5 Slim mit Laufwerk",
        "url": "https://www.expert.de/shop/unsere-produkte/gaming-freizeit/sony-playstation/playstation-konsolen/11364209744-playstation-5-modellgruppe-slim-mit-laufwerk.html",
        "ausverkauft_text": "Aktuell nicht verfügbar|Leider nicht mehr verfügbar|Produkt ist Ausverkauft",
        "kaufbar_text": "In den Warenkorb|Online verfügbar",
        "max_preis": 700.00
    },
    {
        "name": "Expert - PS5 Digital Bundle (2 Controller)",
        "url": "https://www.expert.de/shop/unsere-produkte/gaming-freizeit/sony-playstation/playstation-konsolen/11364216744-playstation-r-5-digital-edition-inklusive-2-controller.html",
        "ausverkauft_text": "Aktuell nicht verfügbar|Leider nicht mehr verfügbar|Produkt ist Ausverkauft",
        "kaufbar_text": "In den Warenkorb|Online verfügbar",
        "max_preis": 700.00
    },

    # --- ALTERNATE (PS5 Konsolen & Zubehör Kategorie mit Preisfilter) ---
    {
        "name": "Alternate - PS5 Konsolen Kategorie",
        "url": "https://www.alternate.de/Gaming/PS5",
        "ausverkauft_text": "Aktuell nicht lieferbar|Nicht auf Lager|Ausverkauft",
        "kaufbar_text": "Auf Lager|Lieferbar|In den Warenkorb",
        "max_preis": 805.00
    },

        # --- COOLBLUE (PS5 Konsolen Kategorie) ---
    {
        "name": "Coolblue - PS5 Konsolen Kategorie",
        "url": "https://coolblue.de/konsolen/playstation5",
        "ausverkauft_text": "KEIN_TREFFER_DUMMY",
        "kaufbar_text": "Morgen geliefert|In den Einkaufswagen",
        "max_preis": 805.00
    }
]

TOKEN = os.environ["TELEGRAM_TOKEN"].strip().replace("\n", "").replace("\r", "")
if TOKEN.startswith("bot"):
    TOKEN = TOKEN[3:]

CHAT_ID = os.environ["TELEGRAM_CHAT_ID"].strip().replace("\n", "").replace("\r", "")
TG_URL = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

def sende_telegram(shop_name, url, preis=None):
    preis_zeile = f"\n💰 Preis: {preis:.2f} €" if preis else ""
    nachricht = f"🚨 VERFÜGBAR: {shop_name}{preis_zeile}\n\nSofort auf den Button tippen:"

    buttons = [[{"text": "🛒 Jetzt zum Shop & Kaufen", "url": url}]]
    
    if "mediamarkt.de" in url:
        buttons.append([{"text": "⚡ Direkt zur MediaMarkt-Kasse", "url": "https://mediamarkt.de"}])
    elif "saturn.de" in url:
        buttons.append([{"text": "⚡ Direkt zur Saturn-Kasse", "url": "https://saturn.de"}])

    payload = {
        "chat_id": CHAT_ID,
        "text": nachricht,
        "disable_web_page_preview": True,
        "reply_markup": {"inline_keyboard": buttons}
    }
    
    daten = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        TG_URL, 
        data=daten, 
        headers={"Content-Type": "application/json"}
    )
    urllib.request.urlopen(req)

def finde_preis(text):
    treffer = re.findall(r'(\d{3,4})[.,](\d{2}|-)\s*€?|€\s*(\d{3,4})[.,](\d{2}|-)', text)
    preise = []
    for t in treffer:
        if t[0]:
            cent = "00" if t[1] == "-" else t[1]
            preise.append(float(f"{t[0]}.{cent}"))
        elif t[2]:
            cent = "00" if t[3] == "-" else t[3]
            preise.append(float(f"{t[2]}.{cent}"))
    konsolen_preise = [p for p in preise if p >= 350]
    return min(konsolen_preise) if konsolen_preise else None

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--disable-blink-features=AutomationControlled"])
    context = browser.new_context(
        locale="de-DE",
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    )
    context.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())
    page = context.new_page()

    for shop in SHOPS:
        try:
            page.goto(shop["url"], wait_until="domcontentloaded", timeout=30000)
            if "saturn" in shop["url"]:
                wartezeit = 5000
            elif any(s in shop["url"] for s in ["playstation.com", "mediamarkt"]):
                wartezeit = 3000
            else:
                wartezeit = 1500
            page.wait_for_timeout(wartezeit)
            
            seiten_text = page.inner_text("body")
            #print(f"[{shop['name']}] Text-Vorschau: {seiten_text[:300].replace(chr(10), ' ')}")
            ist_ausverkauft = any(t.strip().lower() in seiten_text.lower() for t in shop["ausverkauft_text"].split("|"))
            ist_kaufbar = any(t.strip().lower() in seiten_text.lower() for t in shop["kaufbar_text"].split("|"))

            if "max_preis" in shop:
                aktueller_preis = finde_preis(seiten_text)
                preis_ok = (aktueller_preis is not None) and (aktueller_preis <= shop["max_preis"])
                preis_info = f" | Preis: {aktueller_preis} € (Limit: {shop['max_preis']} €)"
            else:
                aktueller_preis = None
                preis_ok = True
                preis_info = ""

            # Echter Warenkorb-Test gegen Phantom-Bestände bei MediaMarkt & Saturn
            if ("mediamarkt" in shop["url"] or "saturn" in shop["url"]) and ist_kaufbar and not ist_ausverkauft and preis_ok:
                cookie_btn = page.locator("button:has-text('Alle akzeptieren'), button:has-text('Zustimmen')").first
                if cookie_btn.count() > 0:
                    try:
                        cookie_btn.click(timeout=2000)
                    except:
                        pass

                warenkorb_btn = page.locator("button:has-text('In den Warenkorb')").first
                if warenkorb_btn.count() > 0 and warenkorb_btn.is_enabled():
                    warenkorb_btn.click()
                    page.wait_for_timeout(2500)
                    neuer_text = page.inner_text("body").lower()
                    if "nicht mehr verfügbar" in neuer_text or "leider nicht" in neuer_text or "fehler" in neuer_text:
                        ist_kaufbar = False
                        print(f"[{shop['name']}] Phantom-Bestand erkannt (Warenkorb-Test fehlgeschlagen)!")
                else:
                    ist_kaufbar = False

            print(f"[{shop['name']}] Ausverkauft: {ist_ausverkauft} | Kaufbar: {ist_kaufbar}{preis_info}")

            if ist_kaufbar and not ist_ausverkauft and preis_ok:
                sende_telegram(shop["name"], shop["url"], aktueller_preis)

            page.wait_for_timeout(1500)

        except Exception as e:
            print(f"[{shop['name']}] Fehler beim Laden: {e}")

    browser.close()
