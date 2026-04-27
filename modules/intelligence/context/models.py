"""Read-only market context models for intelligence runtime surfaces."""

from __future__ import annotations

from dataclasses import dataclass

from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


@dataclass(frozen=True, slots=True)
class MarketContextPolicy:
    """Deterministic thresholds for deriving a compact market context layer."""

    trend_change_threshold_pct: float = 1.0
    impulse_change_threshold_pct: float = 5.0
    high_liquidity_quote_volume: float = 100_000_000.0
    medium_liquidity_quote_volume: float = 10_000_000.0
    wide_spread_bps: float = 10.0
    max_spread_bps_for_score: float = 20.0


@dataclass(frozen=True, slots=True)
class MarketContextSnapshot:
    """Read-only market context summary for a primary market symbol."""

    symbol: str
    status: str
    regime: str
    liquidity_band: str
    volatility_band: str
    spread_bps: float | None
    price_change_percent: float
    quote_volume: float
    last_price: float
    bid_price: float
    ask_price: float
    context_score: float
    updated_at: str
    primary_reason_code: str
    summary: str
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Market context is read-only evidence and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose a JSON-friendly read model without action authority."""

        return {
            'symbol': self.symbol,
            'status': self.status,
            'regime': self.regime,
            'liquidity_band': self.liquidity_band,
            'volatility_band': self.volatility_band,
            'spread_bps': None if self.spread_bps is None else float(self.spread_bps),
            'price_change_percent': float(self.price_change_percent),
            'quote_volume': float(self.quote_volume),
            'last_price': float(self.last_price),
            'bid_price': float(self.bid_price),
            'ask_price': float(self.ask_price),
            'context_score': float(self.context_score),
            'updated_at': self.updated_at,
            'primary_reason_code': self.primary_reason_code,
            'summary': self.summary,
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class MarketContextResult:
    """Read-only market context result surfaced through runtime/read-model layers."""

    status: str
    context: MarketContextSnapshot | None
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    next_action: str = 'Inspect runtime market truth before future signal runtime.'
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Market context results are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose a compact market-context read model without action authority."""

        return {
            'status': self.status,
            'context': None if self.context is None else self.context.to_read_model(),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'next_action': self.next_action,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }