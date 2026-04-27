"""Intelligence domain models for read-only signal metrics."""

from __future__ import annotations

from dataclasses import dataclass

from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


SIGNAL_METRIC_NAMES: tuple[str, ...] = (
    'liquidity',
    'volatility',
    'momentum',
    'spread',
    'freshness',
    'confidence',
    'risk_penalty',
    'market_context',
)

RISK_TIER_PENALTIES: dict[str, float] = {
    'minimal_risk': 0.0,
    'moderate_risk': 0.25,
    'risky': 0.5,
}


@dataclass(frozen=True, slots=True)
class SignalMetricVector:
    """Normalized read-only metric vector derived from a signal observation.

    Metrics explain what the signal contains. They are not a recommendation,
    not a score/rank, and never own execution authority.
    """

    signal_id: str
    symbol: str
    venue: str
    timeframe: str
    liquidity: float
    volatility: float
    momentum: float
    spread: float
    freshness: float
    confidence: float
    risk_penalty: float
    market_context: float
    explanation_inputs: tuple[str, ...] = ()
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Metric vectors are read-only evidence and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose metric evidence without score/rank/order authority."""

        return {
            'signal_id': self.signal_id,
            'symbol': self.symbol,
            'venue': self.venue,
            'timeframe': self.timeframe,
            'metrics': {
                'liquidity': float(self.liquidity),
                'volatility': float(self.volatility),
                'momentum': float(self.momentum),
                'spread': float(self.spread),
                'freshness': float(self.freshness),
                'confidence': float(self.confidence),
                'risk_penalty': float(self.risk_penalty),
                'market_context': float(self.market_context),
            },
            'explanation_inputs': tuple(self.explanation_inputs),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
        }
