from __future__ import annotations

from modules.risk.application.models import OwnershipReservationTruth, OwnershipSnapshot, ReadinessSnapshot
from modules.trading.application.models import ExecutionIntentTruth, ExecutionRequest, OperatorControlTruth
from montrix_bootstrap import wire


def _request(
    *,
    qty: float = 0.25,
    action: str = 'buy',
    symbol: str = 'BTCUSDT',
    reference_price: float | None = 84936.20,
    strategy_id: str = 'rocket_2_anchors',
) -> ExecutionRequest:
    return ExecutionRequest(
        action=action,
        symbol=symbol,
        strategy_id=strategy_id,
        mode='manual',
        requested_qty=qty,
        requested_by='operator',
        state_version='test-state',
        reference_price=reference_price,
    )


def _control(
    *,
    armed: bool = False,
    armed_by: str | None = None,
    armed_at: str | None = None,
    release_requested: bool = False,
    release_requested_by: str | None = None,
    release_requested_at: str | None = None,
    manual_hold: bool = False,
) -> OperatorControlTruth:
    return OperatorControlTruth(
        armed=armed,
        armed_by=armed_by,
        armed_at=armed_at,
        release_requested=release_requested,
        release_requested_by=release_requested_by,
        release_requested_at=release_requested_at,
        manual_hold=manual_hold,
    )


def _intent(
    *,
    state: str = 'NONE',
    symbol: str = 'BTCUSDT',
    owner: str = 'rocket_2_anchors',
    intent_id: str = 'intent-001',
    reservation_id: str | None = None,
    created_at: str | None = '2026-04-07T22:00:00Z',
    expires_at: str | None = None,
    confirm_required: bool = False,
    terminal: bool = False,
) -> ExecutionIntentTruth:
    return ExecutionIntentTruth(
        state=state,
        intent_id=intent_id,
        symbol=symbol,
        owner=owner,
        reservation_id=reservation_id,
        created_at=created_at,
        expires_at=expires_at,
        confirm_required=confirm_required,
        terminal=terminal,
    )


def test_execution_gate_allows_happy_path() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is True
    assert decision.stage == 'execution_allowed'
    assert decision.blockers == ()
    assert decision.why_not.ready is True
    assert decision.why_not.primary_blocker is None
    assert decision.why_not.degraded_state_active is False
    assert decision.why_not.exchange_precheck_ready is True
    assert decision.why_not.readiness_blocker_codes == ()
    assert decision.why_not.readiness_warning_codes == ()
    assert decision.why_not.readiness_next_action == 'Readiness evidence complete.'
    assert decision.why_not.ownership_state == 'FREE'
    assert decision.diagnostics['policy_code'] == 'POLICY_ALLOW'
    assert decision.diagnostics['risk_code'] == 'RISK_ALLOW'
    assert decision.diagnostics['readiness_code'] == 'READINESS_ALLOW'
    assert decision.diagnostics['market_precheck_code'] == 'BINANCE_PRECHECK_ALLOW'


def test_execution_gate_denies_stale_market_state() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(market_data_fresh=False, market_data_age_sec=61.0),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is False
    assert decision.stage == 'execution_denied'
    assert decision.blockers[0].code == 'READINESS_MARKET_STALE'
    assert decision.why_not.ready is False
    assert decision.why_not.primary_blocker is not None
    assert decision.why_not.primary_blocker.code == 'READINESS_MARKET_STALE'
    assert decision.why_not.degraded_state_active is True
    assert 'market_data_stale' in decision.why_not.degraded_reasons
    assert decision.why_not.readiness_blocker_codes == ('READINESS_MARKET_STALE',)
    assert decision.why_not.readiness_next_action == 'Обновить market data и повторно собрать readiness evidence.'


def test_execution_gate_denies_ownership_conflict() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(active_symbol='BTCUSDT', active_owner='different_strategy'),
    )

    assert decision.allowed is False
    assert decision.stage == 'execution_denied'
    assert any(blocker.code == 'RISK_OWNERSHIP_CONFLICT' for blocker in decision.blockers)
    assert decision.why_not.primary_blocker is not None
    assert decision.why_not.primary_blocker.code == 'RISK_OWNERSHIP_CONFLICT'


def test_execution_gate_denies_invalid_action() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(action='panic_buy'),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'POLICY_UNSUPPORTED_ACTION' for blocker in decision.blockers)
    assert decision.why_not.primary_blocker is not None
    assert decision.why_not.primary_blocker.code == 'POLICY_UNSUPPORTED_ACTION'


def test_execution_gate_surfaces_safe_mode_truth() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(safe_mode_active=True),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is False
    assert decision.why_not.safe_state_active is True
    assert decision.why_not.safe_state_code == 'READINESS_SAFE_MODE'
    assert decision.why_not.primary_blocker is not None
    assert decision.why_not.primary_blocker.code == 'READINESS_SAFE_MODE'
    assert decision.why_not.readiness_blocker_codes == ('READINESS_SAFE_MODE',)


def test_execution_gate_denies_binance_step_mismatch() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(qty=0.25005),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'BINANCE_QTY_STEP_MISMATCH' for blocker in decision.blockers)
    assert decision.why_not.exchange_precheck_ready is False
    assert decision.why_not.exchange_primary_reason == 'BINANCE_QTY_STEP_MISMATCH'


def test_execution_gate_denies_binance_min_notional() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(qty=0.0001, reference_price=5000.0),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'BINANCE_MIN_NOTIONAL_FAILED' for blocker in decision.blockers)
    assert decision.why_not.exchange_precheck_ready is False
    assert decision.why_not.exchange_notional == 0.5


def test_execution_gate_denies_unsupported_symbol() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(symbol='SOLUSDT'),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'BINANCE_SYMBOL_UNSUPPORTED' for blocker in decision.blockers)
    assert decision.why_not.exchange_symbol_supported is False


def test_execution_gate_surfaces_market_aging_warning() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(market_data_age_sec=20.0),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is True
    assert decision.why_not.readiness_blocker_codes == ()
    assert decision.why_not.readiness_warning_codes == ('READINESS_MARKET_AGING',)
    assert decision.why_not.readiness_next_action == (
        'Readiness допускает execution, но evidence желательно обновить перед первым real запуском.'
    )


def test_execution_gate_surfaces_portfolio_aging_warning() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(portfolio_sync_age_sec=45.0),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is True
    assert decision.why_not.readiness_warning_codes == ('READINESS_PORTFOLIO_AGING',)
    assert decision.diagnostics['readiness_warning_codes'] == ['READINESS_PORTFOLIO_AGING']


def test_execution_gate_surfaces_readiness_checked_at_and_source() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(
            evidence_checked_at='2026-04-06T22:30:00Z',
            evidence_source='operator_snapshot',
        ),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is True
    assert decision.why_not.readiness_checked_at == '2026-04-06T22:30:00Z'
    assert decision.why_not.readiness_source == 'operator_snapshot'
    assert decision.diagnostics['readiness_source'] == 'operator_snapshot'


def test_execution_gate_denies_reservation_conflict() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(strategy_id='rocket_2_anchors'),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(
            reservation=OwnershipReservationTruth(
                state='RESERVED',
                symbol='BTCUSDT',
                owner='different_strategy',
                reservation_id='res-001',
                expires_at='2026-04-07T10:00:00Z',
            )
        ),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'RISK_RESERVATION_CONFLICT' for blocker in decision.blockers)
    assert decision.why_not.ownership_state == 'RESERVED'
    assert decision.why_not.ownership_owner == 'different_strategy'
    assert decision.why_not.ownership_reservation_id == 'res-001'


def test_execution_gate_denies_release_pending_for_same_owner() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(
            reservation=OwnershipReservationTruth(
                state='ACTIVE',
                symbol='BTCUSDT',
                owner='rocket_2_anchors',
                reservation_id='res-002',
                release_pending=True,
            )
        ),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'RISK_RELEASE_REQUIRED' for blocker in decision.blockers)
    assert decision.why_not.ownership_release_pending is True
    assert decision.diagnostics['ownership_release_pending'] is True


def test_execution_gate_surfaces_created_intent_truth() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
        intent=_intent(state='CREATED', reservation_id='res-100'),
        operator_control=_control(armed=True, armed_by='operator', armed_at='2026-04-07T22:01:00Z'),
    )

    assert decision.allowed is True
    assert decision.why_not.intent_state == 'CREATED'
    assert decision.why_not.intent_id == 'intent-001'
    assert decision.why_not.intent_reservation_id == 'res-100'
    assert decision.diagnostics['intent_state'] == 'CREATED'
    assert decision.why_not.operator_armed is True
    assert decision.why_not.controlled_confirm_stage == 'controlled_confirm_ready'
    assert decision.why_not.controlled_confirm_required is True
    assert decision.why_not.controlled_confirm_ready is True
    assert decision.why_not.controlled_confirm_submit_enabled is False
    assert decision.diagnostics['controlled_confirm_stage'] == 'controlled_confirm_ready'


def test_execution_gate_denies_awaiting_confirm_intent() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
        intent=_intent(state='AWAITING_CONFIRM', confirm_required=True),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'EXECUTION_INTENT_AWAITING_CONFIRM' for blocker in decision.blockers)
    assert decision.why_not.intent_state == 'AWAITING_CONFIRM'
    assert decision.why_not.intent_confirm_required is True
    assert decision.why_not.controlled_confirm_stage == 'awaiting_confirm'
    assert decision.why_not.controlled_confirm_required is True
    assert decision.why_not.controlled_confirm_ready is False
    assert decision.why_not.controlled_confirm_submit_enabled is False


def test_execution_gate_denies_cancelled_intent() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
        intent=_intent(state='CANCELLED', terminal=True),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'EXECUTION_INTENT_CANCELLED' for blocker in decision.blockers)
    assert decision.why_not.intent_terminal is True
    assert decision.diagnostics['intent_terminal'] is True


def test_execution_gate_denies_expired_intent() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
        intent=_intent(state='EXPIRED', terminal=True, expires_at='2026-04-07T22:05:00Z'),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'EXECUTION_INTENT_EXPIRED' for blocker in decision.blockers)
    assert decision.why_not.intent_state == 'EXPIRED'
    assert decision.why_not.intent_expires_at == '2026-04-07T22:05:00Z'


def test_execution_gate_denies_created_intent_when_not_armed() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
        intent=_intent(state='CREATED'),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'OPERATOR_NOT_ARMED' for blocker in decision.blockers)
    assert decision.why_not.operator_armed is False


def test_execution_gate_denies_manual_hold() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
        intent=_intent(state='CREATED'),
        operator_control=_control(armed=True, manual_hold=True),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'OPERATOR_MANUAL_HOLD' for blocker in decision.blockers)
    assert decision.why_not.operator_manual_hold is True


def test_execution_gate_denies_release_requested() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
        intent=_intent(state='RESERVED', reservation_id='res-200'),
        operator_control=_control(
            armed=True,
            release_requested=True,
            release_requested_by='operator',
            release_requested_at='2026-04-07T22:02:00Z',
        ),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'OPERATOR_RELEASE_REQUESTED' for blocker in decision.blockers)
    assert decision.why_not.operator_release_requested is True
    assert decision.diagnostics['operator_release_requested'] is True


def test_execution_gate_surfaces_active_reservation_truth_without_conflict() -> None:
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(
            reservation=OwnershipReservationTruth(
                state='ACTIVE',
                symbol='BTCUSDT',
                owner='rocket_2_anchors',
                reservation_id='res-003',
                expires_at='2026-04-07T10:05:00Z',
            )
        ),
    )

    assert decision.allowed is True
    assert decision.why_not.ownership_state == 'ACTIVE'
    assert decision.why_not.ownership_owner == 'rocket_2_anchors'
    assert decision.why_not.ownership_symbol == 'BTCUSDT'
    assert decision.why_not.ownership_reservation_id == 'res-003'


def test_execution_gate_surfaces_disabled_connectivity_foundation_without_blocking(monkeypatch) -> None:
    monkeypatch.setenv('MONTRIX_BINANCE_CONNECTIVITY_ENABLED', '0')
    monkeypatch.delenv('MONTRIX_BINANCE_API_KEY', raising=False)
    monkeypatch.delenv('MONTRIX_BINANCE_API_SECRET', raising=False)
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is True
    assert decision.why_not.exchange_connectivity_ready is True
    assert decision.why_not.connectivity_enabled is False
    assert decision.why_not.connectivity_primary_reason == 'BINANCE_CONNECTIVITY_DISABLED'
    assert decision.diagnostics['connectivity_code'] == 'BINANCE_CONNECTIVITY_SKIPPED'


def test_execution_gate_denies_when_connectivity_enabled_without_credentials(monkeypatch) -> None:
    monkeypatch.setenv('MONTRIX_BINANCE_CONNECTIVITY_ENABLED', '1')
    monkeypatch.delenv('MONTRIX_BINANCE_API_KEY', raising=False)
    monkeypatch.delenv('MONTRIX_BINANCE_API_SECRET', raising=False)
    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
    )

    assert decision.allowed is False
    assert any(blocker.code == 'BINANCE_API_KEY_MISSING' for blocker in decision.blockers)
    assert decision.why_not.exchange_connectivity_ready is False
    assert decision.why_not.connectivity_enabled is True
    assert decision.why_not.connectivity_primary_reason == 'BINANCE_API_KEY_MISSING'
    assert decision.diagnostics['connectivity_code'] == 'BINANCE_API_KEY_MISSING'


def test_execution_gate_surfaces_connectivity_truth_fields(monkeypatch) -> None:
    monkeypatch.delenv("MONTRIX_BINANCE_API_KEY", raising=False)
    monkeypatch.delenv("MONTRIX_BINANCE_API_SECRET", raising=False)
    monkeypatch.setenv("MONTRIX_BINANCE_CONNECTIVITY_ENABLED", "0")

    container = wire()

    decision = container.trading_service.evaluate(
        _request(),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(),
    )

    assert decision.why_not.connectivity_configured is False
    assert decision.why_not.connectivity_api_key_present is False
    assert decision.why_not.connectivity_api_secret_present is False
    assert decision.why_not.connectivity_health_status == 'UNKNOWN'
    assert decision.why_not.connectivity_account_type == 'SPOT'
    assert decision.why_not.connectivity_source == 'settings'
    assert decision.why_not.connectivity_primary_reason == 'BINANCE_CONNECTIVITY_DISABLED'
    assert decision.why_not.controlled_confirm_stage == 'gate_only'
    assert decision.why_not.controlled_confirm_required is False
    assert decision.why_not.controlled_confirm_submit_enabled is False