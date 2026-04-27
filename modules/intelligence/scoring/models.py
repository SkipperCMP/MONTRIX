"""Deterministic opportunity scoring and candidate models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


OPPORTUNITY_SCORE_BUCKETS: tuple[str, ...] = (
    'ignore',
    'watch',
    'review',
    'priority',
)

OPPORTUNITY_CANDIDATE_STATES: tuple[str, ...] = (
    'suppressed',
    'watch_candidate',
    'review_candidate',
    'priority_candidate',
    'blocked',
)

OPPORTUNITY_CANDIDATE_VISIBILITIES: tuple[str, ...] = (
    'hidden',
    'visible',
)


@dataclass(frozen=True, slots=True)
class OpportunityScoringPolicy:
    """Deterministic no-ML scoring policy for read-only opportunity guidance."""

    liquidity_weight: float = 15.0
    volatility_weight: float = 5.0
    momentum_weight: float = 20.0
    spread_weight: float = 15.0
    freshness_weight: float = 20.0
    confidence_weight: float = 15.0
    market_context_weight: float = 10.0
    risk_penalty_weight: float = 25.0
    watch_threshold: float = 35.0
    review_threshold: float = 55.0
    priority_threshold: float = 75.0


@dataclass(frozen=True, slots=True)
class OpportunityCandidatePolicy:
    """Read-only policy for turning scores into visible candidate records."""

    minimum_visible_score: float = 35.0
    suppress_ignore_bucket: bool = True


@dataclass(frozen=True, slots=True)
class OpportunityScore:
    """Read-only deterministic score derived from a signal metric vector.

    This is operator guidance evidence only. It is not an opportunity candidate,
    not a recommendation, and never grants execution authority.
    """

    signal_id: str
    symbol: str
    venue: str
    timeframe: str
    score: float
    rank_bucket: str
    contributions: Mapping[str, float] = field(default_factory=dict)
    explanation_inputs: tuple[str, ...] = ()
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Scoring outputs are read-only guidance and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose deterministic scoring evidence without action authority."""

        return {
            'signal_id': self.signal_id,
            'symbol': self.symbol,
            'venue': self.venue,
            'timeframe': self.timeframe,
            'score': float(self.score),
            'rank_bucket': self.rank_bucket,
            'contributions': dict(self.contributions),
            'explanation_inputs': tuple(self.explanation_inputs),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'opportunity_candidate': None,
        }


@dataclass(frozen=True, slots=True)
class OpportunityCandidate:
    """Read-only opportunity candidate derived from a deterministic score.

    Candidate records make a scored signal visible as something worth tracking.
    They are not recommendations, not action previews, and never own execution
    authority.
    """

    candidate_id: str
    signal_id: str
    symbol: str
    venue: str
    timeframe: str
    score: float
    rank_bucket: str
    candidate_state: str
    visibility: str
    contributions: Mapping[str, float] = field(default_factory=dict)
    explanation_inputs: tuple[str, ...] = ()
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Opportunity candidates are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose candidate evidence without recommendation/action authority."""

        return {
            'candidate_id': self.candidate_id,
            'signal_id': self.signal_id,
            'symbol': self.symbol,
            'venue': self.venue,
            'timeframe': self.timeframe,
            'score': float(self.score),
            'rank_bucket': self.rank_bucket,
            'candidate_state': self.candidate_state,
            'visibility': self.visibility,
            'contributions': dict(self.contributions),
            'explanation_inputs': tuple(self.explanation_inputs),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class OpportunityCandidateResult:
    """Result of deriving a read-only opportunity candidate from a score."""

    accepted: bool
    status: str
    candidate: OpportunityCandidate | None
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Candidate results are read-only context and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose candidate result without recommendation/action authority."""

        return {
            'accepted': self.accepted,
            'status': self.status,
            'candidate': None if self.candidate is None else self.candidate.to_read_model(),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'order_submit': None,
            'ui_command_path': None,
        }
