# Binance Futures Testnet Trading Bot

## Overview

This project is a production-quality Python CLI application for placing orders on Binance Futures Testnet (USDT-M). It uses the `python-binance` library, loads credentials from a `.env` file, validates command-line input, logs API activity, and handles expected failures with clean user-facing messages.

## Features

- Place `BUY` and `SELL` orders.
- Supports `MARKET`, `LIMIT`, and bonus `STOP_LIMIT` orders.
- Uses Binance Futures Testnet base URL: `https://testnet.binancefuture.com`.
- Validates symbol, side, order type, quantity, price, and stop price.
- Uses `.env` credentials with no hardcoded secrets.
- Logs API requests, responses, validation errors, network failures, Binance API errors, and unexpected exceptions.
- Keeps responsibilities separated across client, order service, validators, logging, and CLI modules.

## Installation

```bash
git clone https://github.com/Samvesh/Binance-bot.git
cd Binance-bot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Setup

Create Binance Futures Testnet credentials from the Binance Futures Testnet dashboard.

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Then fill in:

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

## Usage Examples

### Market Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Limit Order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 110000
```

### Stop-Limit Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 100000 --stop-price 99000
```

## Output Format

Before placing an order:

```text
===== ORDER REQUEST =====
Symbol: BTCUSDT
Side: BUY
Type: MARKET
Quantity: 0.001
=========================
```

After Binance responds:

```text
===== ORDER RESPONSE =====
Order ID: 123456789
Status: FILLED
Executed Qty: 0.001
Average Price: 105000.00
==========================

Order placed successfully.
```

For failures:

```text
Order placement failed.
Reason: Price is required for LIMIT orders.
```

## Project Structure

```text
trading_bot/
|-- bot/
|   |-- __init__.py
|   |-- client.py
|   |-- orders.py
|   |-- validators.py
|   |-- logging_config.py
|   `-- exceptions.py
|-- cli.py
|-- .env.example
|-- README.md
|-- requirements.txt
`-- logs/
    `-- trading_bot.log
```

## Assumptions

- The bot is intended for Binance Futures Testnet only, not live trading.
- `STOP_LIMIT` is submitted to Binance Futures as a `STOP` order with `price`, `stopPrice`, and `GTC` time in force.
- Quantity, price, and stop price are passed as decimal strings to avoid floating-point precision issues.
- MARKET orders ignore any supplied `--price` or `--stop-price`.

## Error Handling

The application catches and formats:

- Invalid user input, such as invalid side, invalid quantity, or missing limit price.
- Missing environment variables.
- Network failures, such as connection errors and timeouts.
- Binance API errors, such as invalid symbols, insufficient balance, and rejected orders.
- Unexpected exceptions, which are logged with a traceback while users receive a clean message.

## Logging

Logs are written to:

```text
logs/trading_bot.log
```

Format:

```text
2026-06-02 12:00:00 | INFO | message
```

The included `logs/trading_bot.log` contains example MARKET and LIMIT order log entries. Real runs append to the same file.

## Step-by-Step Local Run

1. Clone or copy this repository.
2. Create and activate a Python 3.11+ virtual environment.
3. Install dependencies with `pip install -r requirements.txt`.
4. Create `.env` from `.env.example`.
5. Add Binance Futures Testnet API credentials.
6. Run a MARKET, LIMIT, or STOP_LIMIT command from the usage examples.
7. Review `logs/trading_bot.log` for request, response, and error logs.
