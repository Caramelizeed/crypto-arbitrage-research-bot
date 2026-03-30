import time
from notifier import send_message
from arbitrage import find_arbitrage
from data_fetcher import get_prices_dynamic
from research import research_exchanges
from telegram_listener import get_updates, parse_update
from telegram_ui import send_keyboard

symbols = ["BTC/USDT", "ETH/USDT"]
COOLDOWN = 60

last_sent = {}
selected_exchanges = set()


def handle_user_input():
    global selected_exchanges
    updates = get_updates()
    
    for update in updates:
        print("Update received:", update)
        action, data = parse_update(update)
        
        # START COMMAND
        if action == "start":
            print("START command detected")
            selected_exchanges.clear()
            send_keyboard([])
            send_message("👇 Select exchanges using buttons")

        # ADD CUSTOM EXCHANGE
        elif action == "add_exchange":
            if data:
                valid, invalid = research_exchanges(data)
                if valid:
                    for ex in valid.keys():
                        selected_exchanges.add(ex)
                    send_message(f"✅ Added: {list(valid.keys())}")
                    send_keyboard(selected_exchanges)
                if invalid:
                    send_message(f"❌ Invalid: {invalid}")
            else:
                send_message("❌ Usage: /add exchange_name")
        
        # BUTTON CLICK
        elif action == "button":
            
            if data == "done":
                if selected_exchanges:
                    send_message(f"✅ Selected: {list(selected_exchanges)}")
                else:
                    send_message("❌ No exchanges selected")
            
            else:
                # Toggle selection
                if data in selected_exchanges:
                    selected_exchanges.remove(data)
                else:
                    selected_exchanges.add(data)
                
                send_keyboard(selected_exchanges)


def run():
    send_message("🤖 Bot Ready. Type /start")
    
    while True:
        start = time.time()
        current_time = time.time()
        
        handle_user_input()
        
        if not selected_exchanges:
            print("Waiting for user selection...")
            time.sleep(1)
            continue
        
        valid_exchanges, invalid_exchanges = research_exchanges(list(selected_exchanges))
        print("Selected exchanges:", selected_exchanges)
        print("Valid exchanges:", list(valid_exchanges.keys()))
        if invalid_exchanges:
            print("Invalid exchange names skipped:", invalid_exchanges)
            send_message(f"❌ Invalid exchanges skipped: {invalid_exchanges}")
        
        for symbol in symbols:
            prices = get_prices_dynamic(valid_exchanges, symbol)
            print("Prices fetched for", symbol, ":", prices)
            
            opps = find_arbitrage(prices)
            
            if opps:
                for o in opps:
                    key = f"{symbol}-{o['buy']}-{o['sell']}"
                    
                    if key not in last_sent or (current_time - last_sent[key]) > COOLDOWN:
                        
                        message = f"""
🔥 Arbitrage Opportunity

Coin: {symbol}
Buy: {o['buy']}
Sell: {o['sell']}
Profit: {o['profit_pct']:.2f}%
"""
                        send_message(message)
                        
                        last_sent[key] = current_time
        
        elapsed = time.time() - start
        time.sleep(max(0.5, 1 - elapsed))


if __name__ == "__main__":
    run()