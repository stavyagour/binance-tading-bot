"""Low-level Binance Futures Testnet REST client."""

from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logger("client")


class BinanceClientError(Exception):
    """Wraps API-level and network-level errors from Binance."""

    def __init__(self, message: str, code: int | None = None):
        super().__init__(message)
        self.code = code


class BinanceClient:
    """Thin wrapper around the Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.debug("BinanceClient created — base_url=%s", self.base_url)

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _sign(self, params: dict) -> dict:
        query = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _get(self, path: str, params: dict | None = None, signed: bool = False) -> Any:
        params = params or {}
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params = self._sign(params)
        url = self.base_url + path
        logger.debug("GET %s params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self.session.get(url, params=params, timeout=30)
        except requests.exceptions.RequestException as exc:
            logger.error("Network error on GET %s: %s", url, exc)
            raise BinanceClientError(f"Network error: {exc}") from exc
        return self._handle(resp)

    def _post(self, path: str, params: dict, signed: bool = True) -> Any:
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params = self._sign(params)
        url = self.base_url + path
        logger.debug(
            "POST %s params=%s",
            url,
            {k: v for k, v in params.items() if k != "signature"},
        )
        try:
            resp = self.session.post(url, data=params, timeout=30)
        except requests.exceptions.RequestException as exc:
            logger.error("Network error on POST %s: %s", url, exc)
            raise BinanceClientError(f"Network error: {exc}") from exc
        return self._handle(resp)

    @staticmethod
    def _handle(resp: requests.Response) -> Any:
        logger.debug("Response %s: %s", resp.status_code, resp.text[:500])
        try:
            data = resp.json()
        except ValueError:
            raise BinanceClientError(f"Non-JSON response (HTTP {resp.status_code}): {resp.text}")
        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            code = data.get("code")
            msg = data.get("msg", "Unknown API error")
            logger.error("API error %s: %s", code, msg)
            raise BinanceClientError(f"API error {code}: {msg}", code=code)
        return data

    # ------------------------------------------------------------------
    # Public API surface
    # ------------------------------------------------------------------

    def ping(self) -> bool:
        """Return True if the testnet is reachable."""
        try:
            self._get("/fapi/v1/ping")
            logger.info("Ping successful")
            return True
        except BinanceClientError:
            return False

    def get_exchange_info(self) -> dict:
        return self._get("/fapi/v1/exchangeInfo")

    def new_order(self, **kwargs) -> dict:
        """Place a new futures order. Kwargs map directly to Binance API params."""
        return self._post("/fapi/v1/order", params=dict(**kwargs))

    def get_order(self, symbol: str, order_id: int) -> dict:
        return self._get(
            "/fapi/v1/order",
            params={"symbol": symbol, "orderId": order_id},
            signed=True,
        )
