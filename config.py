import os
from dotenv import load_dotenv, dotenv_values

load_dotenv()

# =========================
# TELEGRAM
# =========================
_env = dotenv_values(".env")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or _env.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID") or _env.get("TELEGRAM_CHAT_ID")

# =========================
# STRATEGY CONFIG
# =========================
ARBITRAGE_THRESHOLD = float(os.getenv("ARBITRAGE_THRESHOLD", 0.2))
SPREAD_THRESHOLD = float(os.getenv("SPREAD_THRESHOLD", 0.3))
MOMENTUM_THRESHOLD = float(os.getenv("MOMENTUM_THRESHOLD", 0.2))

COOLDOWN_SECONDS = int(os.getenv("COOLDOWN_SECONDS", 30))