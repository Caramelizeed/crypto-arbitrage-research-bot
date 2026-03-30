# notifier.py

import requests

TOKEN = "your_bot_token_here"
CHAT_ID = "your_chat_id_here"

def send_message(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    
    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }
    
    try:
        requests.post(url, data=payload)
    except Exception as e:
        print("Telegram Error:", e)