#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet
Usage: python -m bot.cli --help
"""
from __future__ import annotations

import argparse
import os
import sys

from dotenv import load_dotenv

from .client import BinanceAPIError, BinanceClient
from .logging_config import setup_logger
from .orders import format_response, place_order
from .validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

load_dotenv()
logger = setup_logger("trading_bot.cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market BUY 0.01 BTC
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # Limit SELL 0.01 BTC at $65,000
  python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000

  # Stop-Market BUY 0.01 BTC at stop $64,000
  python -m bot.cli --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 64000
""",
    )

    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--type", dest="order_type", required=True, help="MARKET | LIMIT | STOP_MARKET"
    )
    parser.add_argument("--quantity", required=True, help="Order quantity (e.g. 0.01)")
    parser.add_argument("--price", default=None, help="Limit price (required for LIMIT)")
    parser.add_argument(
        "--stop-price", dest="stop_price", default=None, help="Stop price (required for STOP_MARKET)"
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Binance API key (or set BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=None,
        help="Binance API secret (or set BINANCE_API_SECRET env var)",
    )

    return parser


def resolve_credentials(args: argparse.Namespace) -> tuple[str, str]:
    api_key = args.api_key or os.getenv("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET", "")
    if not api_key or not api_secret:
        print(
            "\n[ERROR] API credentials missing.\n"
            "Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables,\n"
            "or pass --api-key / --api-secret flags.\n"
        )
        sys.exit(1)
    return api_key, api_secret


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # ── Validate inputs ────────────────────────────────────────────────
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValidationError as exc:
        print(f"\n[VALIDATION ERROR] {exc}\n")
        logger.error("Validation failed: %s", exc)
        sys.exit(1)

    # ── Print order summary ────────────────────────────────────────────
    print()
    print("━━━━━━━━━━━━━━━━  ORDER REQUEST  ━━━━━━━━━━━━━━━━━")
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : {price}")
    if stop_price:
        print(f"  Stop Price : {stop_price}")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print()

    # ── Resolve credentials & build client ────────────────────────────
    api_key, api_secret = resolve_credentials(args)
    client = BinanceClient(api_key=api_key, api_secret=api_secret)

    # ── Place order ────────────────────────────────────────────────────
    try:
        response = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        print(format_response(response))
        print("✅  Order placed successfully!\n")
        logger.info("Order placed successfully: orderId=%s", response.get("orderId"))

    except BinanceAPIError as exc:
        print(f"\n❌  Binance API error [{exc.code}]: {exc.message}\n")
        logger.error("BinanceAPIError: code=%s msg=%s", exc.code, exc.message)
        sys.exit(1)
    except (ConnectionError, TimeoutError) as exc:
        print(f"\n❌  Network error: {exc}\n")
        logger.error("Network error: %s", exc)
        sys.exit(1)
    except Exception as exc:
        print(f"\n❌  Unexpected error: {exc}\n")
        logger.exception("Unexpected error")
        sys.exit(1)


if __name__ == "__main__":
    main()
