# arbitrage.py

from fees import get_fee

def find_arbitrage(prices):
    opportunities = []
    
    for buy_ex in prices:
        for sell_ex in prices:
            if buy_ex != sell_ex:
                
                buy_price = prices[buy_ex]
                sell_price = prices[sell_ex]
                
                buy_fee = get_fee(buy_ex)
                sell_fee = get_fee(sell_ex)
                
                effective_buy = buy_price * (1 + buy_fee)
                effective_sell = sell_price * (1 - sell_fee)
                
                profit = effective_sell - effective_buy
                profit_pct = (profit / effective_buy) * 100
                
                if profit_pct > 0.2:
                    
                    confidence = get_confidence(profit_pct)
                    
                    opportunities.append({
                        "buy": buy_ex,
                        "sell": sell_ex,
                        "profit_pct": profit_pct,
                        "confidence": confidence
                    })
    
    return opportunities


def get_confidence(profit_pct):
    if profit_pct > 1:
        return "HIGH"
    elif profit_pct > 0.3:
        return "MEDIUM"
    else:
        return "LOW"