"""Command-line interface for the Binance Futures Testnet trading bot."""

from __future__ import annotations

import argparse
import sys
from typing import Any

from bot.client import BinanceFuturesClient
from bot.exceptions import (
    ConfigurationError,
    ExchangeAPIError,
    NetworkError,
    TradingBotError,
    ValidationError,
)
from bot.logging_config import configure_logging
from bot.orders import OrderRequest, OrderService


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(
        description="Place orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        help="MARKET, LIMIT, or STOP_LIMIT",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Required for LIMIT and STOP_LIMIT orders")
    parser.add_argument("--stop-price", help="Required for STOP_LIMIT orders")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the CLI application."""
    logger = configure_logging()
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        order = OrderRequest.from_raw(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
        _print_order_request(order)

        client = BinanceFuturesClient(logger=logger)
        service = OrderService(client=client)
        response = service.place_order(order)

        _print_order_response(response)
        print("\nOrder placed successfully.")
        return 0
    except ValidationError as exc:
        logger.warning("Validation error | %s", exc)
        _print_failure(str(exc))
        return 2
    except (ConfigurationError, NetworkError, ExchangeAPIError) as exc:
        logger.error("Order placement failed | %s", exc)
        _print_failure(str(exc))
        return 1
    except TradingBotError as exc:
        logger.error("Trading bot error | %s", exc)
        _print_failure(str(exc))
        return 1
    except Exception as exc:
        logger.exception("Unexpected exception")
        _print_failure("Unexpected error. Check logs/trading_bot.log for details.")
        return 1


def _print_order_request(order: OrderRequest) -> None:
    print("\n===== ORDER REQUEST =====")
    print(f"Symbol: {order.symbol}")
    print(f"Side: {order.side}")
    print(f"Type: {order.order_type}")
    print(f"Quantity: {order.quantity}")
    if order.order_type in {"LIMIT", "STOP_LIMIT"}:
        print(f"Price: {order.price}")
    if order.order_type == "STOP_LIMIT":
        print(f"Stop Price: {order.stop_price}")
    print("=========================")


def _print_order_response(response: dict[str, Any]) -> None:
    average_price = response.get("avgPrice") or response.get("averagePrice") or "N/A"

    print("\n===== ORDER RESPONSE =====")
    print(f"Order ID: {response.get('orderId', 'N/A')}")
    print(f"Status: {response.get('status', 'N/A')}")
    print(f"Executed Qty: {response.get('executedQty', 'N/A')}")
    print(f"Average Price: {average_price}")
    print("==========================")


def _print_failure(reason: str) -> None:
    print("\nOrder placement failed.")
    print(f"Reason: {reason}")


if __name__ == "__main__":
    sys.exit(main())

