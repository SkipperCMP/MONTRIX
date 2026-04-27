"""Read-only shared signal metrics service."""

from __future__ import annotations

from typing import Mapping

from modules.intelligence.application.models import SignalMetricsPolicy, SignalMetricsResult
from modules.intelligence.domain.models import RISK_TIER_PENALTIES, SignalMetricVector
from modules.signals.application.models import SignalIntakeResult
from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE, PrimitiveFeatureValue


_SCORE_FEATURE_ALIASES: dict[str, tuple[str, ...]] = {
    'liquidity': ('liquidity_score', 'volume_score', 'depth_score'),
    'volatility': ('volatility_score', 'atr_score', 'range_score'),
    'momentum': ('momentum_score', 'trend_score'),
    'market_context': ('market_context_score', 'context_score'),
}

_RESERVED_METRIC_AUTHORITY_KEYS: tuple[str, ...] = (
    'order_submit',
    'execution_intent',
    'strategy_auto_enable',
    'ui_command_path',
    'rank',
    'score',
)


def _clamp_probability(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def _numeric_feature(features: Mapping[str, PrimitiveFeatureValue], key: str) -> float | None:
    value = features.get(key)
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip())
        except ValueError:
            return None
    return None


def _feature_score(
    features: Mapping[str, PrimitiveFeatureValue],
    aliases: tuple[str, ...],
    default: float,
    warnings: list[str],
    warning_code: str,
) -> float:
    for alias in aliases:
        value = _numeric_feature(features, alias)
        if value is None:
            continue
        if value < 0.0 or value > 1.0:
            warnings.append(warning_code)
        return _clamp_probability(value)
    return default


def _spread_score(
    features: Mapping[str, PrimitiveFeatureValue],
    policy: SignalMetricsPolicy,
    warnings: list[str],
) -> float:
    explicit_spread_score = _numeric_feature(features, 'spread_score')
    if explicit_spread_score is not None:
        if explicit_spread_score < 0.0 or explicit_spread_score > 1.0:
            warnings.append('SIGNAL_METRIC_SPREAD_SCORE_CLAMPED')
        return _clamp_probability(explicit_spread_score)

    spread_bps = _numeric_feature(features, 'spread_bps')
    if spread_bps is None:
        return policy.default_unknown_metric
    if spread_bps < 0.0:
        warnings.append('SIGNAL_METRIC_SPREAD_BPS_NEGATIVE')
        return 0.0
    if spread_bps > policy.max_spread_bps:
        warnings.append('SIGNAL_METRIC_SPREAD_WIDE')
    return _clamp_probability(1.0 - (spread_bps / policy.max_spread_bps))


def _freshness_score(freshness_status: str, policy: SignalMetricsPolicy) -> float:
    if freshness_status == 'fresh':
        return 1.0
    if freshness_status == 'stale':
        return _clamp_probability(policy.stale_freshness_metric)
    return 0.0


class SignalMetricsService:
    """Derive shared metrics from normalized signal intake results."""

    def __init__(self, policy: SignalMetricsPolicy | None = None) -> None:
        self._policy = policy or SignalMetricsPolicy()

    def derive_from_intake(self, intake: SignalIntakeResult) -> SignalMetricsResult:
        """Create a read-only metric vector without score/rank/authority."""

        blockers: list[str] = []
        warnings: list[str] = list(intake.warnings)

        if intake.authority != SIGNAL_AUTHORITY_NONE or intake.has_execution_authority:
            blockers.append('SIGNAL_METRICS_AUTHORITY_FORBIDDEN')

        if not intake.accepted or intake.observation is None:
            blockers.append('SIGNAL_METRICS_INTAKE_NOT_ACCEPTED')

        if intake.freshness_status == 'invalid':
            blockers.append('SIGNAL_METRICS_FRESHNESS_INVALID')

        if blockers or intake.observation is None:
            return SignalMetricsResult(
                accepted=False,
                status='rejected',
                metrics=None,
                blockers=tuple(dict.fromkeys(blockers)),
                warnings=tuple(dict.fromkeys(warnings)),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        observation = intake.observation
        features = dict(observation.features)

        for key in features:
            if key in _RESERVED_METRIC_AUTHORITY_KEYS:
                blockers.append('SIGNAL_METRIC_AUTHORITY_KEY_FORBIDDEN')

        if blockers:
            return SignalMetricsResult(
                accepted=False,
                status='rejected',
                metrics=None,
                blockers=tuple(dict.fromkeys(blockers)),
                warnings=tuple(dict.fromkeys(warnings)),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        liquidity = _feature_score(
            features,
            _SCORE_FEATURE_ALIASES['liquidity'],
            self._policy.default_unknown_metric,
            warnings,
            'SIGNAL_METRIC_LIQUIDITY_CLAMPED',
        )
        volatility = _feature_score(
            features,
            _SCORE_FEATURE_ALIASES['volatility'],
            self._policy.default_unknown_metric,
            warnings,
            'SIGNAL_METRIC_VOLATILITY_CLAMPED',
        )
        momentum = _feature_score(
            features,
            _SCORE_FEATURE_ALIASES['momentum'],
            float(observation.strength),
            warnings,
            'SIGNAL_METRIC_MOMENTUM_CLAMPED',
        )
        spread = _spread_score(features, self._policy, warnings)
        freshness = _freshness_score(intake.freshness_status, self._policy)
        confidence = _clamp_probability(float(observation.confidence))
        risk_penalty = RISK_TIER_PENALTIES.get(observation.risk_tier, 1.0)

        market_context = _feature_score(
            features,
            _SCORE_FEATURE_ALIASES['market_context'],
            (liquidity + momentum + freshness + spread) / 4.0,
            warnings,
            'SIGNAL_METRIC_MARKET_CONTEXT_CLAMPED',
        )

        metrics = SignalMetricVector(
            signal_id=observation.signal_id,
            symbol=observation.symbol,
            venue=observation.venue,
            timeframe=observation.timeframe,
            liquidity=liquidity,
            volatility=volatility,
            momentum=momentum,
            spread=spread,
            freshness=freshness,
            confidence=confidence,
            risk_penalty=risk_penalty,
            market_context=market_context,
            explanation_inputs=tuple(observation.explanation_inputs),
            blockers=(),
            warnings=tuple(dict.fromkeys(warnings)),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        status = 'degraded' if warnings or intake.status == 'degraded' else 'metrics_ready'

        return SignalMetricsResult(
            accepted=True,
            status=status,
            metrics=metrics,
            blockers=(),
            warnings=tuple(dict.fromkeys(warnings)),
            authority=SIGNAL_AUTHORITY_NONE,
        )


class Service(SignalMetricsService):
    """Backward-compatible bounded-context service name."""
