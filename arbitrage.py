# arbitrage.py

from fees import get_fee
import time
from execution import simulate_market_order

# =========================
# CONFIG
# =========================
ARBITRAGE_THRESHOLD = 0.2
SPREAD_THRESHOLD = 0.3
MOMENTUM_THRESHOLD = 0.2

COOLDOWN_SECONDS = 30

# store last signals (in-memory)
_last_signal_time = {}


# =========================
# MAIN ENGINE
# =========================
def generate_signals(orderbooks, coin, trade_size=100):
    raw_signals = []
    exchanges = list(orderbooks.keys())
    is_orderbook = all(
        isinstance(v, dict) and "asks" in v and "bids" in v
        for v in orderbooks.values()
    )

    for i in range(len(exchanges)):
        for j in range(i + 1, len(exchanges)):  # ✅ FIX: no duplicate pairs
            ex1 = exchanges[i]
            ex2 = exchanges[j]

            # fees
            fee1 = get_fee(ex1)
            fee2 = get_fee(ex2)

            if is_orderbook:
                ob1 = orderbooks[ex1]
                ob2 = orderbooks[ex2]

                # direction 1: ex1 -> ex2
                sig1 = evaluate_pair_realistic(
                    ex1, ex2, ob1, ob2, fee1, fee2, coin, trade_size
                )

                # direction 2: ex2 -> ex1
                sig2 = evaluate_pair_realistic(
                    ex2, ex1, ob2, ob1, fee2, fee1, coin, trade_size
                )
            else:
                price1 = orderbooks[ex1]
                price2 = orderbooks[ex2]

                sig1 = evaluate_pair(ex1, ex2, price1, price2, fee1, fee2, coin)
                sig2 = evaluate_pair(ex2, ex1, price2, price1, fee2, fee1, coin)

            # keep only BEST direction (important)
            best = choose_best(sig1, sig2)
            raw_signals.extend(best)

    # =========================
    # FILTER (cooldown)
    # =========================
    filtered = apply_cooldown(raw_signals)

    # =========================
    # SORT (ranking)
    # =========================
    ranked = sort_signals(filtered)

    return ranked


# =========================
# CORE EVALUATION
# =========================
def evaluate_pair(buy_ex, sell_ex, buy_price, sell_price, buy_fee, sell_fee, coin):
    signals = []

    effective_buy = buy_price * (1 + buy_fee)
    effective_sell = sell_price * (1 - sell_fee)

    raw_diff = sell_price - buy_price
    spread_pct = (raw_diff / buy_price) * 100
    profit = effective_sell - effective_buy
    profit_pct = (profit / effective_buy) * 100

    # =========================
    # ARBITRAGE
    # =========================
    if profit_pct > ARBITRAGE_THRESHOLD:
        signals.append({
            "type": "ARBITRAGE",
            "coin": coin,
            "buy": buy_ex,
            "sell": sell_ex,
            "profit_pct": round(profit_pct, 4),
            "confidence": get_confidence(profit_pct),
            "realistic": profit_pct > 0.5
        })

    # =========================
    # SPREAD
    # =========================
    if spread_pct > SPREAD_THRESHOLD:
        signals.append({
            "type": "SPREAD",
            "coin": coin,
            "buy": buy_ex,
            "sell": sell_ex,
            "spread_pct": round(spread_pct, 4),
            "realistic": spread_pct > 1
        })

    # =========================
    # MOMENTUM
    # =========================
    if abs(spread_pct) > MOMENTUM_THRESHOLD:
        direction = "UP" if spread_pct > 0 else "DOWN"

        signals.append({
            "type": "MOMENTUM",
            "coin": coin,
            "exchange_1": buy_ex,
            "exchange_2": sell_ex,
            "direction": direction,
            "move_pct": round(spread_pct, 4),
            "realistic": abs(spread_pct) > 2
        })

    return signals


# =========================
# CHOOSE BEST DIRECTION
# =========================
def choose_best(sig1, sig2):
    """
    Keep only higher value signals between two directions
    """
    def score(signal):
        if signal["type"] == "ARBITRAGE":
            return signal["profit_pct"]
        elif signal["type"] == "SPREAD":
            return signal["spread_pct"]
        elif signal["type"] == "MOMENTUM":
            return abs(signal["move_pct"])
        return 0

    best_signals = []

    all_types = set([s["type"] for s in sig1] + [s["type"] for s in sig2])

    for t in all_types:
        s1 = [s for s in sig1 if s["type"] == t]
        s2 = [s for s in sig2 if s["type"] == t]

        if s1 and s2:
            best = max(s1[0], s2[0], key=score)
            best_signals.append(best)
        elif s1:
            best_signals.append(s1[0])
        elif s2:
            best_signals.append(s2[0])

    return best_signals


# =========================
# COOLDOWN FILTER
# =========================
def apply_cooldown(signals):
    global _last_signal_time

    filtered = []
    now = time.time()

    for sig in signals:
        key = signal_key(sig)

        if key not in _last_signal_time or (now - _last_signal_time[key]) > COOLDOWN_SECONDS:
            filtered.append(sig)
            _last_signal_time[key] = now

    return filtered


def signal_key(sig):
    """
    Unique ID for signal
    """
    if sig["type"] == "ARBITRAGE":
        return f"{sig['type']}_{sig['coin']}_{sig['buy']}_{sig['sell']}"
    elif sig["type"] == "SPREAD":
        return f"{sig['type']}_{sig['coin']}_{sig['buy']}_{sig['sell']}"
    elif sig["type"] == "MOMENTUM":
        return f"{sig['type']}_{sig['coin']}_{sig['exchange_1']}_{sig['exchange_2']}"
    return str(sig)


# =========================
# SORTING / RANKING
# =========================
def sort_signals(signals):
    def score(sig):
        if sig["type"] == "ARBITRAGE":
            return sig["profit_pct"]
        elif sig["type"] == "SPREAD":
            return sig["spread_pct"]
        elif sig["type"] == "MOMENTUM":
            return abs(sig["move_pct"])
        return 0

    return sorted(signals, key=score, reverse=True)


# =========================
# CONFIDENCE
# =========================
def get_confidence(profit_pct):
    if profit_pct > 1:
        return "HIGH"
    elif profit_pct > 0.3:
        return "MEDIUM"
    else:
        return "LOW"
    
#==========================
# EXECUTION (placeholder)
#==========================
def evaluate_pair_realistic(buy_ex, sell_ex, ob_buy, ob_sell, fee_buy, fee_sell, coin, trade_size):
    signals = []

    # simulate BUY
    buy_result = simulate_market_order(ob_buy, "buy", trade_size)

    if not buy_result:
        return []

    coins = buy_result["coins"]

    # simulate SELL
    sell_result = simulate_market_order(ob_sell, "sell", coins * buy_result["avg_price"])

    if not sell_result:
        return []

    # effective prices
    effective_buy = buy_result["avg_price"] * (1 + fee_buy)
    effective_sell = sell_result["avg_price"] * (1 - fee_sell)

    profit = effective_sell - effective_buy
    profit_pct = (profit / effective_buy) * 100

    # 🚨 LIQUIDITY FILTER (VERY IMPORTANT)
    if buy_result["filled_usd"] < trade_size * 0.9:
        return []

    if profit_pct > ARBITRAGE_THRESHOLD:
        signals.append({
            "type": "ARBITRAGE",
            "coin": coin,
            "buy": buy_ex,
            "sell": sell_ex,
            "profit_pct": round(profit_pct, 4),
            "trade_size": trade_size,
            "realistic": True
        })

    return signals
