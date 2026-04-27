"""Composition root for MONTRIX."""

from __future__ import annotations

from dataclasses import dataclass

from modules.market.application.models import (
    BinanceConnectivityTruth,
    BinancePrecheckSnapshot,
    BinanceSpotSymbolRule,
    ExchangeCapabilityTruth,
)
from modules.market.application.service import Service as MarketService
from modules.market.integrations.service import Service as BinanceRuntimeService
from modules.risk.application.service import Service as RiskService
from modules.trading.application.service import Service as TradingService
from platform.config.service import load_local_env
from platform.config.settings import Settings


@dataclass(slots=True)
class AppContainer:
    """Minimal application container for the canonical execution gate."""

    settings: Settings
    market_service: MarketService
    binance_runtime_service: BinanceRuntimeService
    risk_service: RiskService
    trading_service: TradingService


def wire() -> AppContainer:
    """Wire application dependencies for the baseline execution/risk path."""

    load_local_env()
    settings = Settings()

    market_service = MarketService(
        snapshot=BinancePrecheckSnapshot(
            capability=ExchangeCapabilityTruth(exchange=settings.execution_exchange),
            symbol_rules={
                'BTCUSDT': BinanceSpotSymbolRule(
                    symbol='BTCUSDT',
                    status='TRADING',
                    tick_size=0.01,
                    step_size=0.0001,
                    min_qty=0.0001,
                    min_notional=10.0,
                ),
                'ETHUSDT': BinanceSpotSymbolRule(
                    symbol='ETHUSDT',
                    status='TRADING',
                    tick_size=0.01,
                    step_size=0.001,
                    min_qty=0.001,
                    min_notional=10.0,
                ),
            },
        ),
        connectivity_truth=BinanceConnectivityTruth(
            configured=bool(settings.binance_api_key and settings.binance_api_secret),
            api_key_present=bool(settings.binance_api_key),
            api_secret_present=bool(settings.binance_api_secret),
            connectivity_enabled=settings.binance_connectivity_enabled,
            health_status='UNKNOWN' if not settings.binance_connectivity_enabled else 'DEGRADED',
            ping_ok=False,
            ping_latency_ms=None,
            account_read_allowed=False,
            account_type='SPOT',
            checked_at='bootstrap-preview',
            source='settings',
        ),
    )

    binance_runtime_service = BinanceRuntimeService(settings)
    risk_service = RiskService(max_position_qty=settings.max_position_qty)
    trading_service = TradingService(
        risk_service=risk_service,
        market_service=market_service,
    )

    return AppContainer(
        settings=settings,
        market_service=market_service,
        binance_runtime_service=binance_runtime_service,
        risk_service=risk_service,
        trading_service=trading_service,
    )