from copy import deepcopy


def score_signal(signal):
    score = 0

    # =========================
    # TYPE WEIGHT
    # =========================
    if signal["type"] == "ARBITRAGE":
        score += 50
        base = signal.get("adjusted_profit_pct", signal.get("profit_pct", 0))
        score += base * 12

    elif signal["type"] == "SPREAD":
        score += 30
        score += signal.get("spread_pct", 0) * 5

    elif signal["type"] == "MOMENTUM":
        score += 20
        score += abs(signal.get("move_pct", 0)) * 5

    # =========================
    # CONFIDENCE BONUS
    # =========================
    if signal.get("confidence") == "HIGH":
        score += 20
    elif signal.get("confidence") == "MEDIUM":
        score += 10

    # =========================
    # REALISTIC BONUS
    # =========================
    if signal.get("realistic"):
        score += 15

    return round(score, 2)


def tag_signal(signal):
    if signal["score"] > 80:
        return "🔥 ELITE"
    if signal["score"] > 60:
        return "HIGH"
    return "NORMAL"


def get_signal_tier(score):
    if score >= 80:
        return "🔥 ELITE"
    elif score >= 60:
        return "🚀 HIGH"
    else:
        return "⚡ NORMAL"


def rank_signals(signals):
    for s in signals:
        s["score"] = score_signal(s)
        s["tag"] = get_signal_tier(s["score"])

    return sorted(signals, key=lambda x: x["score"], reverse=True)


def filter_signals(signals, min_score=40):
    return [s for s in signals if s["score"] >= min_score]


def merge_signals(signals):
    merged = []
    seen = set()

    for i, s in enumerate(signals):
        for j, t in enumerate(signals):
            if i >= j:
                continue

            if (
                s["coin"] == t["coin"]
                and s.get("buy") == t.get("buy")
                and s.get("sell") == t.get("sell")
                and s["type"] != t["type"]
            ):
                combo_types = sorted([s["type"], t["type"]])
                merged_type = "+".join(combo_types)
                merge_key = (s["coin"], s.get("buy"), s.get("sell"), merged_type)

                if merge_key in seen:
                    continue
                seen.add(merge_key)

                combined = {
                    "type": merged_type,
                    "coin": s["coin"],
                    "buy": s.get("buy"),
                    "sell": s.get("sell"),
                    "confidence": s.get("confidence") or t.get("confidence"),
                    "realistic": s.get("realistic") or t.get("realistic"),
                }

                for field in ["profit_pct", "spread_pct", "move_pct"]:
                    if field in s:
                        combined[field] = s[field]
                    if field in t:
                        combined[field] = t[field]

                combined["score"] = s["score"] + t["score"] + 10
                combined["tag"] = get_signal_tier(combined["score"])
                merged.append(combined)

    return merged
