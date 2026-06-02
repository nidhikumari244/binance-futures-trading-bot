from __future__ import annotations

import argparse
import logging
import os
import sys

from bot.client import BinanceAPIError, BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.orders import build_order_payload, order_summary, response_summary
from bot.validators import validate_order_inputs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place MARKET and LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="USDT-M futures symbol, for example BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity, for example 0.001")
    parser.add_argument("--price", help="Required for LIMIT orders")
    parser.add_argument("--log-file", default="logs/trading_bot.log", help="Path to the log file")
    parser.add_argument(
        "--base-url",
        default=os.getenv("BINANCE_BASE_URL", "https://testnet.binancefuture.com"),
        help="Binance Futures Testnet base URL",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    setup_logging(args.log_file)
    logger = logging.getLogger("cli")

    try:
        validated = validate_order_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
        order = build_order_payload(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated.get("price"),
        )

        print(order_summary(order))

        client = BinanceFuturesClient(
            api_key=os.getenv("BINANCE_API_KEY", ""),
            api_secret=os.getenv("BINANCE_API_SECRET", ""),
            base_url=args.base_url,
        )
        response = client.place_order(order)

        print()
        print(response_summary(response))
        print("\nSUCCESS: order submitted to Binance Futures Testnet.")
        return 0

    except ValueError as exc:
        logger.error("Validation error: %s", exc)
        print(f"FAILURE: {exc}", file=sys.stderr)
    except BinanceAPIError as exc:
        logger.error("Binance API error: %s", exc)
        print(f"FAILURE: {exc}", file=sys.stderr)
    except ConnectionError as exc:
        logger.error("Network error: %s", exc)
        print(f"FAILURE: {exc}", file=sys.stderr)
    except Exception as exc:
        logger.exception("Unexpected error")
        print(f"FAILURE: unexpected error: {exc}", file=sys.stderr)

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
