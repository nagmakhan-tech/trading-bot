from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

logger = setup_logger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    """Raised when Binance returns a non-2xx response or error payload."""

    def __init__(self, code: int | str, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error [{code}]: {message}")


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/json",
            }
        )

    # ------------------------------------------------------------------ #
    # Internal helpers                                                     #
    # ------------------------------------------------------------------ #

    def _sign(self, params: dict) -> dict:
        query = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"), query.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(
        self, method: str, endpoint: str, params: dict | None = None, signed: bool = True
    ) -> Any:
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params = self._sign(params)

        logger.debug("REQUEST  %s %s | params=%s", method.upper(), endpoint, params)

        try:
            resp = self.session.request(method, url, params=params, timeout=10)
        except requests.ConnectionError as exc:
            logger.error("Network error connecting to %s: %s", url, exc)
            raise ConnectionError(f"Network error: {exc}") from exc
        except requests.Timeout:
            logger.error("Request timed out: %s %s", method.upper(), url)
            raise TimeoutError("Request to Binance timed out.") from None

        logger.debug("RESPONSE %s %s | status=%s body=%s", method.upper(), endpoint, resp.status_code, resp.text[:500])

        try:
            data = resp.json()
        except ValueError:
            logger.error("Non-JSON response: %s", resp.text[:300])
            raise BinanceAPIError("PARSE_ERROR", f"Non-JSON response (HTTP {resp.status_code})")

        # Binance surfaces errors inside a 200 with {"code": <negative>, "msg": "..."}
        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            logger.error("API error: code=%s msg=%s", data.get("code"), data.get("msg"))
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        if not resp.ok:
            logger.error("HTTP %s from %s: %s", resp.status_code, url, resp.text[:300])
            raise BinanceAPIError(resp.status_code, resp.text[:300])

        return data

    # ------------------------------------------------------------------ #
    # Public API                                                           #
    # ------------------------------------------------------------------ #

    def get_server_time(self) -> dict:
        return self._request("GET", "/fapi/v1/time", signed=False)

    def get_exchange_info(self) -> dict:
        return self._request("GET", "/fapi/v1/exchangeInfo", signed=False)

    def place_order(self, params: dict) -> dict:
        """POST /fapi/v1/order — place any order type."""
        return self._request("POST", "/fapi/v1/order", params=params)
