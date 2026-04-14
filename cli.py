

from __future__ import annotations

import argparse
import os
import sys

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger
from bot.orders import (
    place_limit_order,
    place_market_order,
    place_stop_market_order,
    place_stop_order,
)
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger("cli")


# ---------------------------------------------------------------------------
# Pretty-print helpers
# ---------------------------------------------------------------------------

def _hr(char: str = "─", width: int = 56) -> str:
    return char * width


def _print_request_summary(args: argparse.Namespace) -> None:
    print()
    print(_hr("═"))
    print("  ORDER REQUEST SUMMARY")
    print(_hr("─"))
    print(f"  Symbol      : {args.symbol}")
    print(f"  Side        : {args.side}")
    print(f"  Type        : {args.type}")
    print(f"  Quantity    : {args.quantity}")
    if args.price:
        print(f"  Price       : {args.price}")
    if args.stop_price:
        print(f"  Stop Price  : {args.stop_price}")
    if args.tif:
        print(f"  TimeInForce : {args.tif}")
    print(_hr("═"))


def _print_response(result: dict) -> None:
    print()
    print(_hr("═"))
    print("  ORDER RESPONSE")
    print(_hr("─"))
    print(f"  orderId     : {result.get('orderId', 'N/A')}")
    print(f"  status      : {result.get('status', 'N/A')}")
    print(f"  symbol      : {result.get('symbol', 'N/A')}")
    print(f"  side        : {result.get('side', 'N/A')}")
    print(f"  type        : {result.get('type', 'N/A')}")
    print(f"  origQty     : {result.get('origQty', 'N/A')}")
    print(f"  executedQty : {result.get('executedQty', 'N/A')}")
    avg = result.get("avgPrice") or result.get("price", "N/A")
    print(f"  avgPrice    : {avg}")
    print(_hr("═"))
    print()


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Binance Futures Testnet — simple trading bot",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01\n"
            "  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3200\n"
            "  python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 60000\n"
        ),
    )
    parser.add_argument("--symbol",     required=True,  help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",       required=True,  help="BUY or SELL")
    parser.add_argument("--type",       required=True,  help="MARKET | LIMIT | STOP_MARKET | STOP")
    parser.add_argument("--quantity",   required=True,  help="Order quantity (contracts)")
    parser.add_argument("--price",      default=None,   help="Limit price (required for LIMIT / STOP)")
    parser.add_argument("--stop-price", default=None,   dest="stop_price",
                        help="Stop trigger price (required for STOP_MARKET / STOP)")
    parser.add_argument("--tif",        default="GTC",
                        help="Time-in-force for LIMIT orders (default: GTC)")
    parser.add_argument("--api-key",    default=None,
                        help="Binance API key (or set BINANCE_API_KEY env var)")
    parser.add_argument("--api-secret", default=None,
                        help="Binance API secret (or set BINANCE_API_SECRET env var)")
    return parser


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # ── resolve credentials ──────────────────────────────────────────────
    api_key = args.api_key or os.getenv("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        print(
            "\n[ERROR] API credentials are required.\n"
            "  Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables,\n"
            "  or pass --api-key / --api-secret flags.\n"
        )
        logger.error("Missing API credentials — aborting.")
        sys.exit(1)

    # ── validate inputs ──────────────────────────────────────────────────
    try:
        args.symbol   = validate_symbol(args.symbol)
        args.side     = validate_side(args.side)
        args.type     = validate_order_type(args.type)
        args.quantity = validate_quantity(args.quantity)
        args.price    = validate_price(args.price, args.type)
        args.stop_price = validate_stop_price(args.stop_price, args.type)
    except ValidationError as exc:
        print(f"\n[VALIDATION ERROR] {exc}\n")
        logger.error("Validation failed: %s", exc)
        sys.exit(1)

    _print_request_summary(args)

    # ── connect to testnet ───────────────────────────────────────────────
    client = BinanceClient(api_key=api_key, api_secret=api_secret)

    if not client.ping():
        print("\n[ERROR] Could not reach Binance Futures Testnet. Check your connection.\n")
        logger.error("Testnet ping failed.")
        sys.exit(1)

    # ── place order ──────────────────────────────────────────────────────
    try:
        if args.type == "MARKET":
            result = place_market_order(client, args.symbol, args.side, args.quantity)
        elif args.type == "LIMIT":
            result = place_limit_order(
                client, args.symbol, args.side, args.quantity, args.price, args.tif
            )
        elif args.type == "STOP_MARKET":
            result = place_stop_market_order(
                client, args.symbol, args.side, args.quantity, args.stop_price
            )
        elif args.type == "STOP":
            result = place_stop_order(
                client, args.symbol, args.side, args.quantity, args.price, args.stop_price, args.tif
            )
        else:
            print(f"\n[ERROR] Unsupported order type: {args.type}\n")
            sys.exit(1)

    except BinanceClientError as exc:
        print(f"\n[API ERROR] {exc}\n")
        sys.exit(1)
    except Exception as exc:
        print(f"\n[UNEXPECTED ERROR] {exc}\n")
        logger.exception("Unexpected error: %s", exc)
        sys.exit(1)

    _print_response(result)
    print("  ✅  Order placed successfully!\n")


if __name__ == "__main__":
    main()
