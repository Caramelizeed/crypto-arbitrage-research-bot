# fees.py

fees = {
    "binance": 0.00072,
    "bybit": 0.001,
    "kucoin": 0.001,
    "okx": 0.001,
    "kraken": 0.0016,
    "bitfinex": 0.001,
    "mexc": 0.0005
}

def get_fee(exchange):
    return fees.get(exchange, 0.001)