"""Order placement logic — sits between the client and the CLI."""

from __future__ import annotations

from typing import Any

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger

logger = setup_logger("orders")


def _log_order_summary(label: str, result: dict) -> None:
    logger.info("=== %s ===", label)
    logger.info("  orderId     : %s", result.get("orderId"))
    logger.info("  symbol      : %s", result.get("symbol"))
    logger.info("  side        : %s", result.get("side"))
    logger.info("  type        : %s", result.get("type"))
    logger.info("  origQty     : %s", result.get("origQty"))
    logger.info("  executedQty : %s", result.get("executedQty"))
    logger.info("  avgPrice    : %s", result.get("avgPrice"))
    logger.info("  status      : %s", result.get("status"))
    logger.debug("Full response: %s", result)


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> dict[str, Any]:
    """Place a MARKET order and return the API response."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
    }
    logger.info(
        "Placing MARKET order — symbol=%s side=%s qty=%s",
        symbol, side, quantity,
    )
    try:
        result = client.new_order(**params)
    except BinanceClientError as exc:
        logger.error("Failed to place MARKET order: %s", exc)
        raise
    _log_order_summary("MARKET ORDER PLACED", result)
    return result


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> dict[str, Any]:
    """Place a LIMIT order and return the API response."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force,
    }
    logger.info(
        "Placing LIMIT order — symbol=%s side=%s qty=%s price=%s tif=%s",
        symbol, side, quantity, price, time_in_force,
    )
    try:
        result = client.new_order(**params)
    except BinanceClientError as exc:
        logger.error("Failed to place LIMIT order: %s", exc)
        raise
    _log_order_summary("LIMIT ORDER PLACED", result)
    return result


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    stop_price: float,
) -> dict[str, Any]:
    """Place a STOP_MARKET order (bonus order type) and return the API response."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": quantity,
        "stopPrice": stop_price,
    }
    logger.info(
        "Placing STOP_MARKET order — symbol=%s side=%s qty=%s stopPrice=%s",
        symbol, side, quantity, stop_price,
    )
    try:
        result = client.new_order(**params)
    except BinanceClientError as exc:
        logger.error("Failed to place STOP_MARKET order: %s", exc)
        raise
    _log_order_summary("STOP_MARKET ORDER PLACED", result)
    return result


def place_stop_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
    time_in_force: str = "GTC",
) -> dict[str, Any]:
    """Place a STOP (Stop-Limit) order and return the API response."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP",
        "quantity": quantity,
        "price": price,
        "stopPrice": stop_price,
        "timeInForce": time_in_force,
    }
    logger.info(
        "Placing STOP order — symbol=%s side=%s qty=%s price=%s stopPrice=%s tif=%s",
        symbol, side, quantity, price, stop_price, time_in_force,
    )
    try:
        result = client.new_order(**params)
    except BinanceClientError as exc:
        logger.error("Failed to place STOP order: %s", exc)
        raise
    _log_order_summary("STOP ORDER PLACED", result)
    return result
