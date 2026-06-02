from __future__ import annotations

import hashlib
import hmac
import logging
from typing import Any
from urllib.parse import urlencode

import requests


class BinanceAPIError(RuntimeError):
    """Raised when Binance returns an error response."""


class BinanceFuturesClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: int = 10,
    ) -> None:
        if not api_key or not api_secret:
            raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET are required")

        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": api_key})
        self.logger = logging.getLogger(self.__class__.__name__)

    def place_order(self, order: dict[str, Any]) -> dict[str, Any]:
        params: dict[str, Any] = {
            "symbol": order["symbol"],
            "side": order["side"],
            "type": order["type"],
            "quantity": order["quantity"],
            "recvWindow": 5000,
            "timestamp": self.get_server_time(),
        }

        if order["type"] == "LIMIT":
            params["price"] = order["price"]
            params["timeInForce"] = "GTC"

        return self._signed_request("POST", "/fapi/v1/order", params)

    def get_server_time(self) -> int:
        url = f"{self.base_url}/fapi/v1/time"
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as exc:
            self.logger.exception("Failed to fetch Binance server time")
            raise ConnectionError(f"could not fetch Binance server time: {exc}") from exc
        except ValueError as exc:
            self.logger.error("Invalid server time response | body=%s", response.text)
            raise BinanceAPIError("Binance returned invalid server time response") from exc

        server_time = data.get("serverTime")
        if not isinstance(server_time, int):
            raise BinanceAPIError(f"Binance returned invalid serverTime: {data}")
        return server_time

    def _signed_request(
        self,
        method: str,
        path: str,
        params: dict[str, Any],
    ) -> dict[str, Any]:
        query = urlencode(params, doseq=True)
        signature = hmac.new(self.api_secret, query.encode("utf-8"), hashlib.sha256).hexdigest()
        signed_params = {**params, "signature": signature}
        url = f"{self.base_url}{path}"

        safe_params = {**params, "signature": "***"}
        self.logger.info("API request | method=%s path=%s params=%s", method, path, safe_params)

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=signed_params,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("Network failure while calling Binance")
            raise ConnectionError(f"network error while calling Binance: {exc}") from exc

        try:
            data = response.json()
        except ValueError as exc:
            self.logger.error("Non-JSON response | status=%s body=%s", response.status_code, response.text)
            raise BinanceAPIError(f"Binance returned non-JSON response: {response.text}") from exc

        if response.status_code >= 400:
            self.logger.error("API error | status=%s response=%s", response.status_code, data)
            message = data.get("msg", data)
            raise BinanceAPIError(f"Binance API error ({response.status_code}): {message}")

        self.logger.info("API response | status=%s response=%s", response.status_code, data)
        return data
