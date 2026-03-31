import asyncio
import time
import requests
from datetime import datetime
from data_fetcher_async import fetch_orderbooks_async, close_exchanges
from arbitrage import generate_signals
from edge_engine import apply_latency_decay, compute_ttl
from signal_intelligence import rank_signals, filter_signals, merge_signals
from signal_memory import filter_new_signals
from telegram_formatter import format_signals
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

COINS = ["BTC/USDT", "ETH/USDT", "SOL/USDT"]
SLEEP_TIME = 5
TRADE_SIZE = 100
TOP_SIGNALS_PER_COIN = 3
TOP_ALERT_SIGNALS = 5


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


async def process_coin(coin):
    orderbooks = await fetch_orderbooks_async(coin)

    if len(orderbooks) < 2:
        return []

    signals = generate_signals(orderbooks, coin, trade_size=TRADE_SIZE)

    if not signals:
        return []

    signals = rank_signals(signals)
    signals = filter_signals(signals)
    merged = merge_signals(signals)

    final = rank_signals(signals + merged)

    processed = []
    for s in final:
        s = apply_latency_decay(s)
        s["ttl"] = compute_ttl(s)

        if s["type"] == "ARBITRAGE" and s.get("adjusted_profit_pct", 0) <= 0.05:
            continue

        processed.append(s)

    return processed[:TOP_SIGNALS_PER_COIN]


async def main():
    print("⚡ Async Signal Engine Started...\n")

    try:
        while True:
            tasks = [process_coin(coin) for coin in COINS]
            results = await asyncio.gather(*tasks)

            all_signals = []
            for res in results:
                all_signals.extend(res)

            all_signals = filter_new_signals(all_signals)
            timestamp = datetime.utcnow().strftime("%H:%M:%S")

            if all_signals:
                message = f"⏱ {timestamp}\n\n" + format_signals(all_signals[:TOP_ALERT_SIGNALS])
                send_telegram(message)
                print("📤 Sent Telegram Alert")
            else:
                message = f"⏱ {timestamp}\n\n🟡 System active — no strong signals"
                send_telegram(message)
                print("No strong signals. Heartbeat sent.")

            print("Sleeping...\n")
            await asyncio.sleep(SLEEP_TIME)

    finally:
        await close_exchanges()


if __name__ == "__main__":
    asyncio.run(main())
