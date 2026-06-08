from __future__ import annotations

from typing import Any

from .client import BinanceClient
from .logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


def _build_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
    time_in_force: str = "GTC",
) -> dict:
    params: dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }

    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = time_in_force

    if order_type == "STOP_MARKET":
        params["stopPrice"] = stop_price

    return params


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
) -> dict:
    params = _build_params(symbol, side, order_type, quantity, price, stop_price)

    logger.info(
        "Placing %s %s order | symbol=%s qty=%s price=%s stop=%s",
        side,
        order_type,
        symbol,
        quantity,
        price,
        stop_price,
    )

    response = client.place_order(params)

    logger.info(
        "Order accepted | orderId=%s status=%s executedQty=%s avgPrice=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
        response.get("avgPrice"),
    )

    return response


def format_response(response: dict) -> str:
    lines = [
        "",
        "━━━━━━━━━━━━━━━━  ORDER RESPONSE  ━━━━━━━━━━━━━━━━",
        f"  Order ID      : {response.get('orderId', 'N/A')}",
        f"  Symbol        : {response.get('symbol', 'N/A')}",
        f"  Side          : {response.get('side', 'N/A')}",
        f"  Type          : {response.get('type', 'N/A')}",
        f"  Status        : {response.get('status', 'N/A')}",
        f"  Orig Qty      : {response.get('origQty', 'N/A')}",
        f"  Executed Qty  : {response.get('executedQty', 'N/A')}",
        f"  Avg Price     : {response.get('avgPrice', 'N/A')}",
        f"  Price         : {response.get('price', 'N/A')}",
        f"  Time in Force : {response.get('timeInForce', 'N/A')}",
        f"  Created At    : {response.get('updateTime', 'N/A')}",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
    ]
    return "\n".join(lines)
