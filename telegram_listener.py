import requests
from config import TELEGRAM_BOT_TOKEN as TOKEN

last_update_id = None

def get_updates():
    global last_update_id
    
    url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
    
    params = {}
    if last_update_id:
        params["offset"] = last_update_id + 1
    
    response = requests.get(url, params=params).json()
    
    updates = response.get("result", [])
    
    if updates:
        last_update_id = updates[-1]["update_id"]
    
    return updates


def parse_update(update):

    # ✅ Button clicks
    if "callback_query" in update:
        data = update["callback_query"]["data"]
        return "button", data

    # ✅ Messages
    if "message" in update:
        text = update["message"].get("text", "").strip()
        
        if text.startswith("/start"):
            return "start", None
        if text.startswith("/add"):
            parts = text.split()
            return "add_exchange", parts[1:]

    return None, None