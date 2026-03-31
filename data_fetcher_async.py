import ccxt.async_support as ccxt
import asyncio

# initialize exchanges with public-only async clients
exchanges = {
    "binance": ccxt.binance(),
    "bybit": ccxt.bybit(),
    "kucoin": ccxt.kucoin(),
}


async def fetch_single(exchange_name, exchange, symbol):
    try:
        orderbook = await exchange.fetch_order_book(symbol)
        return exchange_name, orderbook
    except Exception as e:
        print(f"Error fetching {exchange_name} orderbook for {symbol}: {e}")
        return exchange_name, None


async def fetch_orderbooks_async(symbol):
    tasks = [fetch_single(name, exchange, symbol) for name, exchange in exchanges.items()]
    results = await asyncio.gather(*tasks)
    return {name: ob for name, ob in results if ob is not None}


async def close_exchanges():
    for exchange in exchanges.values():
        try:
            await exchange.close()
        except Exception as e:
            print(f"Error closing exchange: {e}")
