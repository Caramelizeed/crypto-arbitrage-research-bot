# telegram_ui.py

import requests
from config import TELEGRAM_BOT_TOKEN as TOKEN, TELEGRAM_CHAT_ID as CHAT_ID

EXCHANGES = [
    "binance", "bybit", "kucoin",
    "okx", "kraken", "mexc"
]

def send_keyboard(selected=[]):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    keyboard = []

    for ex in EXCHANGES:
        text = f"✅ {ex}" if ex in selected else ex
        
        keyboard.append([
            {
                "text": text,
                "callback_data": ex
            }
        ])

    # Done button
    keyboard.append([
        {
            "text": "🚀 Done",
            "callback_data": "done"
        }
    ])

    payload = {
        "chat_id": CHAT_ID,
        "text": "📊 Select Exchanges:",
        "reply_markup": {
            "inline_keyboard": keyboard
        }
    }

    response = requests.post(url, json=payload)
    print("Keyboard response:", response.json())  # 🔥 DEBUG