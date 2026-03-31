import ccxt

# initialize exchanges with public-only clients
exchanges = {
    "binance": ccxt.binance(),
    "bybit": ccxt.bybit(),
    "kucoin": ccxt.kucoin(),
}


def fetch_orderbooks(symbol):
    orderbooks = {}

    for name, exchange in exchanges.items():
        try:
            orderbook = exchange.fetch_order_book(symbol)
            orderbooks[name] = orderbook
        except Exception as e:
            print(f"Error fetching {name} orderbook for {symbol}: {e}")

    return orderbooks


def load_exchanges():
    return exchanges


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
