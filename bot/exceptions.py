"""Custom exceptions used by the trading bot."""


class TradingBotError(Exception):
    """Base exception for expected trading bot failures."""


class ConfigurationError(TradingBotError):
    """Raised when required application configuration is missing or invalid."""


class ValidationError(TradingBotError):
    """Raised when CLI input fails validation."""


class NetworkError(TradingBotError):
    """Raised when the Binance API cannot be reached reliably."""


class ExchangeAPIError(TradingBotError):
    """Raised when Binance rejects an API request."""


class OrderPlacementError(TradingBotError):
    """Raised when an order could not be placed for an expected reason."""

