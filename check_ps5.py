import os
import requests

URL = "https://playstation.com"
NICHT_VERFUEGBAR_TEXT = "Nicht zum Kauf erhältlich"

TOKEN = os.environ["TELEGRAM_TOKEN"].strip()
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"].strip()

print("Token-Laenge:", len(TOKEN), "| Chat-ID:", CHAT_ID)

# 1. Direkter Telegram-Test (unabhaengig vom Shop)
tg = requests.post(
    f"https://api.telegram.org/bot{TOKEN}/sendMessage",
    data={"chat_id": CHAT_ID, "text": "🔔 Test: Telegram-Verbindung steht!"}
)
print("Telegram Status:", tg.status_code)
print("Telegram Antwort:", tg.text)

# 2. Shop-Test
headers = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
}
response = requests.get(URL, headers=headers, timeout=15)
print("PlayStation Status:", response.status_code)
print("Ist 'Nicht zum Kauf' im Quellcode?:", "nicht zum kauf erhältlich" in response.text.lower())
