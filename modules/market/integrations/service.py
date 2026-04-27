"""Binance real read-only runtime service."""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import asdict
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from modules.market.integrations.models import (
    BinanceBnbReserveStatus,
    BinanceReadOnlyRuntimeSnapshot,
    BinanceRuntimeBalance,
    BinanceRuntimeHealth,
    BinanceRuntimeMarket,
    BinanceRuntimeSymbol,
    BinanceRuntimeTicker,
    BinanceRuntimeTimeSync,
)

if TYPE_CHECKING:
    from platform.config.settings import Settings


def _utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


TIME_SYNC_REPAIR_COMMAND = r"powershell -ExecutionPolicy Bypass -File scripts\repair_time_sync_windows.ps1"
TIME_SYNC_REPAIR_HINT_OK = "Синхронизация времени подтверждена; repair не требуется."
TIME_SYNC_REPAIR_HINT_REQUIRED = (
    "Запустите repair-команду от имени администратора, затем повторите Binance runtime readiness-check."
)

SUPPORTED_UI_KLINE_INTERVALS = ("1m", "5m", "15m", "1h", "3h")
DEFAULT_UI_KLINE_INTERVAL = "1m"
DEFAULT_UI_KLINE_LIMIT = 120


def _normalize_symbol(value: str) -> str:
    normalized = "".join(ch for ch in value.upper() if ch.isalnum())
    return normalized or "BTCUSDT"


def _normalize_ui_kline_interval(value: str) -> str:
    return value if value in SUPPORTED_UI_KLINE_INTERVALS else DEFAULT_UI_KLINE_INTERVAL


def _normalize_ui_kline_limit(value: int | str | None) -> int:
    try:
        parsed = int(value) if value is not None else DEFAULT_UI_KLINE_LIMIT
    except (TypeError, ValueError):
        parsed = DEFAULT_UI_KLINE_LIMIT
    return max(20, min(parsed, 240))


def _ui_kline_to_chart_candle(symbol: str, interval: str, item: list[Any]) -> dict[str, Any]:
    close_time_ms = int(item[6])
    return {
        "symbol": symbol,
        "interval": interval,
        "open_time_ms": int(item[0]),
        "open_price": float(item[1]),
        "high_price": float(item[2]),
        "low_price": float(item[3]),
        "close_price": float(item[4]),
        "volume": float(item[5]),
        "close_time_ms": close_time_ms,
        "quote_volume": float(item[7]),
        "trade_count": int(item[8]),
        "is_closed": close_time_ms <= int(time.time() * 1000),
        "source": "binance_rest_ui_klines",
    }


class Service:
    """Collect real Binance read-only runtime data through backend REST only."""

    def __init__(self, settings: "Settings") -> None:
        self._settings = settings

    def _normalize_transport_error(self, exc: Exception) -> str:
        error_text = str(exc).lower()
        if "10054" in error_text or "connection reset" in error_text:
            return "BINANCE_CONNECTION_RESET"
        if isinstance(exc, TimeoutError) or "timed out" in error_text or "timeout" in error_text:
            return "BINANCE_TIMEOUT"
        if isinstance(exc, URLError) and getattr(exc, "reason", None) is not None:
            reason_text = str(exc.reason).lower()
            if "10054" in reason_text or "connection reset" in reason_text:
                return "BINANCE_CONNECTION_RESET"
            if "timed out" in reason_text or "timeout" in reason_text:
                return "BINANCE_TIMEOUT"
            if "name or service not known" in reason_text or "nodename nor servname provided" in reason_text:
                return "BINANCE_DNS_ERROR"
        return "BINANCE_TRANSPORT_ERROR"

    def _get_json(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        query = urlencode(params or {})
        url = f"{self._settings.binance_api_base_url}{path}"
        if query:
            url = f"{url}?{query}"

        merged_headers = {
            "Accept": "application/json",
            "User-Agent": "MONTRIX/0.3.x",
        }
        if headers:
            merged_headers.update(headers)

        last_exc: Exception | None = None
        for attempt in range(1, 4):
            request = Request(url, headers=merged_headers)
            try:
                with urlopen(request, timeout=self._settings.binance_ping_timeout_sec) as response:
                    return json.loads(response.read().decode("utf-8"))
            except Exception as exc:
                last_exc = exc
                if attempt < 3:
                    time.sleep(0.15 * attempt)
                    continue

        normalized_error = self._normalize_transport_error(last_exc or RuntimeError("unknown transport error"))
        raise RuntimeError(normalized_error) from last_exc

    def _time_sync(self) -> BinanceRuntimeTimeSync:
        synced_at = _utc_now()
        local_before = int(time.time() * 1000)
        payload = self._get_json("/api/v3/time")
        local_after = int(time.time() * 1000)
        local_time_ms = (local_before + local_after) // 2
        server_time_ms = int(payload["serverTime"])
        clock_offset_ms = float(server_time_ms - local_time_ms)
        absolute_offset_ms = abs(clock_offset_ms)
        max_allowed_offset_ms = float(self._settings.binance_time_sync_max_offset_ms)
        time_sync_ok = absolute_offset_ms <= max_allowed_offset_ms
        repair_required = not time_sync_ok
        primary_reason = None if time_sync_ok else "BINANCE_TIME_SYNC_OFFSET_TOO_LARGE"

        return BinanceRuntimeTimeSync(
            server_time_ms=server_time_ms,
            local_time_ms=local_time_ms,
            clock_offset_ms=clock_offset_ms,
            synced_at=synced_at,
            time_sync_ok=time_sync_ok,
            max_allowed_offset_ms=max_allowed_offset_ms,
            absolute_offset_ms=absolute_offset_ms,
            repair_required=repair_required,
            repair_supported=True,
            repair_requires_admin=True,
            repair_command=TIME_SYNC_REPAIR_COMMAND,
            repair_hint=TIME_SYNC_REPAIR_HINT_REQUIRED if repair_required else TIME_SYNC_REPAIR_HINT_OK,
            primary_reason=primary_reason,
        )

    def _signed_get_json(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        time_sync: BinanceRuntimeTimeSync,
    ) -> Any:
        if not self._settings.binance_api_key or not self._settings.binance_api_secret:
            raise RuntimeError("Binance API credentials are not configured.")
        if time_sync.server_time_ms is None or time_sync.clock_offset_ms is None:
            raise RuntimeError("Binance server time is not available.")

        signed_params = dict(params or {})
        signed_params["timestamp"] = int(time.time() * 1000 + time_sync.clock_offset_ms)
        signed_params["recvWindow"] = self._settings.binance_recv_window_ms
        query = urlencode(signed_params)
        signature = hmac.new(
            self._settings.binance_api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        signed_params["signature"] = signature

        return self._get_json(
            path,
            params=signed_params,
            headers={"X-MBX-APIKEY": self._settings.binance_api_key},
        )

    def collect_read_only_snapshot(self) -> BinanceReadOnlyRuntimeSnapshot:
        checked_at = _utc_now()

        if not self._settings.binance_read_only_runtime_enabled:
            return BinanceReadOnlyRuntimeSnapshot(
                enabled=False,
                exchange="binance_spot",
                configured=bool(self._settings.binance_api_key and self._settings.binance_api_secret),
                market_data_ok=False,
                account_read_enabled=False,
                account_read_ok=False,
                account_type=None,
                can_trade=None,
                health=BinanceRuntimeHealth(
                    ping_ok=False,
                    ping_latency_ms=None,
                    checked_at=checked_at,
                    base_url=self._settings.binance_api_base_url,
                ),
                time_sync=BinanceRuntimeTimeSync(
                    server_time_ms=None,
                    local_time_ms=None,
                    clock_offset_ms=None,
                    synced_at=checked_at,
                    time_sync_ok=False,
                    max_allowed_offset_ms=float(self._settings.binance_time_sync_max_offset_ms),
                    absolute_offset_ms=None,
                    repair_required=False,
                    repair_supported=True,
                    repair_requires_admin=True,
                    repair_command=TIME_SYNC_REPAIR_COMMAND,
                    repair_hint="Binance read-only runtime выключен; repair времени не требуется до включения runtime.",
                    primary_reason="BINANCE_READ_ONLY_RUNTIME_DISABLED",
                ),
                symbols=(),
                tickers=(),
                markets=(),
                balances=(),
                bnb_reserve=BinanceBnbReserveStatus(
                    enabled=self._settings.bnb_reserve_enabled,
                    reserve_symbol=self._settings.bnb_reserve_symbol,
                    min_qty=self._settings.bnb_reserve_min_qty,
                    rebuy_qty=self._settings.bnb_reserve_rebuy_qty,
                    current_qty=0.0,
                    reserve_needed=False,
                ),
                primary_symbol=self._settings.binance_primary_symbol,
                primary_reason="BINANCE_READ_ONLY_RUNTIME_DISABLED",
            )

        ping_started = time.perf_counter()
        self._get_json("/api/v3/ping")
        ping_latency_ms = round((time.perf_counter() - ping_started) * 1000, 2)

        time_sync = self._time_sync()

        exchange_info = self._get_json(
            "/api/v3/exchangeInfo",
            params={"permissions": "SPOT", "showPermissionSets": "true"},
        )
        all_book_tickers = self._get_json("/api/v3/ticker/bookTicker")
        all_tickers_24h = self._get_json("/api/v3/ticker/24hr")

        spot_symbols: list[BinanceRuntimeSymbol] = []
        for item in exchange_info.get("symbols", []):
            if item.get("status") != "TRADING":
                continue

            permissions = item.get("permissions") or []
            permission_sets = item.get("permissionSets") or []
            is_spot_allowed = bool(item.get("isSpotTradingAllowed"))

            has_spot_permission = "SPOT" in permissions
            has_spot_permission_set = any("SPOT" in group for group in permission_sets if isinstance(group, list))

            if not (is_spot_allowed or has_spot_permission or has_spot_permission_set):
                continue

            spot_symbols.append(
                BinanceRuntimeSymbol(
                    symbol=item["symbol"],
                    status=item["status"],
                    base_asset=item["baseAsset"],
                    quote_asset=item["quoteAsset"],
                )
            )
        spot_symbols.sort(key=lambda item: item.symbol)

        wanted_symbols = set(self._settings.binance_runtime_symbols)
        wanted_symbols.add(self._settings.binance_primary_symbol)

        all_book_map = {
            item["symbol"]: item
            for item in all_book_tickers
            if item.get("symbol")
        }
        all_ticker_map = {
            item["symbol"]: item
            for item in all_tickers_24h
            if item.get("symbol")
        }

        book_map = {
            symbol: item
            for symbol, item in all_book_map.items()
            if symbol in wanted_symbols
        }
        ticker_map = {
            symbol: item
            for symbol, item in all_ticker_map.items()
            if symbol in wanted_symbols
        }

        runtime_tickers: list[BinanceRuntimeTicker] = []
        for symbol in sorted(wanted_symbols):
            ticker_24h = ticker_map.get(symbol)
            book = book_map.get(symbol)
            if ticker_24h is None or book is None:
                continue
            runtime_tickers.append(
                BinanceRuntimeTicker(
                    symbol=symbol,
                    last_price=float(ticker_24h["lastPrice"]),
                    bid_price=float(book["bidPrice"]),
                    ask_price=float(book["askPrice"]),
                    price_change_percent=float(ticker_24h["priceChangePercent"]),
                    quote_volume=float(ticker_24h["quoteVolume"]),
                )
            )

        runtime_markets: list[BinanceRuntimeMarket] = []
        for spot_symbol in spot_symbols:
            ticker_24h = all_ticker_map.get(spot_symbol.symbol)
            book = all_book_map.get(spot_symbol.symbol)
            if ticker_24h is None or book is None:
                continue
            runtime_markets.append(
                BinanceRuntimeMarket(
                    symbol=spot_symbol.symbol,
                    base_asset=spot_symbol.base_asset,
                    quote_asset=spot_symbol.quote_asset,
                    last_price=float(ticker_24h["lastPrice"]),
                    bid_price=float(book["bidPrice"]),
                    ask_price=float(book["askPrice"]),
                    price_change_percent=float(ticker_24h["priceChangePercent"]),
                    quote_volume=float(ticker_24h["quoteVolume"]),
                    status=spot_symbol.status,
                    updated_at=checked_at,
                )
            )

        balances: list[BinanceRuntimeBalance] = []
        account_type: str | None = None
        can_trade: bool | None = None
        account_read_enabled = bool(self._settings.binance_api_key and self._settings.binance_api_secret)
        account_read_ok = False

        if account_read_enabled and time_sync.clock_offset_ms is not None:
            try:
                account = self._signed_get_json("/api/v3/account", time_sync=time_sync)
            except RuntimeError:
                account = None
            if account is not None:
                account_type = account.get("accountType")
                can_trade = account.get("canTrade")
                account_read_ok = True
                for item in account.get("balances", []):
                    free = float(item["free"])
                    locked = float(item["locked"])
                    total = free + locked
                    if total <= 0:
                        continue
                    balances.append(
                        BinanceRuntimeBalance(
                            asset=item["asset"],
                            free=free,
                            locked=locked,
                            total=total,
                        )
                    )
                balances.sort(key=lambda item: item.total, reverse=True)

        market_data_ok = bool(spot_symbols) and bool(runtime_tickers)

        bnb_balance = next((item for item in balances if item.asset == "BNB"), None)
        bnb_current_qty = bnb_balance.total if bnb_balance is not None else 0.0
        bnb_reserve_needed = (
            self._settings.bnb_reserve_enabled and bnb_current_qty < self._settings.bnb_reserve_min_qty
        )

        primary_reason = None
        if not market_data_ok:
            primary_reason = "BINANCE_MARKET_DATA_UNAVAILABLE"
        elif not time_sync.time_sync_ok:
            primary_reason = time_sync.primary_reason or "BINANCE_TIME_SYNC_ERROR"
        elif account_read_enabled and not account_read_ok:
            primary_reason = "BINANCE_ACCOUNT_READ_OFF"
        elif not account_read_enabled:
            primary_reason = "BINANCE_ACCOUNT_READ_OFF"

        return BinanceReadOnlyRuntimeSnapshot(
            enabled=True,
            exchange="binance_spot",
            configured=bool(self._settings.binance_api_key and self._settings.binance_api_secret),
            market_data_ok=market_data_ok,
            account_read_enabled=account_read_enabled,
            account_read_ok=account_read_ok,
            account_type=account_type,
            can_trade=can_trade,
            health=BinanceRuntimeHealth(
                ping_ok=True,
                ping_latency_ms=ping_latency_ms,
                checked_at=checked_at,
                base_url=self._settings.binance_api_base_url,
            ),
            time_sync=time_sync,
            symbols=tuple(spot_symbols),
            tickers=tuple(runtime_tickers),
            markets=tuple(runtime_markets),
            balances=tuple(balances),
            bnb_reserve=BinanceBnbReserveStatus(
                enabled=self._settings.bnb_reserve_enabled,
                reserve_symbol=self._settings.bnb_reserve_symbol,
                min_qty=self._settings.bnb_reserve_min_qty,
                rebuy_qty=self._settings.bnb_reserve_rebuy_qty,
                current_qty=bnb_current_qty,
                reserve_needed=bnb_reserve_needed,
            ),
            primary_symbol=self._settings.binance_primary_symbol,
            primary_reason=primary_reason,
        )

    def collect_ui_klines_payload(
        self,
        *,
        symbol: str,
        interval: str,
        limit: int | str | None = DEFAULT_UI_KLINE_LIMIT,
    ) -> dict[str, Any]:
        """Expose public Binance UI klines as a read-only chart payload for the desktop shell."""

        normalized_symbol = _normalize_symbol(symbol)
        normalized_interval = _normalize_ui_kline_interval(interval)
        normalized_limit = _normalize_ui_kline_limit(limit)
        checked_at = _utc_now()

        if not self._settings.binance_read_only_runtime_enabled:
            return {
                "enabled": False,
                "status": "disabled",
                "mode": "read_only_rest_ui_klines",
                "source": "modules.market.integrations.binance_ui_klines",
                "symbol": normalized_symbol,
                "interval": normalized_interval,
                "limit": normalized_limit,
                "updated_at": checked_at,
                "candles": [],
                "candle_count": 0,
                "blockers": ["BINANCE_READ_ONLY_RUNTIME_DISABLED"],
                "warnings": [],
                "authority": "none",
                "execution_authority": "none",
                "recommendation": None,
                "action_preview": None,
                "order_submit": None,
                "ui_command_path": None,
            }

        try:
            payload = self._get_json(
                "/api/v3/uiKlines",
                params={
                    "symbol": normalized_symbol,
                    "interval": normalized_interval,
                    "limit": normalized_limit,
                },
            )
            if not isinstance(payload, list):
                raise RuntimeError("BINANCE_UI_KLINES_PAYLOAD_INVALID")
            candles = [
                _ui_kline_to_chart_candle(normalized_symbol, normalized_interval, item)
                for item in payload
            ]
        except RuntimeError as exc:
            reason = str(exc) or "BINANCE_UI_KLINES_UNAVAILABLE"
            return {
                "enabled": True,
                "status": "degraded",
                "mode": "read_only_rest_ui_klines",
                "source": "modules.market.integrations.binance_ui_klines",
                "symbol": normalized_symbol,
                "interval": normalized_interval,
                "limit": normalized_limit,
                "updated_at": checked_at,
                "candles": [],
                "candle_count": 0,
                "blockers": [reason],
                "warnings": [],
                "authority": "none",
                "execution_authority": "none",
                "recommendation": None,
                "action_preview": None,
                "order_submit": None,
                "ui_command_path": None,
            }

        return {
            "enabled": True,
            "status": "ready" if candles else "empty",
            "mode": "read_only_rest_ui_klines",
            "source": "modules.market.integrations.binance_ui_klines",
            "symbol": normalized_symbol,
            "interval": normalized_interval,
            "limit": normalized_limit,
            "updated_at": checked_at,
            "candles": candles,
            "candle_count": len(candles),
            "blockers": [],
            "warnings": ["REST_UI_KLINES_ONLY_NO_WEBSOCKET_STREAM"],
            "authority": "none",
            "execution_authority": "none",
            "recommendation": None,
            "action_preview": None,
            "order_submit": None,
            "ui_command_path": None,
        }

    def collect_read_only_snapshot_payload(self) -> dict[str, Any]:
        return asdict(self.collect_read_only_snapshot())