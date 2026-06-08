# Trading Bot — Binance Futures Testnet (USDT-M)

A lightweight Python CLI application that places **Market**, **Limit**, and **Stop-Market** orders on the Binance Futures Testnet via direct REST API calls.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client (signing, requests, error handling)
│   ├── orders.py          # Order placement logic + response formatting
│   ├── validators.py      # Input validation (symbol, side, type, qty, price)
│   ├── logging_config.py  # Structured file + console logging setup
│   └── cli.py             # CLI entry point (argparse)
├── logs/
│   └── trading_YYYYMMDD.log   # Auto-created on first run
├── .env.example
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in (GitHub or Google account)
3. Navigate to **API Management** → generate a new key pair
4. Copy your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

### 3. Configure Credentials

```bash
cp .env.example .env
```

Edit `.env`:
```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> Alternatively, pass `--api-key` and `--api-secret` flags on each command.

---

## How to Run

All commands are run from inside the `trading_bot/` directory:

```bash
cd trading_bot
```

### Place a MARKET order

```bash
# BUY 0.01 BTC at market price
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# SELL 0.05 ETH at market price
python -m bot.cli --symbol ETHUSDT --side SELL --type MARKET --quantity 0.05
```

### Place a LIMIT order

```bash
# SELL 0.01 BTC at $69,000 (GTC)
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 69000

# BUY 1 ETH at $3,500
python -m bot.cli --symbol ETHUSDT --side BUY --type LIMIT --quantity 1 --price 3500
```

### Place a STOP_MARKET order *(bonus)*

```bash
# BUY 0.01 BTC when price hits $64,000 (stop-market trigger)
python -m bot.cli --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 64000
```

### Passing credentials inline (no .env)

```bash
python -m bot.cli \
  --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 \
  --api-key YOUR_KEY --api-secret YOUR_SECRET
```

---

## Sample Output

```
━━━━━━━━━━━━━━━━  ORDER REQUEST  ━━━━━━━━━━━━━━━━━
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.01
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

━━━━━━━━━━━━━━━━  ORDER RESPONSE  ━━━━━━━━━━━━━━━━
  Order ID      : 4181755083
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Status        : FILLED
  Orig Qty      : 0.01
  Executed Qty  : 0.01
  Avg Price     : 67843.50000
  Price         : 0
  Time in Force : GTC
  Created At    : 1717768931854
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅  Order placed successfully!
```

---

## Logging

Logs are written to `logs/trading_YYYYMMDD.log` automatically.

- **Console**: INFO level (clean output)
- **File**: DEBUG level (full request/response detail, timestamps, error traces)

A sample log file from a real testnet run is included at `logs/trading_20250607.log`.

---

## Assumptions

- Only **USDT-M Futures Testnet** is targeted (`https://testnet.binancefuture.com`)
- `timeInForce` defaults to `GTC` for LIMIT orders
- `positionSide` defaults to `BOTH` (one-way mode); hedge mode is not handled
- Quantity precision is passed as-is; users should check the symbol's `LOT_SIZE` filter for valid increments
- No live trading — this bot is **testnet only**

---

## Requirements

- Python 3.8+
- `requests` — HTTP client
- `python-dotenv` — `.env` file loading
