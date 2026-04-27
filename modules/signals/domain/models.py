"""Signal domain models for read-only intelligence intake."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping


PrimitiveFeatureValue = str | int | float | bool | None
FeatureMap = Mapping[str, PrimitiveFeatureValue]

SIGNAL_AUTHORITY_NONE = 'none'

SIGNAL_SOURCE_KINDS: tuple[str, ...] = (
    'market_derived',
    'strategy_derived',
    'indicator_derived',
    'operator_research',
    'external_reference',
    'external_intelligence',
)

SIGNAL_KINDS: tuple[str, ...] = (
    'market_observation',
    'strategy_observation',
    'indicator_observation',
    'opportunity_hint',
    'risk_hint',
)

SIGNAL_DIRECTIONS: tuple[str, ...] = (
    'neutral',
    'long_bias',
    'short_bias',
    'watch',
    'block',
)

SIGNAL_RISK_TIERS: tuple[str, ...] = (
    'minimal_risk',
    'moderate_risk',
    'risky',
)

SIGNAL_FRESHNESS_STATUSES: tuple[str, ...] = (
    'fresh',
    'stale',
    'invalid',
)


@dataclass(frozen=True, slots=True)
class SignalObservation:
    """Typed read-only signal observation.

    This entity represents context for intelligence/explain layers only.
    It never grants execution authority and never creates an execution intent.
    """

    signal_id: str
    source_id: str
    source_kind: str
    signal_kind: str
    symbol: str
    venue: str
    timeframe: str
    observed_at: str
    received_at: str
    direction: str = 'neutral'
    confidence: float = 0.0
    strength: float = 0.0
    risk_tier: str = 'minimal_risk'
    features: FeatureMap = field(default_factory=dict)
    explanation_inputs: tuple[str, ...] = ()
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Signals are context only and must never own execution authority."""

        return False

    def normalized_symbol(self) -> str:
        """Return the canonical upper-case symbol representation."""

        return self.symbol.strip().upper()

    def normalized_venue(self) -> str:
        """Return the canonical lower-case venue representation."""

        return self.venue.strip().lower()

    def to_read_model(self) -> dict[str, object]:
        """Expose a JSON-friendly read model without write/submit authority."""

        return {
            'signal_id': self.signal_id,
            'source_id': self.source_id,
            'source_kind': self.source_kind,
            'signal_kind': self.signal_kind,
            'symbol': self.normalized_symbol(),
            'venue': self.normalized_venue(),
            'timeframe': self.timeframe,
            'observed_at': self.observed_at,
            'received_at': self.received_at,
            'direction': self.direction,
            'confidence': float(self.confidence),
            'strength': float(self.strength),
            'risk_tier': self.risk_tier,
            'features': dict(self.features),
            'explanation_inputs': tuple(self.explanation_inputs),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
        }
