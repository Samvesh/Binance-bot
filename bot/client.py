"""Binance Futures Testnet client wrapper."""

from __future__ import annotations

import logging
from typing import Any

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv
import os
from requests.exceptions import ConnectionError, ReadTimeout, Timeout

from bot.exceptions import ConfigurationError, ExchangeAPIError, NetworkError


FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com/fapi"


class BinanceFuturesClient:
    """Small wrapper around python-binance for USDT-M Futures Testnet orders."""

    def __init__(self, logger: logging.Logger) -> None:
        load_dotenv()
        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_API_SECRET")

        if not api_key or not api_secret:
            raise ConfigurationError(
                "Missing Binance credentials. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET in your .env file."
            )

        self._logger = logger
        self._client = Client(
            api_key=api_key,
            api_secret=api_secret,
            testnet=True,
            ping=False,
            requests_params={"timeout": 20},
        )
        self._client.FUTURES_URL = FUTURES_TESTNET_BASE_URL

    def create_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Place a futures order and translate low-level exceptions."""
        safe_payload = dict(payload)
        self._logger.info("API request | futures_create_order | payload=%s", safe_payload)

        try:
            response = self._client.futures_create_order(**payload)
        except BinanceAPIException as exc:
            message = f"Binance API error {exc.status_code}: {exc.message}"
            self._logger.error("Binance API exception | %s", message)
            raise ExchangeAPIError(message) from exc
        except BinanceRequestException as exc:
            message = f"Binance request error: {exc.message}"
            self._logger.error("Binance request exception | %s", message)
            raise NetworkError(message) from exc
        except (ConnectionError, ReadTimeout, Timeout) as exc:
            message = "Network error while contacting Binance Futures Testnet."
            self._logger.error("Network failure | %s | detail=%s", message, exc)
            raise NetworkError(message) from exc

        self._logger.info("API response | futures_create_order | response=%s", response)
        return response
