"""Deterministic opportunity scoring and candidate services."""

from __future__ import annotations

from modules.intelligence.application.models import SignalMetricsResult
from modules.intelligence.scoring.models import (
    OPPORTUNITY_CANDIDATE_STATES,
    OPPORTUNITY_CANDIDATE_VISIBILITIES,
    OPPORTUNITY_SCORE_BUCKETS,
    OpportunityCandidate,
    OpportunityCandidatePolicy,
    OpportunityCandidateResult,
    OpportunityScore,
    OpportunityScoringPolicy,
)
from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


def _clamp_score(value: float) -> float:
    return max(0.0, min(100.0, float(value)))


def _rank_bucket(score: float, policy: OpportunityScoringPolicy) -> str:
    if score >= policy.priority_threshold:
        return 'priority'
    if score >= policy.review_threshold:
        return 'review'
    if score >= policy.watch_threshold:
        return 'watch'
    return 'ignore'


def _candidate_state_for_bucket(bucket: str) -> str:
    if bucket == 'priority':
        return 'priority_candidate'
    if bucket == 'review':
        return 'review_candidate'
    if bucket == 'watch':
        return 'watch_candidate'
    return 'suppressed'


def _candidate_id(score: OpportunityScore) -> str:
    return f'candidate:{score.signal_id}:{score.symbol}:{score.venue}:{score.timeframe}'


class OpportunityScoringService:
    """Derive a deterministic read-only score from shared signal metrics."""

    def __init__(self, policy: OpportunityScoringPolicy | None = None) -> None:
        self._policy = policy or OpportunityScoringPolicy()

    def score_from_metrics(self, metrics_result: SignalMetricsResult) -> OpportunityScore:
        """Score metrics without creating recommendations or execution authority."""

        blockers: list[str] = []
        warnings: list[str] = list(metrics_result.warnings)

        if metrics_result.authority != SIGNAL_AUTHORITY_NONE or metrics_result.has_execution_authority:
            blockers.append('OPPORTUNITY_SCORING_AUTHORITY_FORBIDDEN')

        if not metrics_result.accepted or metrics_result.metrics is None:
            blockers.append('OPPORTUNITY_SCORING_METRICS_NOT_ACCEPTED')

        if blockers or metrics_result.metrics is None:
            return OpportunityScore(
                signal_id='',
                symbol='',
                venue='',
                timeframe='',
                score=0.0,
                rank_bucket='ignore',
                contributions={},
                explanation_inputs=(),
                blockers=tuple(dict.fromkeys(blockers)),
                warnings=tuple(dict.fromkeys(warnings)),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        metrics = metrics_result.metrics
        if metrics.authority != SIGNAL_AUTHORITY_NONE or metrics.has_execution_authority:
            blockers.append('OPPORTUNITY_SCORING_METRICS_AUTHORITY_FORBIDDEN')

        if blockers:
            return OpportunityScore(
                signal_id=metrics.signal_id,
                symbol=metrics.symbol,
                venue=metrics.venue,
                timeframe=metrics.timeframe,
                score=0.0,
                rank_bucket='ignore',
                contributions={},
                explanation_inputs=tuple(metrics.explanation_inputs),
                blockers=tuple(dict.fromkeys(blockers)),
                warnings=tuple(dict.fromkeys(warnings)),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        policy = self._policy
        contributions = {
            'liquidity': metrics.liquidity * policy.liquidity_weight,
            'volatility': metrics.volatility * policy.volatility_weight,
            'momentum': metrics.momentum * policy.momentum_weight,
            'spread': metrics.spread * policy.spread_weight,
            'freshness': metrics.freshness * policy.freshness_weight,
            'confidence': metrics.confidence * policy.confidence_weight,
            'market_context': metrics.market_context * policy.market_context_weight,
            'risk_penalty': -(metrics.risk_penalty * policy.risk_penalty_weight),
        }

        score = _clamp_score(sum(contributions.values()))
        bucket = _rank_bucket(score, policy)

        if bucket not in OPPORTUNITY_SCORE_BUCKETS:
            blockers.append('OPPORTUNITY_SCORING_BUCKET_UNKNOWN')

        if metrics.risk_penalty >= 0.5:
            warnings.append('OPPORTUNITY_SCORING_HIGH_RISK_PENALTY')

        return OpportunityScore(
            signal_id=metrics.signal_id,
            symbol=metrics.symbol,
            venue=metrics.venue,
            timeframe=metrics.timeframe,
            score=round(score, 4),
            rank_bucket=bucket,
            contributions={key: round(value, 4) for key, value in contributions.items()},
            explanation_inputs=tuple(metrics.explanation_inputs),
            blockers=tuple(dict.fromkeys(blockers)),
            warnings=tuple(dict.fromkeys((*warnings, *metrics.warnings))),
            authority=SIGNAL_AUTHORITY_NONE,
        )


class OpportunityCandidateService:
    """Create read-only opportunity candidates from deterministic scores."""

    def __init__(self, policy: OpportunityCandidatePolicy | None = None) -> None:
        self._policy = policy or OpportunityCandidatePolicy()

    def candidate_from_score(self, score: OpportunityScore) -> OpportunityCandidateResult:
        """Create a candidate record without recommendations or execution authority."""

        blockers: list[str] = list(score.blockers)
        warnings: list[str] = list(score.warnings)

        if score.authority != SIGNAL_AUTHORITY_NONE or score.has_execution_authority:
            blockers.append('OPPORTUNITY_CANDIDATE_AUTHORITY_FORBIDDEN')

        if score.rank_bucket not in OPPORTUNITY_SCORE_BUCKETS:
            blockers.append('OPPORTUNITY_CANDIDATE_SCORE_BUCKET_UNKNOWN')

        if blockers:
            return OpportunityCandidateResult(
                accepted=False,
                status='blocked',
                candidate=None,
                blockers=tuple(dict.fromkeys(blockers)),
                warnings=tuple(dict.fromkeys(warnings)),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        state = _candidate_state_for_bucket(score.rank_bucket)
        if state not in OPPORTUNITY_CANDIDATE_STATES:
            return OpportunityCandidateResult(
                accepted=False,
                status='blocked',
                candidate=None,
                blockers=('OPPORTUNITY_CANDIDATE_STATE_UNKNOWN',),
                warnings=tuple(dict.fromkeys(warnings)),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        suppressed = (
            score.score < self._policy.minimum_visible_score
            or (self._policy.suppress_ignore_bucket and score.rank_bucket == 'ignore')
        )
        if suppressed:
            return OpportunityCandidateResult(
                accepted=False,
                status='suppressed',
                candidate=None,
                blockers=(),
                warnings=tuple(dict.fromkeys((*warnings, 'OPPORTUNITY_CANDIDATE_SUPPRESSED'))),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        visibility = 'visible'
        if visibility not in OPPORTUNITY_CANDIDATE_VISIBILITIES:
            return OpportunityCandidateResult(
                accepted=False,
                status='blocked',
                candidate=None,
                blockers=('OPPORTUNITY_CANDIDATE_VISIBILITY_UNKNOWN',),
                warnings=tuple(dict.fromkeys(warnings)),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        candidate = OpportunityCandidate(
            candidate_id=_candidate_id(score),
            signal_id=score.signal_id,
            symbol=score.symbol,
            venue=score.venue,
            timeframe=score.timeframe,
            score=score.score,
            rank_bucket=score.rank_bucket,
            candidate_state=state,
            visibility=visibility,
            contributions=dict(score.contributions),
            explanation_inputs=tuple(score.explanation_inputs),
            blockers=(),
            warnings=tuple(dict.fromkeys(warnings)),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        status = 'degraded' if warnings else 'candidate_ready'
        return OpportunityCandidateResult(
            accepted=True,
            status=status,
            candidate=candidate,
            blockers=(),
            warnings=tuple(dict.fromkeys(warnings)),
            authority=SIGNAL_AUTHORITY_NONE,
        )


class Service(OpportunityCandidateService, OpportunityScoringService):
    """Backward-compatible bounded-context service name."""
