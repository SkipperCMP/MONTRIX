"""Read-only market context service built from runtime market truth."""

from __future__ import annotations

from typing import Mapping

from modules.intelligence.context.models import MarketContextPolicy, MarketContextResult, MarketContextSnapshot
from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


def _safe_float(value: object) -> float | None:
    try:
        if value is None:
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _clamp01(value: float) -> float:
    return max(0.0, min(float(value), 1.0))


class MarketContextService:
    """Build a compact read-only market context summary from runtime market truth."""

    def __init__(self, policy: MarketContextPolicy | None = None) -> None:
        self._policy = policy or MarketContextPolicy()

    def build_from_runtime(
        self,
        *,
        primary_market: Mapping[str, object] | None,
        market_data_ok: bool,
        time_sync_ok: bool,
        primary_reason: str,
        primary_symbol: str,
    ) -> MarketContextResult:
        """Create a read-only market context layer without scanner/runtime authority."""

        if not market_data_ok or not primary_market:
            return MarketContextResult(
                status='blocked',
                context=None,
                blockers=('MARKET_CONTEXT_PRIMARY_MARKET_UNAVAILABLE',),
                warnings=(),
                next_action='Подтвердить Binance market truth перед future signal runtime.',
                authority=SIGNAL_AUTHORITY_NONE,
            )

        market_status = str(primary_market.get('status') or 'UNKNOWN')
        last_price = _safe_float(primary_market.get('last_price')) or 0.0
        bid_price = _safe_float(primary_market.get('bid_price')) or 0.0
        ask_price = _safe_float(primary_market.get('ask_price')) or 0.0
        quote_volume = _safe_float(primary_market.get('quote_volume')) or 0.0
        price_change_percent = _safe_float(primary_market.get('price_change_percent')) or 0.0
        updated_at = str(primary_market.get('updated_at') or 'n/a')
        symbol = str(primary_market.get('symbol') or primary_symbol)

        blockers: list[str] = []
        warnings: list[str] = []

        spread_bps: float | None = None
        if bid_price > 0.0 and ask_price > 0.0:
            mid_price = (bid_price + ask_price) / 2.0
            if mid_price > 0.0:
                spread_bps = ((ask_price - bid_price) / mid_price) * 10000.0
        else:
            warnings.append('MARKET_CONTEXT_SPREAD_UNAVAILABLE')

        abs_change_pct = abs(price_change_percent)
        if abs_change_pct >= self._policy.impulse_change_threshold_pct:
            regime = 'IMPULSE_UP' if price_change_percent >= 0.0 else 'IMPULSE_DOWN'
            volatility_band = 'high'
            volatility_score = 0.9
        elif abs_change_pct >= self._policy.trend_change_threshold_pct:
            regime = 'TREND_UP' if price_change_percent >= 0.0 else 'TREND_DOWN'
            volatility_band = 'medium'
            volatility_score = 0.65
        else:
            regime = 'RANGE'
            volatility_band = 'low'
            volatility_score = 0.35

        if quote_volume >= self._policy.high_liquidity_quote_volume:
            liquidity_band = 'high'
            liquidity_score = 1.0
        elif quote_volume >= self._policy.medium_liquidity_quote_volume:
            liquidity_band = 'medium'
            liquidity_score = 0.7
        else:
            liquidity_band = 'low'
            liquidity_score = 0.4
            if quote_volume <= 0.0:
                warnings.append('MARKET_CONTEXT_QUOTE_VOLUME_LOW')

        if spread_bps is None:
            spread_score = 0.5
        else:
            if spread_bps > self._policy.wide_spread_bps:
                warnings.append('MARKET_CONTEXT_SPREAD_WIDE')
            spread_score = _clamp01(1.0 - (spread_bps / self._policy.max_spread_bps_for_score))

        context_score = round((liquidity_score + volatility_score + spread_score) / 3.0, 4)

        if not time_sync_ok:
            warnings.append('MARKET_CONTEXT_TIME_SYNC_NOT_CONFIRMED')
        if market_status != 'TRADING':
            warnings.append('MARKET_CONTEXT_MARKET_STATUS_NOT_TRADING')

        status = 'ready'
        primary_reason_code = 'MARKET_CONTEXT_READY'
        next_action = 'Использовать market context только как read-only foundation для future signal sources.'

        if not time_sync_ok:
            status = 'degraded'
            primary_reason_code = 'MARKET_CONTEXT_TIME_SYNC_NOT_CONFIRMED'
            next_action = 'Подтвердить time sync и затем повторить market context check.'

        if blockers:
            status = 'blocked'
            primary_reason_code = blockers[0]
        elif warnings and status == 'ready':
            status = 'degraded'
            primary_reason_code = warnings[0]

        summary = (
            f'{symbol}: regime={regime}, liquidity={liquidity_band}, '
            f'volatility={volatility_band}, change_24h={price_change_percent:.2f}%, '
            f'spread_bps={0.0 if spread_bps is None else spread_bps:.2f}, context_score={context_score:.2f}'
        )

        context = MarketContextSnapshot(
            symbol=symbol,
            status=status,
            regime=regime,
            liquidity_band=liquidity_band,
            volatility_band=volatility_band,
            spread_bps=spread_bps,
            price_change_percent=price_change_percent,
            quote_volume=quote_volume,
            last_price=last_price,
            bid_price=bid_price,
            ask_price=ask_price,
            context_score=context_score,
            updated_at=updated_at,
            primary_reason_code=primary_reason_code,
            summary=summary,
            blockers=tuple(blockers),
            warnings=tuple(dict.fromkeys(warnings)),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        return MarketContextResult(
            status=status,
            context=context,
            blockers=tuple(blockers),
            warnings=tuple(dict.fromkeys(warnings)),
            next_action=next_action,
            authority=SIGNAL_AUTHORITY_NONE,
        )


class Service(MarketContextService):
    """Backward-compatible bounded-context service name."""