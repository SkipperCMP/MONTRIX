from __future__ import annotations

from modules.risk.application.models import OwnershipReservationTruth, OwnershipSnapshot, ReadinessSnapshot
from modules.trading.application.models import ExecutionIntentTruth, ExecutionRequest, OperatorControlTruth
from montrix_bootstrap import wire


def main() -> int:
    container = wire()
    decision = container.trading_service.evaluate(
        ExecutionRequest(
            action='buy',
            symbol='BTCUSDT',
            strategy_id='rocket_2_anchors',
            mode=container.settings.execution_default_mode,
            requested_qty=0.25,
            requested_by='operator',
            state_version='bootstrap-preview',
            reference_price=container.settings.default_reference_price,
        ),
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(
            reservation=OwnershipReservationTruth(state='FREE'),
        ),
        intent=ExecutionIntentTruth(
            state='CREATED',
            intent_id='intent-preview',
            symbol='BTCUSDT',
            owner='rocket_2_anchors',
            reservation_id='res-preview',
        ),
        operator_control=OperatorControlTruth(armed=False),
    )
    print(f'MONTRIX execution gate: {decision.stage}')
    print(f'allowed={decision.allowed} blockers={len(decision.blockers)}')
    print(
        'why_not='
        f'ready:{decision.why_not.ready} '
        f'primary:{decision.why_not.primary_blocker.code if decision.why_not.primary_blocker else "NONE"} '
        f'degraded:{decision.why_not.degraded_state_active} '
        f'safe:{decision.why_not.safe_state_active} '
        f'exchange_precheck:{decision.why_not.exchange_precheck_ready}'
    )
    print(
        'readiness='
        f'checked_at:{decision.why_not.readiness_checked_at} '
        f'source:{decision.why_not.readiness_source} '
        f'blockers:{list(decision.why_not.readiness_blocker_codes)} '
        f'warnings:{list(decision.why_not.readiness_warning_codes)} '
        f'next_action:{decision.why_not.readiness_next_action}'
    )
    print(
        'ownership='
        f'state:{decision.why_not.ownership_state} '
        f'symbol:{decision.why_not.ownership_symbol or "NONE"} '
        f'owner:{decision.why_not.ownership_owner or "NONE"} '
        f'reservation_id:{decision.why_not.ownership_reservation_id or "NONE"} '
        f'release_pending:{decision.why_not.ownership_release_pending}'
    )
    print(
        'intent='
        f'state:{decision.why_not.intent_state} '
        f'intent_id:{decision.why_not.intent_id or "NONE"} '
        f'symbol:{decision.why_not.intent_symbol or "NONE"} '
        f'owner:{decision.why_not.intent_owner or "NONE"} '
        f'reservation_id:{decision.why_not.intent_reservation_id or "NONE"} '
        f'confirm_required:{decision.why_not.intent_confirm_required} '
        f'terminal:{decision.why_not.intent_terminal}'
    )
    print(
        'operator_control='
        f'armed:{decision.why_not.operator_armed} '
        f'armed_by:{decision.why_not.operator_armed_by or "NONE"} '
        f'armed_at:{decision.why_not.operator_armed_at or "NONE"} '
        f'release_requested:{decision.why_not.operator_release_requested} '
        f'manual_hold:{decision.why_not.operator_manual_hold}'
    )
    print(
        'controlled_confirm='
        f'stage:{decision.why_not.controlled_confirm_stage} '
        f'required:{decision.why_not.controlled_confirm_required} '
        f'ready:{decision.why_not.controlled_confirm_ready} '
        f'submit_enabled:{decision.why_not.controlled_confirm_submit_enabled}'
    )
    print(
        'connectivity='
        f'ready:{decision.why_not.exchange_connectivity_ready} '
        f'configured:{decision.why_not.connectivity_configured} '
        f'api_key:{decision.why_not.connectivity_api_key_present} '
        f'api_secret:{decision.why_not.connectivity_api_secret_present} '
        f'health:{decision.why_not.connectivity_health_status or "NONE"} '
        f'ping_ok:{decision.why_not.connectivity_ping_ok} '
        f'account_read:{decision.why_not.connectivity_account_read_allowed} '
        f'primary:{decision.why_not.connectivity_primary_reason or "NONE"}'
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())