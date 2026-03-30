import ccxt

ALLOWED_EXCHANGES = [
    "binance",
    "bybit",
    "kucoin",
    "okx",
    "kraken",
    "bitfinex",
    "mexc"
]

def load_exchanges():
    exchanges = {}
    
    for name in ALLOWED_EXCHANGES:
        try:
            exchange_class = getattr(ccxt, name)
            exchanges[name] = exchange_class()
        except Exception as e:
            print(f"Error loading {name}: {e}")
    
    return exchanges


exchanges = load_exchanges()


# data_fetcher.py

def get_prices_dynamic(exchanges, symbol="BTC/USDT"):
    prices = {}
    
    for name, exchange in exchanges.items():
        try:
            exchange.load_markets()
            if symbol not in exchange.markets:
                continue

            ticker = exchange.fetch_ticker(symbol)
            
            bid = ticker.get('bid')
            ask = ticker.get('ask')
            
            if bid and ask:
                prices[name] = (bid + ask) / 2
                
        except Exception as e:
            print(f"Failed to fetch {symbol} from {name}: {e}")
            continue
    
    return prices


def get_prices(symbol, exchanges=exchanges):
    """Convenience wrapper for main.py to match the expected import."""
    return get_prices_dynamic(exchanges, symbol)
