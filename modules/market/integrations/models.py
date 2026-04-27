"""Integration models for Binance real read-only runtime foundation."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class BinanceRuntimeTimeSync:
    server_time_ms: int | None
    local_time_ms: int | None
    clock_offset_ms: float | None
    synced_at: str
    time_sync_ok: bool
    max_allowed_offset_ms: float
    absolute_offset_ms: float | None
    repair_required: bool
    repair_supported: bool
    repair_requires_admin: bool
    repair_command: str
    repair_hint: str
    primary_reason: str | None = None
    source: str = "binance_rest_server_time"


@dataclass(slots=True, frozen=True)
class BinanceRuntimeHealth:
    ping_ok: bool
    ping_latency_ms: float | None
    checked_at: str
    base_url: str
    source: str = "binance_rest"


@dataclass(slots=True, frozen=True)
class BinanceRuntimeSymbol:
    symbol: str
    status: str
    base_asset: str
    quote_asset: str


@dataclass(slots=True, frozen=True)
class BinanceRuntimeTicker:
    symbol: str
    last_price: float
    bid_price: float
    ask_price: float
    price_change_percent: float
    quote_volume: float


@dataclass(slots=True, frozen=True)
class BinanceRuntimeMarket:
    symbol: str
    base_asset: str
    quote_asset: str
    last_price: float
    bid_price: float
    ask_price: float
    price_change_percent: float
    quote_volume: float
    status: str
    updated_at: str


@dataclass(slots=True, frozen=True)
class BinanceRuntimeBalance:
    asset: str
    free: float
    locked: float
    total: float


@dataclass(slots=True, frozen=True)
class BinanceBnbReserveStatus:
    enabled: bool
    reserve_symbol: str
    min_qty: float
    rebuy_qty: float
    current_qty: float
    reserve_needed: bool


@dataclass(slots=True, frozen=True)
class BinanceReadOnlyRuntimeSnapshot:
    enabled: bool
    exchange: str
    configured: bool
    market_data_ok: bool
    account_read_enabled: bool
    account_read_ok: bool
    account_type: str | None
    can_trade: bool | None
    health: BinanceRuntimeHealth
    time_sync: BinanceRuntimeTimeSync
    symbols: tuple[BinanceRuntimeSymbol, ...]
    tickers: tuple[BinanceRuntimeTicker, ...]
    markets: tuple[BinanceRuntimeMarket, ...]
    balances: tuple[BinanceRuntimeBalance, ...]
    bnb_reserve: BinanceBnbReserveStatus
    primary_symbol: str
    primary_reason: str | None = None