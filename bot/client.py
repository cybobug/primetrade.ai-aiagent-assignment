import time
import hmac
import hashlib
import urllib.parse
import requests
from typing import Dict, Any, Optional
from bot.logging_config import logger

class BinanceAPIError(Exception):
    """Exception raised for errors returned by the Binance API."""
    def __init__(self, code: int, message: str, response_text: str = ""):
        super().__init__(f"Binance API Error {code}: {message}")
        self.code = code
        self.message = message
        self.response_text = response_text

class BinanceNetworkError(Exception):
    """Exception raised for network or connection issues."""
    pass

class BinanceFuturesClient:
    """
    A direct REST client for the Binance Futures Testnet (USDT-M).
    Handles authentication, request signing, server time synchronization, and detailed logging.
    """
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError("Both API Key and API Secret must be provided.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        # Calculate time offset between local time and Binance server time
        self.time_offset_ms = self._calculate_time_offset()

    def _calculate_time_offset(self) -> int:
        """
        Calculates the time difference (offset) between the local machine and Binance server.
        Helps prevent timestamp errors like "Timestamp for this request is outside of the recvWindow".
        """
        url = f"{self.BASE_URL}/fapi/v1/time"
        logger.debug(f"Fetching server time to sync offset from: {url}")
        try:
            before = int(time.time() * 1000)
            response = requests.get(url, timeout=10)
            after = int(time.time() * 1000)
            
            if response.status_code == 200:
                server_time = response.json()["serverTime"]
                # Approximate network latency correction
                latency = (after - before) // 2
                offset = server_time - (before + latency)
                logger.info(f"Synchronized with Binance Futures server. Local offset: {offset} ms")
                return offset
            else:
                logger.warning(f"Failed to fetch server time. Status: {response.status_code}. Defaulting offset to 0.")
                return 0
        except Exception as e:
            logger.warning(f"Network error while syncing server time: {e}. Defaulting offset to 0.")
            return 0

    def _get_timestamp_ms(self) -> int:
        """Returns the synchronized current time in milliseconds."""
        return int(time.time() * 1000) + self.time_offset_ms

    def _sign_query_string(self, query_string: str) -> str:
        """Generates HMAC-SHA256 signature for the given query string using the API Secret."""
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def _request(self, method: str, path: str, params: Dict[str, Any], signed: bool = True) -> Dict[str, Any]:
        """
        Executes a HTTP request to the Binance Futures Testnet API.
        Handles signing, detailed request/response logging, and standard error classification.
        """
        url = f"{self.BASE_URL}{path}"
        
        # Prepare parameters
        request_params = params.copy()
        if signed:
            request_params["timestamp"] = self._get_timestamp_ms()
            request_params["recvWindow"] = 5000  # 5 seconds receive window
            
            # Serialize parameters in query format to sign
            query_string = urllib.parse.urlencode(request_params)
            signature = self._sign_query_string(query_string)
            request_params["signature"] = signature

        # Detailed Request Logging (sensitive info partially masked or preserved for testnet)
        logger.debug(f"API Request: {method} {url} | Params: {request_params}")
        
        try:
            if method.upper() == "POST":
                # Binance Futures POST requests accept parameters in query format or in body.
                # Form-url-encoded body is standard.
                response = self.session.post(url, data=request_params, timeout=15)
            elif method.upper() == "GET":
                response = self.session.get(url, params=request_params, timeout=15)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
        except requests.RequestException as e:
            logger.error(f"Network failure for request {method} {url}: {e}")
            raise BinanceNetworkError(f"Network connection failed: {e}")

        # Detailed Response Logging
        status_code = response.status_code
        response_text = response.text
        logger.debug(f"API Response [{status_code}]: {response_text}")

        # Handle HTTP / API errors
        if status_code != 200:
            try:
                error_data = response.json()
                code = error_data.get("code", status_code)
                msg = error_data.get("msg", "Unknown API error")
            except Exception:
                code = status_code
                msg = f"HTTP Error {status_code}"
            
            logger.error(f"Binance API Request Failed. Code: {code}, Msg: {msg}")
            raise BinanceAPIError(code, msg, response_text)

        try:
            return response.json()
        except ValueError as e:
            logger.error(f"Failed to parse JSON response: {e}. Raw response: {response_text}")
            raise BinanceAPIError(status_code, "Invalid JSON response from server", response_text)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Sends a request to place an order on the Binance Futures Testnet.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "quantity": str(quantity),
        }
        
        # Map our normalized types to Binance API order types
        if order_type == "MARKET":
            params["type"] = "MARKET"
        elif order_type == "LIMIT":
            params["type"] = "LIMIT"
            params["price"] = str(price)
            params["timeInForce"] = "GTC"  # Good 'Til Cancelled (standard default)
        elif order_type == "STOP_LIMIT":
            # For Binance Futures, a Stop Limit order is type "STOP"
            params["type"] = "STOP"
            params["price"] = str(price)
            params["stopPrice"] = str(stop_price)
            params["timeInForce"] = "GTC"
            
        return self._request("POST", "/fapi/v1/order", params, signed=True)
