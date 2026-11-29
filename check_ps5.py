import os
import requests

# 1. HIER ANPASSEN: Link zur PS5-Produktseite & Text, der NICHT mehr dastehen darf
URL = "https://www.playstation.com/de-de/ps5/1-tb-disc/?smcid=pdc:de-de:web-pdc-ps5:buttonblock-buy-now&emcid=ot-ps-456951"
NICHT_VERFUEGBAR_TEXT ="kakapopo" # "Nicht zum Kauf erhältlich"

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

headers = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
}

try:
    response = requests.get(URL, headers=headers, timeout=15)
    # Prüft, ob die Seite erreichbar ist und der "Ausverkauft"-Text verschwunden ist
    if response.status_code == 200 and NICHT_VERFUEGBAR_TEXT.lower() not in response.text.lower():
        nachricht = f"🚨 PS5 eventuell verfügbar!\nHier prüfen: {URL}"
        requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={"chat_id": CHAT_ID, "text": nachricht}
        )
except Exception as e:
    print(f"Fehler beim Abruf: {e}")
