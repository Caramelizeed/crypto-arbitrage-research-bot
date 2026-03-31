import time

# store signals with timestamp
_signal_store = {}

TTL_SECONDS = 60  # signal expires after 1 min


def generate_key(signal):
    if signal["type"] == "ARBITRAGE":
        return f"{signal['type']}_{signal['coin']}_{signal['buy']}_{signal['sell']}"
    elif signal["type"] == "SPREAD":
        return f"{signal['type']}_{signal['coin']}_{signal['buy']}_{signal['sell']}"
    elif signal["type"] == "MOMENTUM":
        return f"{signal['type']}_{signal['coin']}_{signal['exchange_1']}_{signal['exchange_2']}"
    return str(signal)


def is_new_signal(signal):
    key = generate_key(signal)
    now = time.time()

    if key not in _signal_store:
        _signal_store[key] = now
        return True

    # check expiry
    if now - _signal_store[key] > TTL_SECONDS:
        _signal_store[key] = now
        return True

    return False


def filter_new_signals(signals):
    return [s for s in signals if is_new_signal(s)]
