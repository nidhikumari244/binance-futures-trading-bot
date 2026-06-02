# Binance Futures Testnet Trading Bot

Small Python CLI application for placing `MARKET` and `LIMIT` orders on Binance Futures Testnet (USDT-M).

## Features

- Places `MARKET` and `LIMIT` orders on Binance Futures Testnet
- Supports `BUY` and `SELL`
- Validates CLI input before calling the API
- Separates CLI, validation, order-building, client, and logging code
- Logs API requests, responses, and errors to a file
- Prints a clear order summary and response details

## Project Structure

```text
binance-futures-trading-bot/
  bot/
    __init__.py
    client.py
    logging_config.py
    orders.py
    validators.py
  cli.py
  logs/
    sample_market_order.log
    sample_limit_order.log
  README.md
  requirements.txt
```

## Setup

1. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a Binance Futures Testnet account and generate API credentials.

4. Set credentials as environment variables:

PowerShell:

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

Command Prompt:

```bat
set BINANCE_API_KEY=your_testnet_api_key
set BINANCE_API_SECRET=your_testnet_api_secret
```

The app uses this testnet base URL by default:

```text
https://testnet.binancefuture.com
```

## Run Examples

Place a market buy order:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Place a limit sell order:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000
```

Use a custom log file:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/market_order.log
```

## Output

The CLI prints:

- order request summary
- order response details
- success or failure message

Example:

```text
Order request summary
  Symbol: BTCUSDT
  Side: BUY
  Type: MARKET
  Quantity: 0.001

Order response details
  Order ID: 123456789
  Status: FILLED
  Executed quantity: 0.001
  Average price: 68350.50

SUCCESS: order submitted to Binance Futures Testnet.
```

## Logging

Logs are written to `logs/trading_bot.log` by default. The log file includes:

- API request method, path, and parameters
- API response status and body
- validation, API, network, and unexpected errors

The repository includes `logs/sample_market_order.log` and `logs/sample_limit_order.log` to show the expected log format. For final submission, run one real testnet `MARKET` order and one real testnet `LIMIT` order, then include the generated log files.

## Assumptions

- This project targets Binance Futures Testnet USDT-M only.
- `LIMIT` orders use `GTC` time in force.
- Credentials are read from environment variables and are never hard-coded.
- The sample log files use example order IDs and timestamps. Real logs are generated when the CLI is run with valid testnet credentials.
