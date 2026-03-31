def simulate_market_order(orderbook, side, amount_usd):
    """
    Simulate market buy/sell using order book depth

    side: "buy" → use asks
          "sell" → use bids
    amount_usd: how much capital to use
    """

    levels = orderbook["asks"] if side == "buy" else orderbook["bids"]

    remaining_usd = amount_usd
    total_coins = 0
    total_cost = 0

    for price, volume in levels:
        level_value = price * volume

        if remaining_usd <= level_value:
            coins_bought = remaining_usd / price
            total_coins += coins_bought
            total_cost += remaining_usd
            break
        else:
            total_coins += volume
            total_cost += level_value
            remaining_usd -= level_value

    if total_coins == 0:
        return None

    avg_price = total_cost / total_coins

    return {
        "avg_price": avg_price,
        "coins": total_coins,
        "filled_usd": total_cost
    }