from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import URLError

from modules.market.integrations.service import Service


class _FakeResponse:
    def __init__(self, payload: str) -> None:
        self._payload = payload.encode("utf-8")

    def read(self) -> bytes:
        return self._payload

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


def _settings(**overrides):
    defaults = dict(
        binance_api_key="",
        binance_api_secret="",
        binance_api_base_url="https://api.binance.com",
        binance_ping_timeout_sec=3.0,
        binance_recv_window_ms=5000,
        binance_read_only_runtime_enabled=False,
        binance_runtime_symbols=("BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "ADAUSDT"),
        binance_primary_symbol="BTCUSDT",
        binance_time_sync_max_offset_ms=1000.0,
        bnb_reserve_enabled=False,
        bnb_reserve_min_qty=0.02,
        bnb_reserve_rebuy_qty=0.05,
        bnb_reserve_symbol="BNBUSDT",
    )
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def test_collect_read_only_snapshot_returns_disabled_surface_when_runtime_off() -> None:
    service = Service(_settings(binance_read_only_runtime_enabled=False))

    snapshot = service.collect_read_only_snapshot()

    assert snapshot.enabled is False
    assert snapshot.primary_reason == "BINANCE_READ_ONLY_RUNTIME_DISABLED"
    assert snapshot.market_data_ok is False
    assert snapshot.account_read_ok is False
    assert snapshot.markets == ()


def test_collect_read_only_snapshot_reads_public_market_data_and_full_symbol_catalog() -> None:
    settings = _settings(
        binance_read_only_runtime_enabled=True,
        binance_runtime_symbols=("BTCUSDT", "ETHUSDT"),
        binance_primary_symbol="BTCUSDT",
        binance_api_key="",
        binance_api_secret="",
    )
    service = Service(settings)

    payloads = iter(
        [
            "{}",
            '{"serverTime": 1712572800000}',
            '{"symbols":[{"symbol":"BTCUSDT","status":"TRADING","baseAsset":"BTC","quoteAsset":"USDT","permissions":["SPOT"]},{"symbol":"ETHUSDT","status":"TRADING","baseAsset":"ETH","quoteAsset":"USDT","permissions":["SPOT"]},{"symbol":"BNBUSDT","status":"TRADING","baseAsset":"BNB","quoteAsset":"USDT","permissions":["SPOT"]}]}',
            '[{"symbol":"BTCUSDT","bidPrice":"84900.00","askPrice":"84910.00"},{"symbol":"ETHUSDT","bidPrice":"3200.00","askPrice":"3201.00"}]',
            '[{"symbol":"BTCUSDT","lastPrice":"84905.00","priceChangePercent":"1.25","quoteVolume":"1280000000"},{"symbol":"ETHUSDT","lastPrice":"3200.50","priceChangePercent":"0.75","quoteVolume":"640000000"}]',
        ]
    )

    with (
        patch("modules.market.integrations.service.time.time", return_value=1712572800.0),
        patch("modules.market.integrations.service.urlopen", side_effect=lambda *args, **kwargs: _FakeResponse(next(payloads))),
    ):
        snapshot = service.collect_read_only_snapshot()

    assert snapshot.enabled is True
    assert snapshot.market_data_ok is True
    assert snapshot.health.ping_ok is True
    assert snapshot.time_sync.time_sync_ok is True
    assert snapshot.time_sync.max_allowed_offset_ms == 1000.0
    assert snapshot.time_sync.repair_required is False
    assert snapshot.time_sync.repair_supported is True
    assert snapshot.time_sync.repair_requires_admin is True
    assert "repair_time_sync_windows.ps1" in snapshot.time_sync.repair_command
    assert snapshot.account_read_ok is False
    assert len(snapshot.symbols) == 3
    assert len(snapshot.tickers) == 2
    assert len(snapshot.markets) == 2
    assert snapshot.markets[0].base_asset == "BTC"
    assert snapshot.markets[0].quote_asset == "USDT"


def test_collect_read_only_snapshot_marks_time_sync_error_when_offset_too_large() -> None:
    settings = _settings(
        binance_read_only_runtime_enabled=True,
        binance_runtime_symbols=("BTCUSDT",),
        binance_primary_symbol="BTCUSDT",
        binance_time_sync_max_offset_ms=0.0,
    )
    service = Service(settings)

    payloads = iter(
        [
            "{}",
            '{"serverTime": 1712572800000}',
            '{"symbols":[{"symbol":"BTCUSDT","status":"TRADING","baseAsset":"BTC","quoteAsset":"USDT","permissions":["SPOT"]}]}',
            '[{"symbol":"BTCUSDT","bidPrice":"84900.00","askPrice":"84910.00"}]',
            '[{"symbol":"BTCUSDT","lastPrice":"84905.00","priceChangePercent":"1.25","quoteVolume":"1280000000"}]',
        ]
    )

    with (
        patch("modules.market.integrations.service.time.time", return_value=1712572800.5),
        patch("modules.market.integrations.service.urlopen", side_effect=lambda *args, **kwargs: _FakeResponse(next(payloads))),
    ):
        snapshot = service.collect_read_only_snapshot()

    assert snapshot.time_sync.time_sync_ok is False
    assert snapshot.time_sync.max_allowed_offset_ms == 0.0
    assert snapshot.time_sync.absolute_offset_ms is not None
    assert snapshot.time_sync.repair_required is True
    assert snapshot.time_sync.repair_supported is True
    assert snapshot.time_sync.repair_requires_admin is True
    assert "repair_time_sync_windows.ps1" in snapshot.time_sync.repair_command
    assert "администратора" in snapshot.time_sync.repair_hint
    assert snapshot.primary_reason == "BINANCE_TIME_SYNC_OFFSET_TOO_LARGE"


def test_collect_read_only_snapshot_surfaces_bnb_reserve_need() -> None:
    settings = _settings(
        binance_read_only_runtime_enabled=True,
        binance_runtime_symbols=("BTCUSDT",),
        binance_primary_symbol="BTCUSDT",
        binance_api_key="key",
        binance_api_secret="secret",
        bnb_reserve_enabled=True,
        bnb_reserve_min_qty=0.02,
        bnb_reserve_rebuy_qty=0.05,
    )
    service = Service(settings)

    payloads = iter(
        [
            "{}",
            '{"serverTime": 1712572800000}',
            '{"symbols":[{"symbol":"BTCUSDT","status":"TRADING","baseAsset":"BTC","quoteAsset":"USDT","permissions":["SPOT"]}]}',
            '[{"symbol":"BTCUSDT","bidPrice":"84900.00","askPrice":"84910.00"}]',
            '[{"symbol":"BTCUSDT","lastPrice":"84905.00","priceChangePercent":"1.25","quoteVolume":"1280000000"}]',
            '{"accountType":"SPOT","canTrade":true,"balances":[{"asset":"USDT","free":"100.0","locked":"0.0"},{"asset":"BNB","free":"0.005","locked":"0.0"}]}',
        ]
    )

    with (
        patch("modules.market.integrations.service.time.time", return_value=1712572800.0),
        patch("modules.market.integrations.service.urlopen", side_effect=lambda *args, **kwargs: _FakeResponse(next(payloads))),
    ):
        snapshot = service.collect_read_only_snapshot()

    assert snapshot.account_read_ok is True
    assert snapshot.bnb_reserve.enabled is True
    assert snapshot.bnb_reserve.current_qty == 0.005
    assert snapshot.bnb_reserve.reserve_needed is True


def test_get_json_retries_transient_connection_reset_and_then_succeeds() -> None:
    service = Service(_settings(binance_read_only_runtime_enabled=True))
    responses = iter(
        [
            URLError(ConnectionResetError(10054, "connection reset by peer")),
            _FakeResponse('{"serverTime": 1712572800000}'),
        ]
    )

    def _side_effect(*args, **kwargs):
        response = next(responses)
        if isinstance(response, Exception):
            raise response
        return response

    with patch("modules.market.integrations.service.urlopen", side_effect=_side_effect):
        payload = service._get_json("/api/v3/time")

    assert payload["serverTime"] == 1712572800000


def test_collect_read_only_snapshot_keeps_market_surface_when_account_read_transport_fails() -> None:
    settings = _settings(
        binance_read_only_runtime_enabled=True,
        binance_runtime_symbols=("BTCUSDT",),
        binance_primary_symbol="BTCUSDT",
        binance_api_key="key",
        binance_api_secret="secret",
    )
    service = Service(settings)

    payloads = iter(
        [
            "{}",
            '{"serverTime": 1712572800000}',
            '{"symbols":[{"symbol":"BTCUSDT","status":"TRADING","baseAsset":"BTC","quoteAsset":"USDT","permissions":["SPOT"]}]}',
            '[{"symbol":"BTCUSDT","bidPrice":"84900.00","askPrice":"84910.00"}]',
            '[{"symbol":"BTCUSDT","lastPrice":"84905.00","priceChangePercent":"1.25","quoteVolume":"1280000000"}]',
        ]
    )

    def _side_effect(*args, **kwargs):
        request = args[0]
        full_url = getattr(request, "full_url", "")
        if "/api/v3/account" in full_url:
            raise URLError(ConnectionResetError(10054, "connection reset by peer"))
        return _FakeResponse(next(payloads))

    with (
        patch("modules.market.integrations.service.time.time", return_value=1712572800.0),
        patch("modules.market.integrations.service.urlopen", side_effect=_side_effect),
    ):
        snapshot = service.collect_read_only_snapshot()

    assert snapshot.market_data_ok is True
    assert snapshot.account_read_enabled is True
    assert snapshot.account_read_ok is False
    assert len(snapshot.markets) == 1
    assert snapshot.primary_reason == "BINANCE_ACCOUNT_READ_OFF"


def test_collect_read_only_snapshot_reads_account_with_server_time_offset_even_when_time_sync_gate_is_degraded() -> None:
    settings = _settings(
        binance_read_only_runtime_enabled=True,
        binance_runtime_symbols=("BTCUSDT",),
        binance_primary_symbol="BTCUSDT",
        binance_api_key="key",
        binance_api_secret="secret",
        binance_time_sync_max_offset_ms=1000.0,
    )
    service = Service(settings)

    payloads = iter(
        [
            "{}",
            '{"serverTime": 1712572800000}',
            '{"symbols":[{"symbol":"BTCUSDT","status":"TRADING","baseAsset":"BTC","quoteAsset":"USDT","permissions":["SPOT"]}]}',
            '[{"symbol":"BTCUSDT","bidPrice":"84900.00","askPrice":"84910.00"}]',
            '[{"symbol":"BTCUSDT","lastPrice":"84905.00","priceChangePercent":"1.25","quoteVolume":"1280000000"}]',
            '{"accountType":"SPOT","canTrade":true,"balances":[{"asset":"USDT","free":"100.0","locked":"0.0"},{"asset":"BNB","free":"0.05","locked":"0.0"}]}',
        ]
    )

    with (
        patch("modules.market.integrations.service.time.time", return_value=1712572802.5),
        patch("modules.market.integrations.service.urlopen", side_effect=lambda *args, **kwargs: _FakeResponse(next(payloads))),
    ):
        snapshot = service.collect_read_only_snapshot()

    assert snapshot.time_sync.time_sync_ok is False
    assert snapshot.time_sync.repair_required is True
    assert "repair_time_sync_windows.ps1" in snapshot.time_sync.repair_command
    assert snapshot.account_read_enabled is True
    assert snapshot.account_read_ok is True
    assert snapshot.balances[0].asset == "USDT"
    assert snapshot.bnb_reserve.current_qty == 0.05
    assert snapshot.primary_reason == "BINANCE_TIME_SYNC_OFFSET_TOO_LARGE"