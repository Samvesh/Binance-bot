"""Order models and placement service."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from bot.exceptions import OrderPlacementError, ValidationError
from bot.validators import validate_order_inputs


class OrderClient(Protocol):
    """Protocol for clients that can submit an order payload."""

    def create_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Submit an order payload and return the exchange response."""


@dataclass(frozen=True)
class OrderRequest:
    """Validated order request accepted by the CLI."""

    symbol: str
    side: str
    order_type: str
    quantity: str
    price: str | None = None
    stop_price: str | None = None

    @classmethod
    def from_raw(
        cls,
        symbol: str | None,
        side: str | None,
        order_type: str | None,
        quantity: str | float | int | None,
        price: str | float | int | None = None,
        stop_price: str | float | int | None = None,
    ) -> "OrderRequest":
        """Build an order request from untrusted CLI input."""
        values = validate_order_inputs(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        return cls(
            symbol=str(values["symbol"]),
            side=str(values["side"]),
            order_type=str(values["order_type"]),
            quantity=str(values["quantity"]),
            price=values["price"],
            stop_price=values["stop_price"],
        )


class OrderService:
    """Coordinates order payload creation and placement."""

    def __init__(self, client: OrderClient) -> None:
        self._client = client

    def place_order(self, order: OrderRequest) -> dict[str, Any]:
        """Place a validated order on Binance Futures Testnet."""
        payload = self._build_payload(order)
        return self._client.create_order(payload)

    def _build_payload(self, order: OrderRequest) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "symbol": order.symbol,
            "side": order.side,
            "type": _to_binance_order_type(order.order_type),
            "quantity": order.quantity,
        }

        if order.order_type == "LIMIT":
            if order.price is None:
                raise ValidationError("Price is required for LIMIT orders.")
            payload["price"] = order.price
            payload["timeInForce"] = "GTC"

        if order.order_type == "STOP_LIMIT":
            if order.price is None or order.stop_price is None:
                raise ValidationError(
                    "Price and stop price are required for STOP_LIMIT orders."
                )
            payload["price"] = order.price
            payload["stopPrice"] = order.stop_price
            payload["timeInForce"] = "GTC"

        try:
            return payload
        except Exception as exc:
            raise OrderPlacementError("Unable to build Binance order payload.") from exc


def _to_binance_order_type(order_type: str) -> str:
    if order_type == "STOP_LIMIT":
        return "STOP"
    return order_type
