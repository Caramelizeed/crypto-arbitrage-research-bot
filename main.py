import time
import requests
from data_fetcher import fetch_orderbooks
from arbitrage import generate_signals
from signal_intelligence import rank_signals, filter_signals, merge_signals
from telegram_formatter import format_signals
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

COINS = ["BTC/USDT", "ETH/USDT", "SOL/USDT"]
SLEEP_TIME = 5
MIN_SIGNALS_TO_SEND = 1
TRADE_SIZE = 100
TOP_SIGNALS_PER_COIN = 3
TOP_ALERT_SIGNALS = 5

last_sent = set()


def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }

    try:
        requests.post(url, json=payload)
    except Exception as e:
        print("Telegram Error:", e)


def process_coin(coin):
    orderbooks = fetch_orderbooks(coin)

    if len(orderbooks) < 2:
        return []

    signals = generate_signals(orderbooks, coin, trade_size=TRADE_SIZE)

    if not signals:
        return []

    signals = rank_signals(signals)
    signals = filter_signals(signals)
    merged = merge_signals(signals)

    final_signals = rank_signals(signals + merged)

    return final_signals[:TOP_SIGNALS_PER_COIN]


def main():
    print("🚀 Live Signal Engine Started...")

    while True:
        all_signals = []

        for coin in COINS:
            print(f"Scanning {coin}...")
            coin_signals = process_coin(coin)
            all_signals.extend(coin_signals)

        if not all_signals:
            print("No strong signals...")
            print("Sleeping...\n")
            time.sleep(SLEEP_TIME)
            continue

        unique_signals = []
        for s in all_signals:
            key = f"{s['type']}_{s.get('buy')}_{s.get('sell')}_{s['coin']}"
            if key not in last_sent:
                unique_signals.append(s)
                last_sent.add(key)

        if len(unique_signals) >= MIN_SIGNALS_TO_SEND:
            alert_signals = unique_signals[:TOP_ALERT_SIGNALS]
            message = format_signals(alert_signals)
            send_telegram(message)
            print("📤 Sent Telegram Alert")
        else:
            print("No new unique signals to send.")

        print("Sleeping...\n")
        time.sleep(SLEEP_TIME)


if __name__ == "__main__":
    main()
