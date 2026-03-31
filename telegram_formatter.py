from signal_intelligence import get_signal_tier


def format_signals(signals):
    if not signals:
        return "❌ No strong signals right now"

    message = "🚀 *Crypto Signal Engine*\n"
    message += "━━━━━━━━━━━━━━━━━━\n\n"

    for i, s in enumerate(signals, 1):
        tier = get_signal_tier(s["score"])

        message += f"{tier} #{i}\n"

        if s["type"].startswith("ARBITRAGE"):
            message += (
                f"💰 *Arbitrage*\n"
                f"Coin: `{s['coin']}`\n"
                f"{s['buy']} → {s['sell']}\n"
                f"Profit: *{s.get('profit_pct', 0):.3f}%*\n"
                f"Adj Profit: *{s.get('adjusted_profit_pct', s.get('profit_pct', 0)):.3f}%*\n"
                f"TTL: {s.get('ttl', '?')}s\n"
            )

        elif s["type"] == "SPREAD":
            message += (
                f"📊 *Spread*\n"
                f"Coin: `{s['coin']}`\n"
                f"{s['buy']} → {s['sell']}\n"
                f"Spread: *{s.get('spread_pct', 0):.3f}%*\n"
            )

        elif s["type"] == "MOMENTUM":
            message += (
                f"⚡ *Momentum*\n"
                f"Coin: `{s['coin']}`\n"
                f"{s['exchange_1']} ↔ {s['exchange_2']}\n"
                f"{s['direction']} *{s.get('move_pct', 0):.3f}%*\n"
            )

        message += f"Score: `{s['score']}`\n"
        message += "━━━━━━━━━━━━━━━━━━\n\n"

    return message
