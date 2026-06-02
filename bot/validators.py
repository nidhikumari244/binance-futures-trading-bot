from __future__ import annotations

from decimal import Decimal, InvalidOperation


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def normalize_symbol(symbol: str) -> str:
    value = symbol.strip().upper()
    if not value:
        raise ValueError("symbol is required, for example BTCUSDT")
    if not value.endswith("USDT"):
        raise ValueError("this task expects a USDT-M futures symbol, for example BTCUSDT")
    if not value.isalnum():
        raise ValueError("symbol must contain only letters and numbers")
    return value


def normalize_side(side: str) -> str:
    value = side.strip().upper()
    if value not in VALID_SIDES:
        raise ValueError("side must be BUY or SELL")
    return value


def normalize_order_type(order_type: str) -> str:
    value = order_type.strip().upper()
    if value not in VALID_ORDER_TYPES:
        raise ValueError("order type must be MARKET or LIMIT")
    return value


def positive_decimal(value: str, field_name: str) -> str:
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"{field_name} must be a valid number") from exc

    if number <= 0:
        raise ValueError(f"{field_name} must be greater than zero")
    return format(number.normalize(), "f")


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
) -> dict[str, str]:
    normalized_type = normalize_order_type(order_type)
    normalized_price = None

    if normalized_type == "LIMIT":
        if price is None:
            raise ValueError("price is required for LIMIT orders")
        normalized_price = positive_decimal(price, "price")
    elif price is not None:
        raise ValueError("price should only be supplied for LIMIT orders")

    validated = {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "order_type": normalized_type,
        "quantity": positive_decimal(quantity, "quantity"),
    }
    if normalized_price is not None:
        validated["price"] = normalized_price
    return validated
