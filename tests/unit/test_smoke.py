from __future__ import annotations

from modules.intelligence.application.models import SignalMetricsPolicy
from modules.intelligence.application.service import SignalMetricsService
from modules.intelligence.context.service import MarketContextService
from modules.intelligence.domain.service import Service as SignalMetricsDomainService
from modules.intelligence.explanation.service import ExplanationInputsService, IntelligenceAuditTrailService, IntelligenceDiagnosticsService, RankedOpportunityReadModelService, RecommendationContextContractService, SignalFateService
from modules.operator.application.service import AssistedTradingFoundationService
from modules.intelligence.scoring.models import OpportunityCandidatePolicy, OpportunityScoringPolicy
from modules.intelligence.scoring.service import OpportunityCandidateService, OpportunityScoringService
from modules.signals.application.models import SignalIntakePolicy
from modules.signals.application.service import SignalIntakeService, SignalSourceReadinessService
from modules.signals.domain.models import SignalObservation
from modules.signals.domain.service import Service as SignalDomainService


def test_smoke() -> None:
    assert True


def test_python_runtime_assumptions() -> None:
    import sys

    assert sys.version_info >= (3, 11)


def _signal_observation(**overrides) -> SignalObservation:
    data = dict(
        signal_id='sig-001',
        source_id='market-runtime-candidate',
        source_kind='market_derived',
        signal_kind='market_observation',
        symbol='btcusdt',
        venue='BINANCE_SPOT',
        timeframe='1m',
        observed_at='2026-04-20T10:00:00+00:00',
        received_at='2026-04-20T10:00:12+00:00',
        direction='long_bias',
        confidence=0.64,
        strength=0.52,
        risk_tier='minimal_risk',
        features={'ema_fast': 100.0, 'ema_slow': 98.5, 'spread_bps': 1.2},
        explanation_inputs=('ema_fast_above_slow', 'spread_within_limit'),
    )
    data.update(overrides)
    return SignalObservation(**data)


def test_assisted_trading_foundation_contract_is_read_only_stage_entry() -> None:
    result = AssistedTradingFoundationService().build_foundation_contract()

    read_model = result.to_read_model()
    contract = read_model['contract']

    assert result.accepted is True
    assert result.status == 'foundation_ready'
    assert result.has_execution_authority is False
    assert isinstance(contract, dict)
    assert contract['stage'] == '0.5.x — Assisted Trading'
    assert 'operator_request_preview' in contract['allowed_inputs']
    assert 'order_submit' in contract['forbidden_outputs']
    assert 'confirm_command' in contract['forbidden_outputs']
    assert contract['recommendation'] is None
    assert contract['action_preview'] is None
    assert contract['execution_intent'] is None
    assert contract['order_submit'] is None
    assert contract['ui_command_path'] is None
    assert contract['execution_authority'] == 'none'


def test_recommendation_context_contract_is_read_only_explain_context() -> None:
    result = RecommendationContextContractService().build_read_only_contract()

    read_model = result.to_read_model()
    contract = read_model['contract']

    assert result.accepted is True
    assert result.status == 'contract_ready'
    assert result.has_execution_authority is False
    assert isinstance(contract, dict)
    assert contract['status'] == 'contract_ready'
    assert 'signal_observation_runtime' in contract['allowed_inputs']
    assert 'order_submit' in contract['forbidden_outputs']
    assert contract['recommendation'] is None
    assert contract['action_preview'] is None
    assert contract['order_submit'] is None
    assert contract['ui_command_path'] is None
    assert contract['execution_authority'] == 'none'


def test_signal_intake_accepts_read_only_market_observation() -> None:
    service = SignalIntakeService(policy=SignalIntakePolicy(max_observation_lag_sec=60.0))

    result = service.ingest(_signal_observation())

    assert result.accepted is True
    assert result.status == 'accepted'
    assert result.freshness_status == 'fresh'
    assert result.has_execution_authority is False
    assert result.observation is not None
    assert result.observation.symbol == 'BTCUSDT'
    assert result.observation.venue == 'binance_spot'
    assert result.observation.authority == 'none'
    assert result.normalization is not None
    assert result.normalization.status == 'normalized'
    assert result.normalization.lag_seconds == 12.0
    assert result.to_read_model()['execution_authority'] == 'none'


def test_signal_intake_normalizes_symbol_venue_timeframe_and_tokens() -> None:
    service = SignalIntakeService(policy=SignalIntakePolicy(max_observation_lag_sec=60.0))

    result = service.ingest(
        _signal_observation(
            source_kind='Market-Derived',
            signal_kind='Market Observation',
            symbol='BTC/USDT',
            venue='Binance Spot',
            timeframe='60s',
            direction='Long Bias',
            risk_tier='Minimal Risk',
        )
    )

    assert result.accepted is True
    assert result.observation is not None
    assert result.observation.source_kind == 'market_derived'
    assert result.observation.signal_kind == 'market_observation'
    assert result.observation.symbol == 'BTCUSDT'
    assert result.observation.venue == 'binance_spot'
    assert result.observation.timeframe == '1m'
    assert result.observation.direction == 'long_bias'
    assert result.observation.risk_tier == 'minimal_risk'
    assert result.normalization is not None
    assert set(result.normalization.normalized_fields) >= {
        'source_kind',
        'signal_kind',
        'symbol',
        'venue',
        'timeframe',
        'direction',
        'risk_tier',
    }


def test_signal_intake_degrades_stale_observation_without_rejecting_context() -> None:
    service = SignalIntakeService(policy=SignalIntakePolicy(max_observation_lag_sec=60.0))

    result = service.ingest(_signal_observation(received_at='2026-04-20T10:05:00+00:00'))

    assert result.accepted is True
    assert result.status == 'degraded'
    assert result.freshness_status == 'stale'
    assert result.blockers == ()
    assert 'SIGNAL_OBSERVATION_STALE' in result.warnings
    assert result.normalization is not None
    assert result.normalization.lag_seconds == 300.0
    assert result.to_read_model()['execution_authority'] == 'none'


def test_signal_intake_allows_small_clock_skew_with_warning() -> None:
    service = SignalIntakeService(
        policy=SignalIntakePolicy(max_observation_lag_sec=60.0, max_clock_skew_sec=5.0)
    )

    result = service.ingest(_signal_observation(received_at='2026-04-20T09:59:58+00:00'))

    assert result.accepted is True
    assert result.status == 'degraded'
    assert result.freshness_status == 'fresh'
    assert 'SIGNAL_CLOCK_SKEW_WITHIN_TOLERANCE' in result.warnings
    assert result.normalization is not None
    assert result.normalization.lag_seconds == -2.0


def test_signal_intake_rejects_observation_from_the_future_beyond_clock_skew() -> None:
    service = SignalIntakeService(
        policy=SignalIntakePolicy(max_observation_lag_sec=60.0, max_clock_skew_sec=5.0)
    )

    result = service.ingest(_signal_observation(received_at='2026-04-20T09:59:40+00:00'))

    assert result.accepted is False
    assert result.status == 'rejected'
    assert result.freshness_status == 'invalid'
    assert 'SIGNAL_OBSERVED_AFTER_RECEIVED' in result.blockers
    assert result.to_read_model()['execution_authority'] == 'none'


def test_signal_intake_rejects_attempted_execution_authority() -> None:
    service = SignalIntakeService()

    result = service.ingest(_signal_observation(authority='execution_intent'))

    assert result.accepted is False
    assert result.status == 'rejected'
    assert result.observation is None
    assert 'SIGNAL_AUTHORITY_FORBIDDEN' in result.blockers
    assert result.to_read_model()['execution_authority'] == 'none'


def test_signal_intake_rejects_non_primitive_feature_payloads() -> None:
    service = SignalIntakeService()

    result = service.ingest(_signal_observation(features={'nested': {'value': 1}}))

    assert result.accepted is False
    assert 'SIGNAL_FEATURE_VALUE_UNSUPPORTED' in result.blockers


def test_signal_intake_rejects_reserved_authority_feature_keys() -> None:
    service = SignalIntakeService()

    result = service.ingest(_signal_observation(features={'order_submit': True}))

    assert result.accepted is False
    assert 'SIGNAL_FEATURE_AUTHORITY_KEY_FORBIDDEN' in result.blockers


def test_signal_intake_rejects_unsupported_timeframe() -> None:
    service = SignalIntakeService()

    result = service.ingest(_signal_observation(timeframe='7m'))

    assert result.accepted is False
    assert 'SIGNAL_TIMEFRAME_UNSUPPORTED' in result.blockers


def test_signal_source_readiness_surface_is_partial_when_only_foundations_exist() -> None:
    result = SignalSourceReadinessService().build_source_readiness(
        market_data_ok=True,
        time_sync_ok=True,
        primary_reason='BINANCE_READ_ONLY_RUNTIME_OK',
        primary_symbol='BTCUSDT',
        strategy_id='rocket_2_anchors',
    )

    assert result.status == 'partial'
    assert result.ready_count == 1
    assert result.waiting_count == 3
    assert result.blocked_count == 0
    assert result.research_only_count == 2
    assert result.items[0].source_kind == 'market_derived'
    assert result.items[0].readiness_status == 'ready'
    assert result.has_execution_authority is False
    assert result.to_read_model()['execution_authority'] == 'none'


def test_signal_source_readiness_blocks_market_and_indicator_without_market_truth() -> None:
    result = SignalSourceReadinessService().build_source_readiness(
        market_data_ok=False,
        time_sync_ok=False,
        primary_reason='BINANCE_RUNTIME_UNAVAILABLE',
        primary_symbol='BTCUSDT',
        strategy_id='rocket_2_anchors',
    )

    items = {item.source_kind: item for item in result.items}

    assert result.status == 'degraded'
    assert result.blocked_count == 2
    assert items['market_derived'].readiness_status == 'blocked'
    assert items['market_derived'].primary_reason == 'SIGNAL_SOURCE_MARKET_DATA_NOT_CONFIRMED'
    assert items['indicator_derived'].readiness_status == 'blocked'
    assert items['indicator_derived'].primary_reason == 'SIGNAL_SOURCE_MARKET_DATA_NOT_CONFIRMED'


def test_signal_source_readiness_blocks_market_when_time_sync_is_not_confirmed() -> None:
    result = SignalSourceReadinessService().build_source_readiness(
        market_data_ok=True,
        time_sync_ok=False,
        primary_reason='BINANCE_TIME_SYNC_OFFSET_TOO_LARGE',
        primary_symbol='BTCUSDT',
        strategy_id='rocket_2_anchors',
    )

    items = {item.source_kind: item for item in result.items}

    assert result.status == 'degraded'
    assert items['market_derived'].readiness_status == 'blocked'
    assert items['market_derived'].primary_reason == 'SIGNAL_SOURCE_TIME_SYNC_NOT_CONFIRMED'
    assert items['indicator_derived'].readiness_status == 'blocked'
    assert items['indicator_derived'].primary_reason == 'SIGNAL_SOURCE_TIME_SYNC_NOT_CONFIRMED'


def test_binance_ui_kline_mapper_keeps_chart_payload_read_only() -> None:
    from modules.market.integrations.service import _ui_kline_to_chart_candle

    candle = _ui_kline_to_chart_candle(
        'BTCUSDT',
        '1m',
        [
            1712580000000,
            '84910.00',
            '84942.00',
            '84888.00',
            '84928.00',
            '22.4',
            1712580059999,
            '1900000.0',
            184,
            '10.2',
            '866000.0',
            '0',
        ],
    )

    assert candle['symbol'] == 'BTCUSDT'
    assert candle['interval'] == '1m'
    assert candle['open_price'] == 84910.0
    assert candle['high_price'] == 84942.0
    assert candle['low_price'] == 84888.0
    assert candle['close_price'] == 84928.0
    assert candle['volume'] == 22.4
    assert candle['quote_volume'] == 1900000.0
    assert candle['trade_count'] == 184
    assert candle['source'] == 'binance_rest_ui_klines'


def test_market_context_layer_is_ready_when_runtime_market_truth_is_confirmed() -> None:
    result = MarketContextService().build_from_runtime(
        primary_market={
            'symbol': 'BTCUSDT',
            'status': 'TRADING',
            'last_price': 64000.0,
            'bid_price': 63999.0,
            'ask_price': 64001.0,
            'price_change_percent': 2.5,
            'quote_volume': 125_000_000.0,
            'updated_at': '2026-04-24T12:00:00Z',
        },
        market_data_ok=True,
        time_sync_ok=True,
        primary_reason='BINANCE_READ_ONLY_RUNTIME_OK',
        primary_symbol='BTCUSDT',
    )

    assert result.status == 'ready'
    assert result.context is not None
    assert result.context.regime == 'TREND_UP'
    assert result.context.liquidity_band == 'high'
    assert result.context.volatility_band == 'medium'
    assert result.context.has_execution_authority is False
    assert result.to_read_model()['execution_authority'] == 'none'


def test_market_context_layer_is_degraded_when_time_sync_is_not_confirmed() -> None:
    result = MarketContextService().build_from_runtime(
        primary_market={
            'symbol': 'BTCUSDT',
            'status': 'TRADING',
            'last_price': 64000.0,
            'bid_price': 63999.0,
            'ask_price': 64001.0,
            'price_change_percent': -6.2,
            'quote_volume': 18_000_000.0,
            'updated_at': '2026-04-24T12:00:00Z',
        },
        market_data_ok=True,
        time_sync_ok=False,
        primary_reason='BINANCE_TIME_SYNC_OFFSET_TOO_LARGE',
        primary_symbol='BTCUSDT',
    )

    assert result.status == 'degraded'
    assert result.context is not None
    assert result.context.regime == 'IMPULSE_DOWN'
    assert 'MARKET_CONTEXT_TIME_SYNC_NOT_CONFIRMED' in result.warnings


def test_market_context_layer_is_blocked_without_primary_market_truth() -> None:
    result = MarketContextService().build_from_runtime(
        primary_market=None,
        market_data_ok=False,
        time_sync_ok=False,
        primary_reason='BINANCE_MARKET_DATA_UNAVAILABLE',
        primary_symbol='BTCUSDT',
    )

    assert result.status == 'blocked'
    assert result.context is None
    assert result.blockers == ('MARKET_CONTEXT_PRIMARY_MARKET_UNAVAILABLE',)


def test_signal_metrics_layer_derives_shared_read_only_vector() -> None:
    intake = SignalIntakeService(policy=SignalIntakePolicy(max_observation_lag_sec=60.0)).ingest(
        _signal_observation(
            features={
                'liquidity_score': 0.82,
                'volatility_score': 0.28,
                'momentum_score': 0.74,
                'spread_bps': 1.2,
                'market_context_score': 0.69,
            }
        )
    )

    result = SignalMetricsService().derive_from_intake(intake)

    assert result.accepted is True
    assert result.status == 'metrics_ready'
    assert result.metrics is not None
    assert result.metrics.signal_id == 'sig-001'
    assert result.metrics.symbol == 'BTCUSDT'
    assert result.metrics.liquidity == 0.82
    assert result.metrics.volatility == 0.28
    assert result.metrics.momentum == 0.74
    assert result.metrics.spread == 0.88
    assert result.metrics.freshness == 1.0
    assert result.metrics.confidence == 0.64
    assert result.metrics.risk_penalty == 0.0
    assert result.metrics.market_context == 0.69
    assert result.to_read_model()['execution_authority'] == 'none'
    assert result.metrics.to_read_model()['execution_authority'] == 'none'


def test_signal_metrics_layer_degrades_stale_signals_without_scoring() -> None:
    intake = SignalIntakeService(policy=SignalIntakePolicy(max_observation_lag_sec=60.0)).ingest(
        _signal_observation(received_at='2026-04-20T10:05:00+00:00')
    )

    result = SignalMetricsService(
        policy=SignalMetricsPolicy(stale_freshness_metric=0.25)
    ).derive_from_intake(intake)

    assert result.accepted is True
    assert result.status == 'degraded'
    assert result.metrics is not None
    assert result.metrics.freshness == 0.25
    assert 'SIGNAL_OBSERVATION_STALE' in result.warnings
    assert result.metrics.to_read_model()['metrics']['freshness'] == 0.25
    assert 'score' not in result.metrics.to_read_model()
    assert 'rank' not in result.metrics.to_read_model()


def test_signal_metrics_layer_rejects_invalid_or_rejected_intake() -> None:
    intake = SignalIntakeService().ingest(_signal_observation(authority='execution_intent'))

    result = SignalMetricsService().derive_from_intake(intake)

    assert result.accepted is False
    assert result.status == 'rejected'
    assert result.metrics is None
    assert 'SIGNAL_METRICS_INTAKE_NOT_ACCEPTED' in result.blockers
    assert result.to_read_model()['execution_authority'] == 'none'


def test_signal_metrics_layer_rejects_reserved_authority_metric_keys() -> None:
    intake = SignalIntakeService().ingest(
        _signal_observation(features={'score': 0.9, 'liquidity_score': 0.7})
    )

    result = SignalMetricsService().derive_from_intake(intake)

    assert result.accepted is False
    assert 'SIGNAL_METRIC_AUTHORITY_KEY_FORBIDDEN' in result.blockers
    assert result.to_read_model()['execution_authority'] == 'none'


def test_opportunity_scoring_derives_deterministic_read_only_score() -> None:
    intake = SignalIntakeService(policy=SignalIntakePolicy(max_observation_lag_sec=60.0)).ingest(
        _signal_observation(
            features={
                'liquidity_score': 0.82,
                'volatility_score': 0.28,
                'momentum_score': 0.74,
                'spread_bps': 1.2,
                'market_context_score': 0.69,
            }
        )
    )
    metrics = SignalMetricsService().derive_from_intake(intake)

    score = OpportunityScoringService().score_from_metrics(metrics)

    assert score.score == 78.2
    assert score.rank_bucket == 'priority'
    assert score.has_execution_authority is False
    assert score.contributions['risk_penalty'] == -0.0
    read_model = score.to_read_model()
    assert read_model['execution_authority'] == 'none'
    assert read_model['recommendation'] is None
    assert read_model['opportunity_candidate'] is None


def test_opportunity_scoring_degrades_stale_metrics_into_watch_bucket() -> None:
    intake = SignalIntakeService(policy=SignalIntakePolicy(max_observation_lag_sec=60.0)).ingest(
        _signal_observation(received_at='2026-04-20T10:05:00+00:00')
    )
    metrics = SignalMetricsService(
        policy=SignalMetricsPolicy(stale_freshness_metric=0.25)
    ).derive_from_intake(intake)

    score = OpportunityScoringService().score_from_metrics(metrics)

    assert score.score == 53.575
    assert score.rank_bucket == 'watch'
    assert 'SIGNAL_OBSERVATION_STALE' in score.warnings
    assert score.to_read_model()['execution_authority'] == 'none'


def test_opportunity_scoring_applies_risk_penalty_without_blocking_context() -> None:
    intake = SignalIntakeService().ingest(
        _signal_observation(
            risk_tier='risky',
            features={
                'liquidity_score': 0.8,
                'volatility_score': 0.5,
                'momentum_score': 0.7,
                'spread_score': 0.8,
                'market_context_score': 0.7,
            },
        )
    )
    metrics = SignalMetricsService().derive_from_intake(intake)

    score = OpportunityScoringService().score_from_metrics(metrics)

    assert score.score == 64.6
    assert score.rank_bucket == 'review'
    assert score.contributions['risk_penalty'] == -12.5
    assert 'OPPORTUNITY_SCORING_HIGH_RISK_PENALTY' in score.warnings


def test_opportunity_scoring_rejects_missing_or_rejected_metrics() -> None:
    intake = SignalIntakeService().ingest(_signal_observation(authority='execution_intent'))
    metrics = SignalMetricsService().derive_from_intake(intake)

    score = OpportunityScoringService().score_from_metrics(metrics)

    assert score.score == 0.0
    assert score.rank_bucket == 'ignore'
    assert 'OPPORTUNITY_SCORING_METRICS_NOT_ACCEPTED' in score.blockers
    assert score.to_read_model()['execution_authority'] == 'none'


def test_opportunity_scoring_policy_thresholds_are_deterministic() -> None:
    intake = SignalIntakeService().ingest(_signal_observation())
    metrics = SignalMetricsService().derive_from_intake(intake)

    score = OpportunityScoringService(
        policy=OpportunityScoringPolicy(priority_threshold=95.0, review_threshold=72.0)
    ).score_from_metrics(metrics)

    assert score.rank_bucket == 'watch'
    assert score.to_read_model()['recommendation'] is None


def test_opportunity_candidate_model_creates_read_only_visible_candidate() -> None:
    intake = SignalIntakeService(policy=SignalIntakePolicy(max_observation_lag_sec=60.0)).ingest(
        _signal_observation(
            features={
                'liquidity_score': 0.82,
                'volatility_score': 0.28,
                'momentum_score': 0.74,
                'spread_bps': 1.2,
                'market_context_score': 0.69,
            }
        )
    )
    metrics = SignalMetricsService().derive_from_intake(intake)
    score = OpportunityScoringService().score_from_metrics(metrics)

    result = OpportunityCandidateService().candidate_from_score(score)

    assert result.accepted is True
    assert result.status == 'candidate_ready'
    assert result.candidate is not None
    assert result.candidate.candidate_id == 'candidate:sig-001:BTCUSDT:binance_spot:1m'
    assert result.candidate.candidate_state == 'priority_candidate'
    assert result.candidate.visibility == 'visible'
    assert result.candidate.score == 78.2
    assert result.candidate.has_execution_authority is False
    read_model = result.to_read_model()
    assert read_model['execution_authority'] == 'none'
    assert read_model['recommendation'] is None
    assert read_model['order_submit'] is None
    assert result.candidate.to_read_model()['ui_command_path'] is None


def test_opportunity_candidate_model_suppresses_ignore_bucket_without_blocking() -> None:
    intake = SignalIntakeService().ingest(_signal_observation(confidence=0.1, strength=0.1))
    metrics = SignalMetricsService(
        policy=SignalMetricsPolicy(default_unknown_metric=0.1, stale_freshness_metric=0.1)
    ).derive_from_intake(intake)
    score = OpportunityScoringService(
        policy=OpportunityScoringPolicy(watch_threshold=70.0, review_threshold=80.0, priority_threshold=90.0)
    ).score_from_metrics(metrics)

    result = OpportunityCandidateService().candidate_from_score(score)

    assert score.rank_bucket == 'ignore'
    assert result.accepted is False
    assert result.status == 'suppressed'
    assert result.candidate is None
    assert result.blockers == ()
    assert 'OPPORTUNITY_CANDIDATE_SUPPRESSED' in result.warnings
    assert result.to_read_model()['execution_authority'] == 'none'


def test_opportunity_candidate_model_blocks_rejected_score() -> None:
    intake = SignalIntakeService().ingest(_signal_observation(authority='execution_intent'))
    metrics = SignalMetricsService().derive_from_intake(intake)
    score = OpportunityScoringService().score_from_metrics(metrics)

    result = OpportunityCandidateService().candidate_from_score(score)

    assert result.accepted is False
    assert result.status == 'blocked'
    assert result.candidate is None
    assert 'OPPORTUNITY_SCORING_METRICS_NOT_ACCEPTED' in result.blockers
    assert result.to_read_model()['recommendation'] is None


def test_opportunity_candidate_model_policy_can_raise_visibility_threshold() -> None:
    intake = SignalIntakeService().ingest(_signal_observation())
    metrics = SignalMetricsService().derive_from_intake(intake)
    score = OpportunityScoringService().score_from_metrics(metrics)

    result = OpportunityCandidateService(
        policy=OpportunityCandidatePolicy(minimum_visible_score=95.0)
    ).candidate_from_score(score)

    assert result.accepted is False
    assert result.status == 'suppressed'
    assert result.candidate is None
    assert result.to_read_model()['ui_command_path'] is None


def _visible_candidate_pipeline():
    intake = SignalIntakeService(policy=SignalIntakePolicy(max_observation_lag_sec=60.0)).ingest(
        _signal_observation(
            features={
                'liquidity_score': 0.82,
                'volatility_score': 0.28,
                'momentum_score': 0.74,
                'spread_bps': 1.2,
                'market_context_score': 0.69,
            }
        )
    )
    metrics = SignalMetricsService().derive_from_intake(intake)
    score = OpportunityScoringService().score_from_metrics(metrics)
    candidate = OpportunityCandidateService().candidate_from_score(score)
    return intake, metrics, score, candidate


def test_signal_fate_model_traces_visible_candidate_chain() -> None:
    intake, metrics, score, candidate = _visible_candidate_pipeline()

    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)

    assert trace.final_state == 'candidate_visible'
    assert trace.signal_id == 'sig-001'
    assert trace.symbol == 'BTCUSDT'
    assert tuple(step.stage for step in trace.steps) == (
        'observed',
        'normalized',
        'metrics_ready',
        'scored',
        'candidate',
    )
    assert trace.steps[-1].status == 'candidate_ready'
    assert trace.steps[-1].accepted is True
    assert trace.has_execution_authority is False
    read_model = trace.to_read_model()
    assert read_model['execution_authority'] == 'none'
    assert read_model['recommendation'] is None
    assert read_model['order_submit'] is None
    assert read_model['ui_command_path'] is None


def test_signal_fate_model_traces_suppressed_candidate_without_blockers() -> None:
    intake = SignalIntakeService().ingest(_signal_observation(confidence=0.1, strength=0.1))
    metrics = SignalMetricsService(
        policy=SignalMetricsPolicy(default_unknown_metric=0.1, stale_freshness_metric=0.1)
    ).derive_from_intake(intake)
    score = OpportunityScoringService(
        policy=OpportunityScoringPolicy(watch_threshold=70.0, review_threshold=80.0, priority_threshold=90.0)
    ).score_from_metrics(metrics)
    candidate = OpportunityCandidateService().candidate_from_score(score)

    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)

    assert trace.final_state == 'candidate_suppressed'
    assert trace.steps[-1].status == 'suppressed'
    assert trace.steps[-1].accepted is False
    assert trace.blockers == ()
    assert 'OPPORTUNITY_CANDIDATE_SUPPRESSED' in trace.warnings
    assert trace.to_read_model()['execution_authority'] == 'none'


def test_signal_fate_model_traces_blocked_candidate_with_reasons() -> None:
    intake = SignalIntakeService().ingest(_signal_observation(authority='execution_intent'))
    metrics = SignalMetricsService().derive_from_intake(intake)
    score = OpportunityScoringService().score_from_metrics(metrics)
    candidate = OpportunityCandidateService().candidate_from_score(score)

    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)

    assert trace.final_state == 'candidate_blocked'
    assert trace.steps[0].status == 'rejected'
    assert trace.steps[-1].status == 'blocked'
    assert 'SIGNAL_AUTHORITY_FORBIDDEN' in trace.blockers
    assert 'OPPORTUNITY_SCORING_METRICS_NOT_ACCEPTED' in trace.blockers
    assert trace.to_read_model()['recommendation'] is None


def test_signal_fate_model_preserves_normalization_evidence() -> None:
    intake = SignalIntakeService().ingest(
        _signal_observation(symbol='BTC/USDT', venue='Binance Spot', timeframe='60s')
    )
    metrics = SignalMetricsService().derive_from_intake(intake)
    score = OpportunityScoringService().score_from_metrics(metrics)
    candidate = OpportunityCandidateService().candidate_from_score(score)

    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)

    normalized_step = trace.steps[1]
    assert normalized_step.stage == 'normalized'
    assert normalized_step.details['freshness_status'] == 'fresh'
    assert set(normalized_step.details['normalized_fields']) >= {'symbol', 'venue', 'timeframe'}
    assert trace.to_read_model()['steps'][1]['execution_authority'] == 'none'


def test_explanation_inputs_model_builds_read_only_fact_packet() -> None:
    intake, metrics, score, candidate = _visible_candidate_pipeline()
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)

    result = ExplanationInputsService().build_from_fate(trace)

    assert result.accepted is True
    assert result.status == 'explanation_ready'
    assert result.explanation is not None
    assert result.explanation.signal_id == 'sig-001'
    assert result.explanation.primary_reason_code == 'CANDIDATE_VISIBLE'
    assert result.explanation.has_execution_authority is False
    fact_kinds = {fact.kind for fact in result.explanation.facts}
    assert {'identity', 'final_state', 'stage', 'score', 'candidate'} <= fact_kinds
    read_model = result.to_read_model()
    assert read_model['execution_authority'] == 'none'
    assert read_model['recommendation'] is None
    assert read_model['action_preview'] is None
    assert read_model['order_submit'] is None
    assert read_model['ui_command_path'] is None


def test_explanation_inputs_model_explains_blocked_signal_reasons() -> None:
    intake = SignalIntakeService().ingest(_signal_observation(authority='execution_intent'))
    metrics = SignalMetricsService().derive_from_intake(intake)
    score = OpportunityScoringService().score_from_metrics(metrics)
    candidate = OpportunityCandidateService().candidate_from_score(score)
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)

    result = ExplanationInputsService().build_from_fate(trace)

    assert result.accepted is True
    assert result.explanation is not None
    assert result.explanation.final_state == 'candidate_blocked'
    assert result.explanation.primary_reason_code == 'SIGNAL_AUTHORITY_FORBIDDEN'
    assert 'SIGNAL_AUTHORITY_FORBIDDEN' in result.explanation.blockers
    blocker_facts = [fact for fact in result.explanation.facts if fact.kind == 'blocker']
    assert blocker_facts
    assert any('SIGNAL_AUTHORITY_FORBIDDEN' in fact.blockers for fact in blocker_facts)
    assert result.explanation.to_read_model()['recommendation'] is None


def test_explanation_inputs_model_preserves_score_and_candidate_evidence() -> None:
    intake, metrics, score, candidate = _visible_candidate_pipeline()
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)

    result = ExplanationInputsService().build_from_fate(trace)

    assert result.explanation is not None
    score_fact = next(fact for fact in result.explanation.facts if fact.kind == 'score')
    candidate_fact = next(fact for fact in result.explanation.facts if fact.kind == 'candidate')
    assert score_fact.evidence['score'] == 78.2
    assert score_fact.evidence['rank_bucket'] == 'priority'
    assert 'risk_penalty' in score_fact.evidence['contribution_keys']
    assert candidate_fact.evidence['candidate_state'] == 'priority_candidate'
    assert candidate_fact.evidence['visibility'] == 'visible'
    assert score_fact.to_read_model()['execution_authority'] == 'none'


def test_explanation_inputs_model_preserves_suppression_warning_without_action_surface() -> None:
    intake = SignalIntakeService().ingest(_signal_observation(confidence=0.1, strength=0.1))
    metrics = SignalMetricsService(
        policy=SignalMetricsPolicy(default_unknown_metric=0.1, stale_freshness_metric=0.1)
    ).derive_from_intake(intake)
    score = OpportunityScoringService(
        policy=OpportunityScoringPolicy(watch_threshold=70.0, review_threshold=80.0, priority_threshold=90.0)
    ).score_from_metrics(metrics)
    candidate = OpportunityCandidateService().candidate_from_score(score)
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)

    result = ExplanationInputsService().build_from_fate(trace)

    assert result.accepted is True
    assert result.explanation is not None
    assert result.explanation.final_state == 'candidate_suppressed'
    assert 'OPPORTUNITY_CANDIDATE_SUPPRESSED' in result.explanation.warnings
    warning_facts = [fact for fact in result.explanation.facts if fact.kind == 'warning']
    assert warning_facts
    assert result.to_read_model()['ui_command_path'] is None


def test_intelligence_audit_trail_builds_read_only_records_from_explanation() -> None:
    intake, metrics, score, candidate = _visible_candidate_pipeline()
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)
    explanation = ExplanationInputsService().build_from_fate(trace)

    result = IntelligenceAuditTrailService().build_from_explanation(trace, explanation)

    assert result.accepted is True
    assert result.status == 'audit_ready'
    assert result.audit_trail is not None
    assert result.audit_trail.signal_id == 'sig-001'
    assert result.audit_trail.final_state == 'candidate_visible'
    assert result.audit_trail.primary_reason_code == 'CANDIDATE_VISIBLE'
    record_kinds = {record.record_kind for record in result.audit_trail.records}
    assert {'fate_trace', 'explanation_inputs', 'authority_boundary'} <= record_kinds
    read_model = result.to_read_model()
    assert read_model['execution_authority'] == 'none'
    assert read_model['recommendation'] is None
    assert read_model['action_preview'] is None
    assert read_model['order_submit'] is None
    assert read_model['ui_command_path'] is None


def test_intelligence_audit_trail_preserves_blocked_reasons_and_stages() -> None:
    intake = SignalIntakeService().ingest(_signal_observation(authority='execution_intent'))
    metrics = SignalMetricsService().derive_from_intake(intake)
    score = OpportunityScoringService().score_from_metrics(metrics)
    candidate = OpportunityCandidateService().candidate_from_score(score)
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)
    explanation = ExplanationInputsService().build_from_fate(trace)

    result = IntelligenceAuditTrailService().build_from_explanation(trace, explanation)

    assert result.accepted is False
    assert result.status == 'blocked'
    assert result.audit_trail is None
    assert 'SIGNAL_AUTHORITY_FORBIDDEN' in result.blockers
    assert 'OPPORTUNITY_SCORING_METRICS_NOT_ACCEPTED' in result.blockers
    assert result.to_read_model()['recommendation'] is None


def test_intelligence_audit_trail_preserves_suppression_warning() -> None:
    intake = SignalIntakeService().ingest(_signal_observation(confidence=0.1, strength=0.1))
    metrics = SignalMetricsService(
        policy=SignalMetricsPolicy(default_unknown_metric=0.1, stale_freshness_metric=0.1)
    ).derive_from_intake(intake)
    score = OpportunityScoringService(
        policy=OpportunityScoringPolicy(watch_threshold=70.0, review_threshold=80.0, priority_threshold=90.0)
    ).score_from_metrics(metrics)
    candidate = OpportunityCandidateService().candidate_from_score(score)
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)
    explanation = ExplanationInputsService().build_from_fate(trace)

    result = IntelligenceAuditTrailService().build_from_explanation(trace, explanation)

    assert result.accepted is True
    assert result.audit_trail is not None
    assert result.audit_trail.final_state == 'candidate_suppressed'
    assert 'OPPORTUNITY_CANDIDATE_SUPPRESSED' in result.audit_trail.warnings
    assert result.audit_trail.to_read_model()['ui_command_path'] is None


def test_intelligence_audit_trail_authority_boundary_record_is_explicit() -> None:
    intake, metrics, score, candidate = _visible_candidate_pipeline()
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)
    explanation = ExplanationInputsService().build_from_fate(trace)

    result = IntelligenceAuditTrailService().build_from_explanation(trace, explanation)

    assert result.audit_trail is not None
    boundary_records = [
        record for record in result.audit_trail.records if record.record_kind == 'authority_boundary'
    ]
    assert len(boundary_records) == 1
    boundary = boundary_records[0]
    assert boundary.status == 'read_only'
    assert boundary.output_summary['authority'] == 'none'
    assert boundary.output_summary['execution_authority'] == 'none'
    assert boundary.output_summary['recommendation'] is None
    assert boundary.to_read_model()['order_submit'] is None


def _visible_ranked_entry():
    intake, metrics, score, candidate = _visible_candidate_pipeline()
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)
    explanation = ExplanationInputsService().build_from_fate(trace)
    audit = IntelligenceAuditTrailService().build_from_explanation(trace, explanation)
    return candidate, trace, explanation, audit


def _suppressed_ranked_entry():
    intake = SignalIntakeService().ingest(_signal_observation(confidence=0.1, strength=0.1))
    metrics = SignalMetricsService(
        policy=SignalMetricsPolicy(default_unknown_metric=0.1, stale_freshness_metric=0.1)
    ).derive_from_intake(intake)
    score = OpportunityScoringService(
        policy=OpportunityScoringPolicy(watch_threshold=70.0, review_threshold=80.0, priority_threshold=90.0)
    ).score_from_metrics(metrics)
    candidate = OpportunityCandidateService().candidate_from_score(score)
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)
    explanation = ExplanationInputsService().build_from_fate(trace)
    audit = IntelligenceAuditTrailService().build_from_explanation(trace, explanation)
    return candidate, trace, explanation, audit


def _blocked_ranked_entry():
    intake = SignalIntakeService().ingest(_signal_observation(authority='execution_intent'))
    metrics = SignalMetricsService().derive_from_intake(intake)
    score = OpportunityScoringService().score_from_metrics(metrics)
    candidate = OpportunityCandidateService().candidate_from_score(score)
    trace = SignalFateService().trace_from_pipeline(intake, metrics, score, candidate)
    explanation = ExplanationInputsService().build_from_fate(trace)
    audit = IntelligenceAuditTrailService().build_from_explanation(trace, explanation)
    return candidate, trace, explanation, audit


def test_ranked_opportunity_read_model_sorts_visible_candidates_first() -> None:
    result = RankedOpportunityReadModelService().build_from_entries(
        (
            _suppressed_ranked_entry(),
            _visible_ranked_entry(),
        )
    )

    assert result.accepted is True
    assert result.status == 'ranked_read_model_ready'
    assert result.read_model is not None
    assert result.read_model.items[0].section == 'priority'
    assert result.read_model.items[0].score == 78.2
    assert result.read_model.items[0].primary_reason_code == 'CANDIDATE_VISIBLE'
    assert result.read_model.section_counts['priority'] == 1
    assert result.read_model.section_counts['suppressed'] == 1
    read_model = result.to_read_model()
    assert read_model['execution_authority'] == 'none'
    assert read_model['recommendation'] is None
    assert read_model['action_preview'] is None
    assert read_model['order_submit'] is None
    assert read_model['ui_command_path'] is None


def test_ranked_opportunity_read_model_keeps_suppressed_and_blocked_items_visible_as_status() -> None:
    result = RankedOpportunityReadModelService().build_from_entries(
        (
            _suppressed_ranked_entry(),
            _blocked_ranked_entry(),
        )
    )

    assert result.accepted is True
    assert result.read_model is not None
    sections = tuple(item.section for item in result.read_model.items)
    assert sections == ('suppressed', 'blocked')
    assert result.read_model.items[0].final_state == 'candidate_suppressed'
    assert result.read_model.items[1].final_state == 'candidate_blocked'
    assert 'OPPORTUNITY_CANDIDATE_SUPPRESSED' in result.read_model.items[0].warnings
    assert 'SIGNAL_AUTHORITY_FORBIDDEN' in result.read_model.items[1].blockers
    assert result.read_model.to_read_model()['execution_authority'] == 'none'


def test_ranked_opportunity_read_model_carries_audit_and_explanation_counts() -> None:
    result = RankedOpportunityReadModelService().build_from_entries((_visible_ranked_entry(),))

    assert result.read_model is not None
    item = result.read_model.items[0]
    assert item.audit_record_count >= 3
    assert item.explanation_fact_count >= 5
    assert item.candidate_id == 'candidate:sig-001:BTCUSDT:binance_spot:1m'
    assert item.to_read_model()['recommendation'] is None


def test_ranked_opportunity_read_model_handles_empty_input_without_action_surface() -> None:
    result = RankedOpportunityReadModelService().build_from_entries(())

    assert result.accepted is True
    assert result.read_model is not None
    assert result.read_model.items == ()
    assert result.read_model.section_counts['priority'] == 0
    assert result.read_model.to_read_model()['order_submit'] is None


def test_intelligence_diagnostics_summarizes_ranked_opportunity_health() -> None:
    ranked = RankedOpportunityReadModelService().build_from_entries(
        (
            _visible_ranked_entry(),
            _suppressed_ranked_entry(),
        )
    )

    result = IntelligenceDiagnosticsService().build_from_ranked_model(ranked)

    assert result.accepted is True
    assert result.status == 'diagnostics_ready'
    assert result.diagnostics is not None
    assert result.diagnostics.health_status == 'yellow'
    assert result.diagnostics.total_items == 2
    assert result.diagnostics.section_counts['priority'] == 1
    assert result.diagnostics.section_counts['suppressed'] == 1
    assert result.diagnostics.visible_count == 1
    assert result.diagnostics.suppressed_count == 1
    assert result.diagnostics.audit_record_total >= 3
    assert result.diagnostics.explanation_fact_total >= 5
    read_model = result.to_read_model()
    assert read_model['execution_authority'] == 'none'
    assert read_model['recommendation'] is None
    assert read_model['action_preview'] is None
    assert read_model['order_submit'] is None
    assert read_model['ui_command_path'] is None


def test_intelligence_diagnostics_reports_blocked_health_and_top_blockers() -> None:
    ranked = RankedOpportunityReadModelService().build_from_entries((_blocked_ranked_entry(),))

    result = IntelligenceDiagnosticsService().build_from_ranked_model(ranked)

    assert result.accepted is True
    assert result.diagnostics is not None
    assert result.diagnostics.health_status == 'red'
    assert result.diagnostics.blocked_count == 1
    blocker_codes = {reason.code for reason in result.diagnostics.top_blockers}
    assert 'SIGNAL_AUTHORITY_FORBIDDEN' in blocker_codes
    assert result.diagnostics.to_read_model()['execution_authority'] == 'none'


def test_intelligence_diagnostics_handles_empty_ranked_model_as_green() -> None:
    ranked = RankedOpportunityReadModelService().build_from_entries(())

    result = IntelligenceDiagnosticsService().build_from_ranked_model(ranked)

    assert result.accepted is True
    assert result.diagnostics is not None
    assert result.diagnostics.health_status == 'green'
    assert result.diagnostics.total_items == 0
    assert result.diagnostics.section_counts['priority'] == 0
    assert result.diagnostics.to_read_model()['order_submit'] is None


def test_intelligence_diagnostics_rejects_blocked_ranked_model() -> None:
    ranked = RankedOpportunityReadModelService().build_from_entries((_blocked_ranked_entry(),))
    blocked_ranked = type(ranked)(
        accepted=False,
        status='blocked',
        read_model=None,
        blockers=('RANKED_OPPORTUNITY_TEST_BLOCKER',),
        warnings=ranked.warnings,
    )

    result = IntelligenceDiagnosticsService().build_from_ranked_model(blocked_ranked)

    assert result.accepted is False
    assert result.status == 'blocked'
    assert result.diagnostics is None
    assert 'RANKED_OPPORTUNITY_TEST_BLOCKER' in result.blockers
    assert result.to_read_model()['recommendation'] is None


def test_signal_metrics_domain_service_keeps_authority_boundary_explicit() -> None:
    intake = SignalIntakeService().ingest(_signal_observation())
    result = SignalMetricsService().derive_from_intake(intake)
    assert result.metrics is not None

    SignalMetricsDomainService().assert_no_execution_authority(result.metrics)


def test_signal_domain_service_rejects_execution_authority() -> None:
    service = SignalDomainService()

    service.assert_no_execution_authority(_signal_observation())


def test_signal_observation_runtime_surface_is_skeleton_only() -> None:
    from modules.signals.application.service import SignalObservationRuntimeService

    result = SignalObservationRuntimeService().build_runtime_skeleton()

    assert result.status == 'skeleton_only'
    assert result.mode == 'skeleton_only'
    assert len(result.items) == 4
    assert result.items[0].observation_class == 'market_observation'
    assert result.items[-1].primary_reason == 'EXTERNAL_INTELLIGENCE_SKELETON_ONLY'
    assert result.to_read_model()['current_intake'] is None


def test_signal_observation_runtime_binds_primary_market_to_intake() -> None:
    from modules.signals.application.service import SignalObservationRuntimeService

    result = SignalObservationRuntimeService().build_market_observation_intake(
        primary_market={
            'symbol': 'BTCUSDT',
            'last_price': 64500.0,
            'bid_price': 64499.5,
            'ask_price': 64500.5,
            'price_change_percent': 1.25,
            'quote_volume': 123456789.0,
            'updated_at': '2026-04-27T08:00:00Z',
        },
        market_data_ok=True,
        time_sync_ok=True,
        primary_reason='PRIMARY_MARKET_RUNTIME_CONFIRMED',
        primary_symbol='BTCUSDT',
        received_at='2026-04-27T08:00:01Z',
    )

    read_model = result.to_read_model()
    intake = read_model['current_intake']

    assert result.status == 'intake_ready'
    assert result.mode == 'bounded_market_intake'
    assert result.accepted_count == 1
    assert result.rejected_count == 0
    assert result.has_execution_authority is False
    assert read_model['recommendation'] is None
    assert read_model['action_preview'] is None
    assert read_model['order_submit'] is None
    assert read_model['ui_command_path'] is None
    assert isinstance(intake, dict)
    assert intake['accepted'] is True
    assert intake['signal']['symbol'] == 'BTCUSDT'
    assert intake['signal']['direction'] == 'watch'
    assert intake['signal']['features']['spread_bps'] > 0
    assert intake['execution_authority'] == 'none'


def test_signal_observation_runtime_waits_without_market_truth() -> None:
    from modules.signals.application.service import SignalObservationRuntimeService

    result = SignalObservationRuntimeService().build_market_observation_intake(
        primary_market=None,
        market_data_ok=False,
        time_sync_ok=False,
        primary_reason='BINANCE_MARKET_DATA_UNAVAILABLE',
        primary_symbol='BTCUSDT',
    )

    assert result.status == 'waiting_for_market_truth'
    assert result.mode == 'bounded_market_intake'
    assert result.accepted_count == 0
    assert result.rejected_count == 0
    assert result.current_intake is None
    assert 'BINANCE_MARKET_DATA_UNAVAILABLE' in result.blockers


def test_signal_source_readiness_includes_external_intelligence_waiting_item() -> None:
    result = SignalSourceReadinessService().build_source_readiness(
        market_data_ok=True,
        time_sync_ok=True,
        primary_reason='PRIMARY_MARKET_RUNTIME_CONFIRMED',
        primary_symbol='BTCUSDT',
    )

    items = {item.source_kind: item for item in result.items}

    assert items['external_intelligence'].readiness_status == 'waiting'
    assert items['external_intelligence'].primary_reason == 'EXTERNAL_INTELLIGENCE_SKELETON_ONLY'


def test_external_intelligence_contour_service_is_read_only_foundation() -> None:
    from modules.external_intelligence.application.service import ExternalIntelligenceContourService

    result = ExternalIntelligenceContourService().build_contour()

    assert result.status == 'skeleton_only'
    assert result.primary_reason == 'EXTERNAL_INTELLIGENCE_SKELETON_ONLY'
    assert result.enabled is False
    assert len(result.descriptors) >= 4


def test_venue_registry_service_keeps_only_binance_operational_now() -> None:
    from modules.venues.application.service import VenueRegistryService

    result = VenueRegistryService().build_registry()
    items = {item.venue_id: item for item in result.items}

    assert result.status == 'foundation_only'
    assert items['binance'].readiness == 'operational_now'
    assert items['bybit'].future_only is True
    assert items['polymarket'].execution_class == 'external_intelligence_only'


def test_runtime_surface_backfill_keeps_foundation_surfaces_present() -> None:
    from platform.runtime.intelligence_surfaces import ensure_foundation_intelligence_runtime_surfaces

    payload: dict = {}

    result = ensure_foundation_intelligence_runtime_surfaces(payload)

    assert result['signal_observation_runtime']['read_model']['total_classes'] == 4
    assert result['external_intelligence_contour']['read_model']['total_sources'] == 4
    assert result['venue_registry']['read_model']['total_venues'] == 7