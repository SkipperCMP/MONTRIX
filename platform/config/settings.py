"""Application settings."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


def _env_str(name: str, default: str) -> str:
    value = os.getenv(name)
    if value is None:
        return default
    stripped = value.strip()
    return stripped if stripped else default


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return float(value.strip())
    except ValueError:
        return default


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {'1', 'true', 'yes', 'on'}:
        return True
    if normalized in {'0', 'false', 'no', 'off'}:
        return False
    return default


def _env_csv(name: str, default: str) -> tuple[str, ...]:
    value = _env_str(name, default)
    parts = [item.strip().upper() for item in value.split(',')]
    normalized = tuple(item for item in parts if item)
    if normalized:
        return normalized
    return tuple(item.strip().upper() for item in default.split(',') if item.strip())


@dataclass(slots=True)
class Settings:
    app_name: str = field(default_factory=lambda: _env_str('MONTRIX_APP_NAME', 'MONTRIX'))
    environment: str = field(default_factory=lambda: _env_str('MONTRIX_ENV', 'development'))
    execution_default_mode: str = field(default_factory=lambda: _env_str('MONTRIX_EXECUTION_MODE', 'manual'))
    execution_exchange: str = field(default_factory=lambda: _env_str('MONTRIX_EXECUTION_EXCHANGE', 'binance_spot'))
    max_position_qty: float = field(default_factory=lambda: _env_float('MONTRIX_MAX_POSITION_QTY', 1.0))
    default_reference_price: float = field(default_factory=lambda: _env_float('MONTRIX_DEFAULT_REFERENCE_PRICE', 84936.20))
    binance_api_key: str = field(default_factory=lambda: _env_str('MONTRIX_BINANCE_API_KEY', ''))
    binance_api_secret: str = field(default_factory=lambda: _env_str('MONTRIX_BINANCE_API_SECRET', ''))
    binance_connectivity_enabled: bool = field(default_factory=lambda: _env_bool('MONTRIX_BINANCE_CONNECTIVITY_ENABLED', False))
    binance_ping_timeout_sec: float = field(default_factory=lambda: _env_float('MONTRIX_BINANCE_PING_TIMEOUT_SEC', 3.0))
    binance_api_base_url: str = field(default_factory=lambda: _env_str('MONTRIX_BINANCE_API_BASE_URL', 'https://api.binance.com'))
    binance_recv_window_ms: int = field(default_factory=lambda: int(_env_float('MONTRIX_BINANCE_RECV_WINDOW_MS', 5000)))
    binance_read_only_runtime_enabled: bool = field(default_factory=lambda: _env_bool('MONTRIX_BINANCE_READ_ONLY_RUNTIME_ENABLED', False))
    binance_runtime_symbols: tuple[str, ...] = field(default_factory=lambda: _env_csv('MONTRIX_BINANCE_RUNTIME_SYMBOLS', 'BTCUSDT,ETHUSDT,SOLUSDT,BNBUSDT,ADAUSDT'))
    binance_primary_symbol: str = field(default_factory=lambda: _env_str('MONTRIX_BINANCE_PRIMARY_SYMBOL', 'BTCUSDT'))
    binance_time_sync_max_offset_ms: float = field(default_factory=lambda: _env_float('MONTRIX_BINANCE_TIME_SYNC_MAX_OFFSET_MS', 1000.0))
    bnb_reserve_enabled: bool = field(default_factory=lambda: _env_bool('MONTRIX_BNB_RESERVE_ENABLED', False))
    bnb_reserve_min_qty: float = field(default_factory=lambda: _env_float('MONTRIX_BNB_RESERVE_MIN_QTY', 0.02))
    bnb_reserve_rebuy_qty: float = field(default_factory=lambda: _env_float('MONTRIX_BNB_RESERVE_REBUY_QTY', 0.05))
    bnb_reserve_symbol: str = field(default_factory=lambda: _env_str('MONTRIX_BNB_RESERVE_SYMBOL', 'BNBUSDT'))
    future_execution_venues: tuple[str, ...] = field(default_factory=lambda: _env_csv('MONTRIX_FUTURE_EXECUTION_VENUES', 'BINANCE,BYBIT,OKX,KRAKEN,COINBASE_ADVANCED,HYPERLIQUID'))
    external_intelligence_sources: tuple[str, ...] = field(default_factory=lambda: _env_csv('MONTRIX_EXTERNAL_INTELLIGENCE_SOURCES', 'POLYMARKET,HYPERLIQUID,BIRDEYE,ETHERSCAN'))
    external_intelligence_enabled: bool = field(default_factory=lambda: _env_bool('MONTRIX_EXTERNAL_INTELLIGENCE_ENABLED', False))