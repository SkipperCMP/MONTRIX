"""Application models for intelligence metric derivation."""

from __future__ import annotations

from dataclasses import dataclass

from modules.intelligence.domain.models import SignalMetricVector
from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


@dataclass(frozen=True, slots=True)
class SignalMetricsPolicy:
    """Deterministic policy for deriving read-only signal metrics."""

    default_unknown_metric: float = 0.5
    stale_freshness_metric: float = 0.35
    max_spread_bps: float = 10.0


@dataclass(frozen=True, slots=True)
class SignalMetricsResult:
    """Result of deriving a shared signal metrics vector."""

    accepted: bool
    status: str
    metrics: SignalMetricVector | None
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Metrics results are read-only context and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose metrics evidence for future scoring/explain layers."""

        return {
            'accepted': self.accepted,
            'status': self.status,
            'metrics': None if self.metrics is None else self.metrics.to_read_model(),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
        }