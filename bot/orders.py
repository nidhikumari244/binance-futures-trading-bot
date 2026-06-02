from __future__ import annotations

from typing import Any


def build_order_payload(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }

    if order_type == "LIMIT":
        payload["price"] = price

    return payload


def order_summary(order: dict[str, Any]) -> str:
    lines = [
        "Order request summary",
        f"  Symbol: {order['symbol']}",
        f"  Side: {order['side']}",
        f"  Type: {order['type']}",
        f"  Quantity: {order['quantity']}",
    ]
    if order["type"] == "LIMIT":
        lines.append(f"  Price: {order['price']}")
        lines.append("  Time in force: GTC")
    return "\n".join(lines)


def response_summary(response: dict[str, Any]) -> str:
    avg_price = response.get("avgPrice")
    if avg_price in (None, "", "0.00000") and response.get("executedQty") not in (None, "0", "0.000"):
        avg_price = response.get("price", "not returned")

    return "\n".join(
        [
            "Order response details",
            f"  Order ID: {response.get('orderId', 'not returned')}",
            f"  Status: {response.get('status', 'not returned')}",
            f"  Executed quantity: {response.get('executedQty', 'not returned')}",
            f"  Average price: {avg_price if avg_price not in (None, '') else 'not returned'}",
        ]
    )
