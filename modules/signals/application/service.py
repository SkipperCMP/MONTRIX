"""Read-only signal intake service."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping

from modules.signals.application.models import (
    SignalIntakePolicy,
    SignalIntakeResult,
    SignalNormalizationResult,
    SignalObservationRuntimeItem,
    SignalObservationRuntimeResult,
    SignalSourceReadinessItem,
    SignalSourceReadinessResult,
)
from modules.signals.domain.models import (
    SIGNAL_AUTHORITY_NONE,
    SIGNAL_DIRECTIONS,
    SIGNAL_FRESHNESS_STATUSES,
    SIGNAL_KINDS,
    SIGNAL_RISK_TIERS,
    SIGNAL_SOURCE_KINDS,
    SignalObservation,
)


_REQUIRED_TEXT_FIELDS: tuple[str, ...] = (
    'signal_id',
    'source_id',
    'source_kind',
    'signal_kind',
    'symbol',
    'venue',
    'timeframe',
    'observed_at',
    'received_at',
)

_TIMEFRAME_ALIASES: dict[str, str] = {
    'tick': 'tick',
    '1t': 'tick',
    '60s': '1m',
    '1min': '1m',
    '1minute': '1m',
    '1m': '1m',
    '5min': '5m',
    '5minute': '5m',
    '5m': '5m',
    '15min': '15m',
    '15minute': '15m',
    '15m': '15m',
    '1hour': '1h',
    '60min': '1h',
    '1h': '1h',
    '3hour': '3h',
    '180min': '3h',
    '3h': '3h',
    '1day': '1d',
    '24h': '1d',
    '1d': '1d',
}


_RESERVED_SIGNAL_READ_MODEL_KEYS: tuple[str, ...] = (
    'order_submit',
    'execution_intent',
    'strategy_auto_enable',
    'ui_command_path',
)

_SOURCE_LABELS: dict[str, str] = {
    'market_derived': 'Рынок',
    'strategy_derived': 'Стратегия',
    'indicator_derived': 'Индикаторы',
    'operator_research': 'Исследование',
    'external_reference': 'Внешний reference',
    'external_intelligence': 'Внешний контур',
}


def _build_source_item(
    *,
    source_kind: str,
    readiness_status: str,
    primary_reason: str,
    detail: str,
) -> SignalSourceReadinessItem:
    return SignalSourceReadinessItem(
        source_kind=source_kind,
        label=_SOURCE_LABELS.get(source_kind, source_kind),
        readiness_status=readiness_status,
        primary_reason=primary_reason,
        detail=detail,
        authority=SIGNAL_AUTHORITY_NONE,
    )


def _build_observation_runtime_items(
    *,
    market_status: str,
    market_reason: str,
    market_detail: str,
) -> tuple[SignalObservationRuntimeItem, ...]:
    return (
        SignalObservationRuntimeItem(
            observation_class='market_observation',
            label='Рыночные наблюдения',
            status=market_status,
            primary_reason=market_reason,
            detail=market_detail,
            authority=SIGNAL_AUTHORITY_NONE,
        ),
        SignalObservationRuntimeItem(
            observation_class='strategy_observation',
            label='Стратегические наблюдения',
            status='waiting',
            primary_reason='STRATEGY_SIGNAL_RUNTIME_NOT_CONFIGURED',
            detail='Strategy-derived observations ожидают отдельный runtime patch без recommendation и execution authority.',
            authority=SIGNAL_AUTHORITY_NONE,
        ),
        SignalObservationRuntimeItem(
            observation_class='indicator_observation',
            label='Индикаторные наблюдения',
            status='waiting',
            primary_reason='INDICATOR_SIGNAL_RUNTIME_NOT_CONFIGURED',
            detail='Indicator-derived observations ожидают отдельный runtime patch без scanner worker.',
            authority=SIGNAL_AUTHORITY_NONE,
        ),
        SignalObservationRuntimeItem(
            observation_class='external_observation',
            label='Внешние наблюдения',
            status='skeleton_only',
            primary_reason='EXTERNAL_INTELLIGENCE_SKELETON_ONLY',
            detail='Внешний контур зафиксирован как skeleton-only observation layer без live wallet/profile ingestion.',
            authority=SIGNAL_AUTHORITY_NONE,
        ),
    )


def _market_value(market: Mapping[str, Any], key: str) -> float:
    try:
        return float(market.get(key) or 0.0)
    except (TypeError, ValueError):
        return 0.0


def _market_text(market: Mapping[str, Any], key: str, fallback: str) -> str:
    value = market.get(key)
    if isinstance(value, str) and value.strip():
        return value.strip()
    return fallback


def _utc_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def _parse_timestamp(value: str) -> datetime | None:
    normalized = value.strip().replace('Z', '+00:00')
    try:
        return datetime.fromisoformat(normalized)
    except ValueError:
        return None


def _is_primitive_feature_value(value: Any) -> bool:
    return isinstance(value, (str, int, float, bool)) or value is None


def _to_probability(value: object) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        probability = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    if 0.0 <= probability <= 1.0:
        return probability
    return None


def _normalize_symbol(value: str) -> str:
    return value.strip().upper().replace('/', '').replace('-', '').replace(' ', '')


def _normalize_source_token(value: str) -> str:
    return value.strip().lower().replace('-', '_').replace(' ', '_')


def _normalize_venue(value: str) -> str:
    normalized = _normalize_source_token(value)
    if normalized in {'binance', 'binance_spot', 'spot_binance'}:
        return 'binance_spot'
    return normalized


def _normalize_timeframe(value: str) -> str:
    normalized = value.strip().lower().replace(' ', '')
    return _TIMEFRAME_ALIASES.get(normalized, normalized)


def _is_supported_timeframe(value: str) -> bool:
    return value in set(_TIMEFRAME_ALIASES.values())


class SignalIntakeService:
    """Validate signal observations without creating execution authority."""

    def __init__(self, policy: SignalIntakePolicy | None = None) -> None:
        self._policy = policy or SignalIntakePolicy()

    def normalize(self, observation: SignalObservation) -> SignalNormalizationResult:
        """Normalize signal identity/scope/freshness without accepting authority."""

        blockers: list[str] = []
        warnings: list[str] = []
        normalized_fields: list[str] = []

        for field_name in _REQUIRED_TEXT_FIELDS:
            value = getattr(observation, field_name)
            if not isinstance(value, str) or not value.strip():
                blockers.append(f'SIGNAL_{field_name.upper()}_MISSING')

        if observation.authority != SIGNAL_AUTHORITY_NONE:
            blockers.append('SIGNAL_AUTHORITY_FORBIDDEN')

        source_kind = _normalize_source_token(observation.source_kind)
        signal_kind = _normalize_source_token(observation.signal_kind)
        direction = _normalize_source_token(observation.direction)
        risk_tier = _normalize_source_token(observation.risk_tier)
        symbol = _normalize_symbol(observation.symbol)
        venue = _normalize_venue(observation.venue)
        timeframe = _normalize_timeframe(observation.timeframe)

        raw_values: dict[str, str] = {
            'source_kind': observation.source_kind,
            'signal_kind': observation.signal_kind,
            'direction': observation.direction,
            'risk_tier': observation.risk_tier,
            'symbol': observation.symbol,
            'venue': observation.venue,
            'timeframe': observation.timeframe,
        }
        normalized_values: dict[str, str] = {
            'source_kind': source_kind,
            'signal_kind': signal_kind,
            'direction': direction,
            'risk_tier': risk_tier,
            'symbol': symbol,
            'venue': venue,
            'timeframe': timeframe,
        }
        for field_name, raw_value in raw_values.items():
            if raw_value.strip() != normalized_values[field_name]:
                normalized_fields.append(field_name)

        if source_kind not in SIGNAL_SOURCE_KINDS:
            blockers.append('SIGNAL_SOURCE_KIND_UNKNOWN')

        if signal_kind not in SIGNAL_KINDS:
            blockers.append('SIGNAL_KIND_UNKNOWN')

        if direction not in SIGNAL_DIRECTIONS:
            blockers.append('SIGNAL_DIRECTION_UNKNOWN')

        if risk_tier not in SIGNAL_RISK_TIERS:
            blockers.append('SIGNAL_RISK_TIER_UNKNOWN')

        if not _is_supported_timeframe(timeframe):
            blockers.append('SIGNAL_TIMEFRAME_UNSUPPORTED')

        confidence = _to_probability(observation.confidence)
        strength = _to_probability(observation.strength)

        if confidence is None:
            blockers.append('SIGNAL_CONFIDENCE_OUT_OF_RANGE')
        elif confidence != observation.confidence:
            normalized_fields.append('confidence')

        if strength is None:
            blockers.append('SIGNAL_STRENGTH_OUT_OF_RANGE')
        elif strength != observation.strength:
            normalized_fields.append('strength')

        features = dict(observation.features)
        for key, value in features.items():
            if not isinstance(key, str) or not key.strip():
                blockers.append('SIGNAL_FEATURE_KEY_INVALID')
            if key in _RESERVED_SIGNAL_READ_MODEL_KEYS:
                blockers.append('SIGNAL_FEATURE_AUTHORITY_KEY_FORBIDDEN')
            if not _is_primitive_feature_value(value):
                blockers.append('SIGNAL_FEATURE_VALUE_UNSUPPORTED')

        observed_at = _parse_timestamp(observation.observed_at)
        received_at = _parse_timestamp(observation.received_at)
        freshness_status = 'fresh'
        lag_seconds: float | None = None

        if observed_at is None or received_at is None:
            blockers.append('SIGNAL_TIMESTAMP_INVALID')
            freshness_status = 'invalid'
        else:
            lag_seconds = (received_at - observed_at).total_seconds()
            if lag_seconds < -self._policy.max_clock_skew_sec:
                blockers.append('SIGNAL_OBSERVED_AFTER_RECEIVED')
                freshness_status = 'invalid'
            elif lag_seconds < 0:
                warnings.append('SIGNAL_CLOCK_SKEW_WITHIN_TOLERANCE')
                freshness_status = 'fresh'
            elif lag_seconds > self._policy.max_observation_lag_sec:
                warnings.append('SIGNAL_OBSERVATION_STALE')
                freshness_status = 'stale'

        if freshness_status not in SIGNAL_FRESHNESS_STATUSES:
            blockers.append('SIGNAL_FRESHNESS_STATUS_UNKNOWN')

        if blockers:
            return SignalNormalizationResult(
                accepted=False,
                status='rejected',
                freshness_status=freshness_status,
                normalized_observation=None,
                lag_seconds=lag_seconds,
                normalized_fields=tuple(dict.fromkeys(normalized_fields)),
                blockers=tuple(dict.fromkeys(blockers)),
                warnings=tuple(dict.fromkeys(warnings)),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        normalized_observation = SignalObservation(
            signal_id=observation.signal_id.strip(),
            source_id=observation.source_id.strip(),
            source_kind=source_kind,
            signal_kind=signal_kind,
            symbol=symbol,
            venue=venue,
            timeframe=timeframe,
            observed_at=observation.observed_at.strip(),
            received_at=observation.received_at.strip(),
            direction=direction,
            confidence=0.0 if confidence is None else confidence,
            strength=0.0 if strength is None else strength,
            risk_tier=risk_tier,
            features=features,
            explanation_inputs=tuple(observation.explanation_inputs),
            blockers=tuple(observation.blockers),
            warnings=tuple(dict.fromkeys((*observation.warnings, *warnings))),
            authority=SIGNAL_AUTHORITY_NONE,
        )
        status = 'degraded' if warnings else 'normalized'

        return SignalNormalizationResult(
            accepted=True,
            status=status,
            freshness_status=freshness_status,
            normalized_observation=normalized_observation,
            lag_seconds=lag_seconds,
            normalized_fields=tuple(dict.fromkeys(normalized_fields)),
            blockers=(),
            warnings=tuple(dict.fromkeys(warnings)),
            authority=SIGNAL_AUTHORITY_NONE,
        )

    def ingest(self, observation: SignalObservation) -> SignalIntakeResult:
        """Validate a signal observation and return its intake fate."""

        normalization = self.normalize(observation)
        if not normalization.accepted or normalization.normalized_observation is None:
            return SignalIntakeResult(
                accepted=False,
                status='rejected',
                freshness_status=normalization.freshness_status,
                observation=None,
                blockers=normalization.blockers,
                warnings=normalization.warnings,
                authority=SIGNAL_AUTHORITY_NONE,
                normalization=normalization,
            )

        status = 'degraded' if normalization.warnings else 'accepted'

        return SignalIntakeResult(
            accepted=True,
            status=status,
            freshness_status=normalization.freshness_status,
            observation=normalization.normalized_observation,
            blockers=(),
            warnings=normalization.warnings,
            authority=SIGNAL_AUTHORITY_NONE,
            normalization=normalization,
        )


class SignalSourceReadinessService:
    """Build a minimal read-only readiness surface for future signal sources."""

    def build_source_readiness(
        self,
        *,
        market_data_ok: bool,
        time_sync_ok: bool,
        primary_reason: str,
        primary_symbol: str,
        strategy_id: str | None = None,
    ) -> SignalSourceReadinessResult:
        """Return a no-authority readiness summary for future signal sources."""

        items: list[SignalSourceReadinessItem] = []

        market_block_reason: str | None = None
        market_block_detail: str = ""

        if not market_data_ok:
            market_block_reason = 'SIGNAL_SOURCE_MARKET_DATA_NOT_CONFIRMED'
            market_block_detail = (
                'Рыночные данные Binance read-only runtime не подтверждены; '
                'market-derived и indicator-derived sources остаются заблокированы.'
            )
        elif not time_sync_ok:
            market_block_reason = 'SIGNAL_SOURCE_TIME_SYNC_NOT_CONFIRMED'
            market_block_detail = (
                'Синхронизация времени не подтверждена; '
                'рыночные signal sources остаются заблокированы до нового time-sync check.'
            )

        if market_block_reason is None:
            items.append(
                _build_source_item(
                    source_kind='market_derived',
                    readiness_status='ready',
                    primary_reason='SIGNAL_SOURCE_MARKET_DERIVED_FOUNDATION_READY',
                    detail=f'{primary_symbol}: market-derived source готов как read-only foundation.',
                )
            )
        else:
            items.append(
                _build_source_item(
                    source_kind='market_derived',
                    readiness_status='blocked',
                    primary_reason=market_block_reason,
                    detail=market_block_detail,
                )
            )

        items.append(
            _build_source_item(
                source_kind='strategy_derived',
                readiness_status='waiting',
                primary_reason='STRATEGY_SIGNAL_RUNTIME_NOT_CONFIGURED',
                detail=(
                    f'{strategy_id or "rocket_2_anchors"}: стратегия видна системе, '
                    'но signal-emission runtime ещё не surfaced.'
                ),
            )
        )

        if market_block_reason is None:
            items.append(
                _build_source_item(
                    source_kind='indicator_derived',
                    readiness_status='waiting',
                    primary_reason='INDICATOR_SIGNAL_RUNTIME_NOT_CONFIGURED',
                    detail='Рынок подтверждён, но indicator-derived pipeline ещё не surfaced.',
                )
            )
        else:
            items.append(
                _build_source_item(
                    source_kind='indicator_derived',
                    readiness_status='blocked',
                    primary_reason=market_block_reason,
                    detail=market_block_detail,
                )
            )

        items.append(
            _build_source_item(
                source_kind='operator_research',
                readiness_status='research_only',
                primary_reason='OPERATOR_RESEARCH_READ_ONLY_FOUNDATION',
                detail='Operator research source доступен как read-only foundation без runtime ingestion.',
            )
        )

        items.append(
            _build_source_item(
                source_kind='external_reference',
                readiness_status='research_only',
                primary_reason='EXTERNAL_REFERENCE_READ_ONLY_FOUNDATION',
                detail='External reference source доступен как read-only foundation без runtime ingestion.',
            )
        )

        items.append(
            _build_source_item(
                source_kind='external_intelligence',
                readiness_status='waiting',
                primary_reason='EXTERNAL_INTELLIGENCE_SKELETON_ONLY',
                detail='External intelligence contour зафиксирован как skeleton-only foundation без live ingestion runtime.',
            )
        )

        ready_count = sum(1 for item in items if item.readiness_status == 'ready')
        waiting_count = sum(1 for item in items if item.readiness_status == 'waiting')
        blocked_count = sum(1 for item in items if item.readiness_status == 'blocked')
        research_only_count = sum(1 for item in items if item.readiness_status == 'research_only')

        if blocked_count > 0 and ready_count == 0 and waiting_count == 0:
            status = 'blocked'
        elif blocked_count > 0:
            status = 'degraded'
        elif waiting_count > 0 or research_only_count > 0:
            status = 'partial'
        else:
            status = 'ready'

        blockers = tuple(
            dict.fromkeys(item.primary_reason for item in items if item.readiness_status == 'blocked')
        )
        warnings = ('SIGNAL_SOURCE_FOUNDATION_PARTIAL',) if (waiting_count > 0 or research_only_count > 0) else ()

        if market_block_reason == 'SIGNAL_SOURCE_MARKET_DATA_NOT_CONFIRMED':
            next_action = 'Поднять Binance market truth перед future signal runtime.'
        elif market_block_reason == 'SIGNAL_SOURCE_TIME_SYNC_NOT_CONFIRMED':
            next_action = 'Подтвердить time sync перед future market-derived signals.'
        else:
            next_action = 'Оставить surface read-only до появления signal ingestion / scanner runtime.'

        return SignalSourceReadinessResult(
            status=status,
            items=tuple(items),
            ready_count=ready_count,
            waiting_count=waiting_count,
            blocked_count=blocked_count,
            research_only_count=research_only_count,
            blockers=blockers,
            warnings=warnings,
            next_action=next_action,
            authority=SIGNAL_AUTHORITY_NONE,
        )


class SignalObservationRuntimeService:
    """Build read-only runtime surfaces for signal observations and bounded intake."""

    def build_runtime_skeleton(self) -> SignalObservationRuntimeResult:
        """Return read-only observation runtime classes without scanner or ingestion authority."""

        return SignalObservationRuntimeResult(
            status='skeleton_only',
            mode='skeleton_only',
            items=_build_observation_runtime_items(
                market_status='foundation_ready',
                market_reason='MARKET_CONTEXT_FOUNDATION_READY',
                market_detail='Market context и readiness foundation существуют, но signal observation runtime ещё не запущен.',
            ),
            blockers=(),
            warnings=('SIGNAL_OBSERVATION_RUNTIME_NOT_CONFIGURED',),
            next_action='Оставить observation runtime read-only до отдельного ingestion/runtime patch.',
            authority=SIGNAL_AUTHORITY_NONE,
        )

    def build_market_observation_intake(
        self,
        *,
        primary_market: Mapping[str, Any] | None,
        market_data_ok: bool,
        time_sync_ok: bool,
        primary_reason: str,
        primary_symbol: str,
        received_at: str | None = None,
    ) -> SignalObservationRuntimeResult:
        """Bind one active market observation into SignalIntakeService without scanner authority."""

        normalized_symbol = _normalize_symbol(primary_symbol or 'BTCUSDT')
        if not market_data_ok or primary_market is None:
            reason = primary_reason or 'SIGNAL_INTAKE_MARKET_TRUTH_UNAVAILABLE'
            return SignalObservationRuntimeResult(
                status='waiting_for_market_truth',
                mode='bounded_market_intake',
                items=_build_observation_runtime_items(
                    market_status='blocked',
                    market_reason=reason,
                    market_detail=f'{normalized_symbol}: market-derived intake ждёт подтверждённый Binance runtime market truth.',
                ),
                blockers=(reason,),
                warnings=('SIGNAL_OBSERVATION_INTAKE_WAITING_FOR_MARKET_TRUTH',),
                next_action='Подтвердить Binance market truth перед market-derived signal intake.',
                authority=SIGNAL_AUTHORITY_NONE,
                primary_symbol=normalized_symbol,
                primary_reason=reason,
            )

        observed_at = _market_text(primary_market, 'updated_at', received_at or _utc_timestamp())
        received_at = received_at or observed_at
        last_price = _market_value(primary_market, 'last_price')
        bid_price = _market_value(primary_market, 'bid_price')
        ask_price = _market_value(primary_market, 'ask_price')
        price_change_percent = _market_value(primary_market, 'price_change_percent')
        quote_volume = _market_value(primary_market, 'quote_volume')
        spread_abs = max(ask_price - bid_price, 0.0) if ask_price > 0 and bid_price > 0 else 0.0
        mid_price = (ask_price + bid_price) / 2.0 if ask_price > 0 and bid_price > 0 else 0.0
        spread_bps = (spread_abs / mid_price * 10_000.0) if mid_price > 0 else 0.0

        observation = SignalObservation(
            signal_id=f'binance_spot:{normalized_symbol}:market_observation_intake:{observed_at}',
            source_id='binance_runtime_market_truth',
            source_kind='market_derived',
            signal_kind='market_observation',
            symbol=normalized_symbol,
            venue='binance_spot',
            timeframe='tick',
            observed_at=observed_at,
            received_at=received_at,
            direction='watch',
            confidence=0.5,
            strength=0.5,
            risk_tier='minimal_risk',
            features={
                'last_price': last_price,
                'bid_price': bid_price,
                'ask_price': ask_price,
                'spread_abs': spread_abs,
                'spread_bps': spread_bps,
                'price_change_percent_24h': price_change_percent,
                'quote_volume_24h': quote_volume,
                'time_sync_ok': time_sync_ok,
            },
            explanation_inputs=(
                'BINANCE_RUNTIME_MARKET_TRUTH',
                'PRIMARY_MARKET_ONLY',
                'SIGNAL_INTAKE_SERVICE',
                'NO_SCANNER_WORKER',
                'NO_RECOMMENDATION_CONTRACT',
            ),
            warnings=() if time_sync_ok else ('BINANCE_TIME_SYNC_DEGRADED_FOR_SIGNAL_INTAKE',),
            authority=SIGNAL_AUTHORITY_NONE,
        )
        intake = SignalIntakeService().ingest(observation)

        if intake.accepted:
            status = 'intake_degraded' if intake.warnings else 'intake_ready'
            return SignalObservationRuntimeResult(
                status=status,
                mode='bounded_market_intake',
                items=_build_observation_runtime_items(
                    market_status='intake_accepted',
                    market_reason='MARKET_OBSERVATION_INTAKE_ACCEPTED',
                    market_detail=f'{normalized_symbol}: market-derived observation принят SignalIntakeService без scanner worker.',
                ),
                blockers=(),
                warnings=tuple(dict.fromkeys((*intake.warnings, 'BOUNDED_MARKET_INTAKE_NO_SCANNER_WORKER'))),
                next_action='Показывать accepted/rejected intake fate как read-only explain context; не создавать recommendation или order path.',
                authority=SIGNAL_AUTHORITY_NONE,
                primary_symbol=normalized_symbol,
                primary_reason='MARKET_OBSERVATION_INTAKE_ACCEPTED',
                current_intake=intake,
                accepted_count=1,
                rejected_count=0,
            )

        return SignalObservationRuntimeResult(
            status='intake_rejected',
            mode='bounded_market_intake',
            items=_build_observation_runtime_items(
                market_status='intake_rejected',
                market_reason='MARKET_OBSERVATION_INTAKE_REJECTED',
                market_detail=f'{normalized_symbol}: market-derived observation rejected by SignalIntakeService.',
            ),
            blockers=tuple(intake.blockers),
            warnings=tuple(intake.warnings),
            next_action='Починить rejected market observation payload до future recommendation contract.',
            authority=SIGNAL_AUTHORITY_NONE,
            primary_symbol=normalized_symbol,
            primary_reason='MARKET_OBSERVATION_INTAKE_REJECTED',
            current_intake=intake,
            accepted_count=0,
            rejected_count=1,
        )


class Service(SignalIntakeService, SignalSourceReadinessService, SignalObservationRuntimeService):
    """Backward-compatible bounded-context service name."""
