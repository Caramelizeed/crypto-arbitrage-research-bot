import time

# assume average delay (in seconds)
EXECUTION_DELAY = 1.0


def estimate_decay(profit_pct):
    """
    Simple decay model:
    higher profit → more stable
    lower profit → disappears quickly
    """
    if profit_pct > 0.5:
        return 0.9
    elif profit_pct > 0.2:
        return 0.7
    else:
        return 0.4


def apply_latency_decay(signal):
    if signal["type"] != "ARBITRAGE":
        return signal

    profit = signal.get("profit_pct", 0)

    decay_factor = estimate_decay(profit)
    adjusted_profit = profit * decay_factor

    signal["adjusted_profit_pct"] = round(adjusted_profit, 4)
    signal["decay_factor"] = decay_factor

    return signal


def compute_ttl(signal):
    profit = signal.get("profit_pct", 0)

    if profit > 0.5:
        return 5
    elif profit > 0.2:
        return 3
    else:
        return 1
