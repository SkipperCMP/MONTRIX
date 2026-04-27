"""Market and exchange precheck models for Binance-first execution foundation."""

from __future__ import annotations

from dataclasses import dataclass

from modules.risk.application.models import GateVerdict


@dataclass(slots=True, frozen=True)
class BinanceConnectivityTruth:
    """Typed Binance connectivity truth for the active execution exchange."""

    configured: bool
    api_key_present: bool
    api_secret_present: bool
    connectivity_enabled: bool
    health_status: str = 'UNKNOWN'
    ping_ok: bool = False
    ping_latency_ms: float | None = None
    account_read_allowed: bool = False
    account_type: str | None = None
    checked_at: str = 'bootstrap-preview'
    source: str = 'config'
    blocker_code: str | None = None
    blocker_message: str | None = None


@dataclass(slots=True, frozen=True)
class ExchangeCapabilityTruth:
    """Typed capability truth for the active execution exchange."""

    exchange: str
    enabled: bool = True
    supports_manual: bool = True
    supports_assisted: bool = True
    supports_bounded_auto: bool = True


@dataclass(slots=True, frozen=True)
class BinanceSpotSymbolRule:
    """Minimal Binance Spot rule set needed for baseline precheck."""

    symbol: str
    status: str
    tick_size: float
    step_size: float
    min_qty: float
    min_notional: float


@dataclass(slots=True, frozen=True)
class BinancePrecheckSnapshot:
    """Snapshot of exchange capability and per-symbol rule truth."""

    capability: ExchangeCapabilityTruth
    symbol_rules: dict[str, BinanceSpotSymbolRule]


@dataclass(slots=True, frozen=True)
class BinancePrecheckEvaluation:
    """Typed result of Binance-facing precheck before any submit path exists."""

    verdict: GateVerdict
    capability: ExchangeCapabilityTruth
    symbol_rule: BinanceSpotSymbolRule | None
    normalized_qty: float | None
    notional: float | None


@dataclass(slots=True, frozen=True)
class BinanceConnectivityEvaluation:
    """Typed result of Binance connectivity foundation before any submit path exists."""

    verdict: GateVerdict
    truth: BinanceConnectivityTruth