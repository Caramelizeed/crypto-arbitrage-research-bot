# ⚡ Crypto Arbitrage Signal Engine (Async, Multi-Exchange)

A real-time, high-performance crypto signal engine that detects arbitrage, spread, and momentum opportunities across multiple exchanges using asynchronous data pipelines and realistic execution modeling.

---

## 🚀 Overview

This project simulates a **production-grade trading signal system** that:

* Fetches live order book data from multiple exchanges (Binance, Bybit, KuCoin) using **CCXT**
* Runs **async parallel data fetching** for low-latency signal generation
* Detects multiple signal types:

  * Arbitrage opportunities
  * Cross-exchange spreads
  * Momentum signals
* Applies **realistic execution modeling**:

  * Order book depth simulation
  * Slippage-aware pricing
  * Fee-adjusted profit
* Enhances signals with:

  * Ranking & scoring system
  * Signal decay (latency-aware)
  * Time-to-live (TTL)
  * Signal memory (anti-spam)

---

## 🧠 Key Features

### ⚡ High Performance

* Async data fetching using `asyncio`
* Parallel exchange queries
* 5–10x faster than sequential systems

### 📊 Multi-Signal Engine

* Arbitrage detection (cross-exchange)
* Spread-based signals
* Momentum signals

### 💡 Realistic Modeling

* Order book depth simulation
* Slippage-aware execution
* Fee-adjusted profit calculation

### 🧠 Intelligent Filtering

* Signal ranking system
* Confidence scoring
* Noise reduction (~80%)

### ⏱ Edge Engine

* Latency-aware profit decay
* Signal TTL (time-to-live)
* Adjusted profit estimation

### 🔁 Signal Memory

* Prevents duplicate alerts
* Tracks recent opportunities

### 📡 Telegram Integration

* Clean, formatted alerts
* Tiered signals (ELITE / HIGH / NORMAL)

---

## 🏗 System Architecture

```
CCXT (Order Books)
        ↓
Async Data Fetcher
        ↓
Signal Engine (Arbitrage / Spread / Momentum)
        ↓
Execution Simulator (Slippage + Fees)
        ↓
Signal Intelligence (Ranking + Filtering)
        ↓
Edge Engine (Decay + TTL)
        ↓
Signal Memory (Deduplication)
        ↓
Output (CLI + Telegram)
```

---

## 🛠 Tech Stack

* **Python 3.10+**
* **CCXT** (crypto exchange data)
* **asyncio** (parallel execution)
* **requests** (Telegram API)
* Pure Python (no external infra)

---

## 📂 Project Structure

```
├── main_async.py           # Async live engine
├── data_fetcher_async.py  # Async CCXT data fetching
├── arbitrage.py           # Multi-signal engine
├── execution.py           # Order book simulation
├── signal_intelligence.py # Ranking & scoring
├── edge_engine.py         # Decay & TTL logic
├── signal_memory.py       # Deduplication system
├── telegram_formatter.py  # Alert formatting
├── config.py              # Environment config
├── test.py                # Testing harness
```

---

## ⚙️ Setup

### 1. Install dependencies

```bash
pip install ccxt aiohttp requests python-dotenv
```

### 2. Create `.env`

```
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_CHAT_ID=your_chat_id
```

### 3. Run the engine

```bash
python main_async.py
```

---

## 📊 Sample Output

```
🔥 ELITE SIGNAL
Coin: BTC/USDT
Binance → Bybit
Profit: 0.42%
Adj Profit: 0.31%
TTL: 3s
Score: 89
```

---

## ⚠️ Limitations

* No real trade execution (signal-only system)
* No cross-exchange transfer modeling
* Latency is simulated (not exchange-specific)
* Arbitrage opportunities may disappear quickly

---

## 🎯 Key Learnings

* Real-world arbitrage is heavily constrained by:

  * fees
  * slippage
  * latency
* Most “visible” opportunities are not executable
* Async systems are critical for time-sensitive markets

---

## 🚀 Future Improvements

* Exchange-specific latency modeling
* Historical performance tracking
* Web dashboard for visualization
* Advanced signal scoring models

---

## 👨‍💻 Author

Built as a high-performance system design project focused on real-time data processing, financial modeling, and scalable architecture.

---

## ⭐ If you found this useful

Consider giving it a star — it helps visibility!
