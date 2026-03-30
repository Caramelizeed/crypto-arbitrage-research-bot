
import ccxt

def validate_exchange(name):
    return name.lower() in ccxt.exchanges


def load_exchange(name):
    try:
        exchange_class = getattr(ccxt, name)
        return exchange_class()
    except Exception:
        return None