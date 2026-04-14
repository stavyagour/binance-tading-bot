# Binance Futures Testnet Trading Bot

A clean, minimal Python CLI application to place orders on the **Binance Futures Testnet (USDT-M)** with structured logging, input validation, and proper error handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   └── logging_config.py  # File + console logging setup
├── cli.py                 # CLI entry point (argparse)
├── logs/                  # Auto-created; one log file per day
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet Credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Click **API Key** → generate a new key pair
4. Save your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

> Python 3.8+ required. No external Binance SDK needed — uses `requests` only.

### 3. Set Environment Variables

```bash
# Linux / macOS
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"

# Windows (PowerShell)
$env:BINANCE_API_KEY = "your_api_key_here"
$env:BINANCE_API_SECRET = "your_api_secret_here"
```

Alternatively, pass credentials directly via `--api-key` / `--api-secret` flags.

---

## How to Run

### General Syntax

```bash
python cli.py --symbol SYMBOL --side BUY|SELL --type ORDER_TYPE --quantity QTY [options]
```

### Examples

#### Market BUY order

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.01
```

#### Limit SELL order

```bash
python cli.py \
  --symbol ETHUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.1 \
  --price 3200
```

#### Stop-Market SELL order (bonus)

```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --type STOP_MARKET \
  --quantity 0.01 \
  --stop-price 60000
```

#### Passing credentials as flags (instead of env vars)

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.01 \
  --api-key YOUR_KEY \
  --api-secret YOUR_SECRET
```

### CLI Arguments Reference

| Argument | Required | Description |
|---|---|---|
| `--symbol` | Yes | Trading pair (e.g. `BTCUSDT`) |
| `--side` | Yes | `BUY` or `SELL` |
| `--type` | Yes | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | Yes | Order quantity (in contracts) |
| `--price` | LIMIT only | Limit price |
| `--stop-price` | STOP_MARKET only | Stop trigger price |
| `--tif` | Optional | Time-in-force for LIMIT (default: `GTC`) |
| `--api-key` | Optional | Overrides `BINANCE_API_KEY` env var |
| `--api-secret` | Optional | Overrides `BINANCE_API_SECRET` env var |

---

## Example Output

```
════════════════════════════════════════════════════════
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────────
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Quantity    : 0.01
════════════════════════════════════════════════════════

════════════════════════════════════════════════════════
  ORDER RESPONSE
────────────────────────────────────────────────────────
  orderId     : 4751823
  status      : FILLED
  symbol      : BTCUSDT
  side        : BUY
  type        : MARKET
  origQty     : 0.01
  executedQty : 0.01
  avgPrice    : 83412.50
════════════════════════════════════════════════════════

  Order placed successfully!
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log` automatically.

- **Console** — INFO level and above (clean output)
- **File** — DEBUG level (full request/response detail)

Log files from sample runs are included in the `logs/` directory.

---

## Assumptions

- The bot targets **USDT-M perpetual futures** on the Binance Futures Testnet only.
- Quantity is expressed in **contracts** (base asset units), not USDT.
- For LIMIT orders, `timeInForce` defaults to `GTC` (Good Till Cancelled); override with `--tif`.
- No position management or balance checks are performed — the API will reject orders if margin is insufficient.
- Credentials are never stored in source files; they are read from environment variables or CLI flags at runtime.

---

## Bonus Features Implemented

- **STOP_MARKET** order type (third order type beyond MARKET and LIMIT)
- Request/response summaries printed in a clean formatted table
- Separate client, orders, validators, and logging layers for full reusability
