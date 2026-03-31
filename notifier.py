# notifier.py

import requests
from config import TELEGRAM_BOT_TOKEN as TOKEN, TELEGRAM_CHAT_ID as CHAT_ID

if not TOKEN or not CHAT_ID:
    raise RuntimeError("Missing Telegram configuration. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in environment or .env.")

def send_message(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }
    
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print("Telegram Error:", e)