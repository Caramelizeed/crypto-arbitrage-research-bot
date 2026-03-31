# test.py

import time
import requests
import arbitrage
from arbitrage import generate_signals
from edge_engine import apply_latency_decay, compute_ttl
from signal_intelligence import (
    rank_signals,
    filter_signals,
    merge_signals,
)
from signal_memory import _signal_store, filter_new_signals, generate_key, TTL_SECONDS
from telegram_formatter import format_signals
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


# =========================
# CONFIG
# =========================
TRADE_SIZES = [50, 100, 500]
DEBUG = True
SEND_TELEGRAM = False
LOOP_MODE = False
COIN = "BTC/USDT"


# =========================
# MOCK ORDER BOOK DATA
# =========================
def mock_orderbook(base_price, bias=0):
    price = base_price * (1 + bias)

    return {
        "asks": [
            [price * 1.0005, 5],
            [price * 1.0010, 5],
            [price * 1.0020, 5],
        ],
        "bids": [
            [price * 0.9995, 5],
            [price * 0.9990, 5],
            [price * 0.9980, 5],
        ]
    }


def get_mock_orderbooks():
    base = 43000

    return {
        "binance": mock_orderbook(base, bias=-0.002),
        "bybit": mock_orderbook(base, bias=0.004),
        "kucoin": mock_orderbook(base, bias=0.001),
    }


# =========================
# TELEGRAM SUPPORT
# =========================
def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
    }

    try:
        res = requests.post(url, json=payload)
        print("📤 Telegram status:", res.status_code)
    except Exception as e:
        print("❌ Telegram Error:", e)


# =========================
# TEST HELPERS
# =========================
def assert_true(condition, message):
    if not condition:
        raise AssertionError(message)


def run_signal_generation_test():
    orderbooks = get_mock_orderbooks()
    signals = generate_signals(orderbooks, COIN, trade_size=100)

    print("🧪 Signal generation:", len(signals), "raw signals")
    assert_true(isinstance(signals, list), "generate_signals must return a list")
    assert_true(len(signals) > 0, "Expected at least one raw signal")

    return signals


def run_intelligence_test(signals):
    scored = rank_signals(signals)
    assert_true(all("score" in s for s in scored), "All signals must have a score")
    assert_true(scored[0]["score"] >= scored[-1]["score"], "Signals must be ranked descending")

    filtered = filter_signals(scored)
    print("🧪 Filtering reduced signals from", len(scored), "to", len(filtered))
    assert_true(len(filtered) <= len(scored), "filter_signals should not increase signal count")

    merged = merge_signals(filtered)
    print("🧪 Merged signals:", len(merged))
    assert_true(isinstance(merged, list), "merge_signals must return a list")

    return filtered, merged


def run_edge_engine_test(signals):
    sample = signals[0].copy()
    sample["profit_pct"] = 0.4
    sample["type"] = "ARBITRAGE"

    decayed = apply_latency_decay(sample.copy())
    ttl = compute_ttl(sample)

    print("🧪 Edge engine:", decayed["adjusted_profit_pct"], "TTL=", ttl)
    assert_true("adjusted_profit_pct" in decayed, "apply_latency_decay must add adjusted_profit_pct")
    assert_true(ttl in (1, 3, 5), "TTL should be one of the expected values")

    high_profit = sample.copy()
    high_profit["profit_pct"] = 0.6
    assert_true(compute_ttl(high_profit) == 5, "High profit should have longer TTL")

    return decayed


def run_memory_test(top_signals):
    _signal_store.clear()

    first_pass = filter_new_signals(top_signals)
    print("🧪 Memory first pass:", len(first_pass))
    assert_true(len(first_pass) == len(top_signals), "New signals should pass the first time")

    second_pass = filter_new_signals(top_signals)
    print("🧪 Memory second pass:", len(second_pass))
    assert_true(len(second_pass) == 0, "Duplicate signals should be suppressed")

    key = generate_key(top_signals[0])
    _signal_store[key] = time.time() - TTL_SECONDS - 1
    third_pass = filter_new_signals([top_signals[0]])
    print("🧪 Memory TTL expiry pass:", len(third_pass))
    assert_true(len(third_pass) == 1, "Expired signal should be allowed again")


def run_formatter_test(top_signals):
    message = format_signals(top_signals)
    print("🧪 Formatter output length:", len(message))
    assert_true("Crypto Signal Engine" in message, "Formatter must include header")
    assert_true("Adj Profit" in message, "Formatter must display adjusted profit")
    assert_true("TTL:" in message, "Formatter must display TTL")

    print(message)


def run_full_pipeline_test():
    arbitrage._last_signal_time.clear()
    orderbooks = get_mock_orderbooks()
    all_signals = []

    for size in TRADE_SIZES:
        signals = generate_signals(orderbooks, COIN, trade_size=size)
        if not signals:
            continue

        scored = rank_signals(signals)
        filtered = filter_signals(scored)
        merged = merge_signals(filtered)
        final = rank_signals(filtered + merged)

        for s in final[:3]:
            s = apply_latency_decay(s)
            s["ttl"] = compute_ttl(s)
            if s["type"] == "ARBITRAGE" and s.get("adjusted_profit_pct", 0) <= 0.05:
                continue
            all_signals.append(s)

    assert_true(len(all_signals) > 0, "Pipeline should produce signals after all stages")
    top_signals = rank_signals(all_signals)[:5]
    run_formatter_test(top_signals)
    run_memory_test(top_signals)

    return top_signals


# =========================
# RUN ALL TESTS
# =========================
def run_test():
    print("\n🚀 Running Full Feature Test...\n")
    arbitrage._last_signal_time.clear()

    raw_signals = run_signal_generation_test()
    filtered, merged = run_intelligence_test(raw_signals)
    run_edge_engine_test(filtered if filtered else raw_signals)

    top_signals = run_full_pipeline_test()
    print("\n✅ Full feature pipeline passed with", len(top_signals), "signals")

    if SEND_TELEGRAM:
        message = format_signals(top_signals)
        send_telegram(message)


# =========================
# MAIN
# =========================
def main():
    if LOOP_MODE:
        while True:
            run_test()
            print("\n⏳ Waiting...\n")
            time.sleep(5)
    else:
        run_test()


if __name__ == "__main__":
    main()
