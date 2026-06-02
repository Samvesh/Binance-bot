"""Validation helpers for CLI order input."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from bot.exceptions import ValidationError


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


def normalize_symbol(symbol: str | None) -> str:
    """Validate and normalize a trading symbol."""
    if symbol is None or not symbol.strip():
        raise ValidationError("Symbol is required and cannot be empty.")
    return symbol.strip().upper()


def normalize_side(side: str | None) -> str:
    """Validate and normalize order side."""
    normalized = _normalize_required_text(side, "Side")
    if normalized not in VALID_SIDES:
        raise ValidationError("Invalid side. Allowed values are BUY and SELL.")
    return normalized


def normalize_order_type(order_type: str | None) -> str:
    """Validate and normalize order type."""
    normalized = _normalize_required_text(order_type, "Order type").replace("-", "_")
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError(
            "Invalid order type. Allowed values are MARKET, LIMIT, and STOP_LIMIT."
        )
    return normalized


def validate_positive_decimal(value: str | float | int | None, field_name: str) -> Decimal:
    """Validate that a value is numeric and greater than zero."""
    if value is None or str(value).strip() == "":
        raise ValidationError(f"{field_name} is required.")

    try:
        parsed_value = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be numeric.") from None

    if parsed_value <= 0:
        raise ValidationError(f"{field_name} must be greater than 0.")

    return parsed_value


def validate_order_inputs(
    symbol: str | None,
    side: str | None,
    order_type: str | None,
    quantity: str | float | int | None,
    price: str | float | int | None = None,
    stop_price: str | float | int | None = None,
) -> dict[str, str | None]:
    """Validate CLI order fields and return normalized string values."""
    normalized_type = normalize_order_type(order_type)
    normalized_price = None
    normalized_stop_price = None

    if normalized_type in {"LIMIT", "STOP_LIMIT"}:
        normalized_price = str(validate_positive_decimal(price, "Price"))

    if normalized_type == "STOP_LIMIT":
        normalized_stop_price = str(validate_positive_decimal(stop_price, "Stop price"))

    return {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "order_type": normalized_type,
        "quantity": str(validate_positive_decimal(quantity, "Quantity")),
        "price": normalized_price,
        "stop_price": normalized_stop_price,
    }


def _normalize_required_text(value: str | None, field_name: str) -> str:
    if value is None or not value.strip():
        raise ValidationError(f"{field_name} is required and cannot be empty.")
    return value.strip().upper()

