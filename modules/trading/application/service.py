"""Trading application service exposing the canonical execution gate path."""

from __future__ import annotations

from modules.market.application.service import Service as MarketService
from modules.risk.application.models import GateVerdict, OwnershipSnapshot, ReadinessSnapshot
from modules.risk.application.service import Service as RiskService
from modules.trading.application.models import (
    ExecutionBlocker,
    ExecutionDecision,
    ExecutionIntentTruth,
    ExecutionRequest,
    ExecutionWhyNotSurface,
    OperatorControlTruth,
)


INTENT_REASON_REGISTRY: dict[str, str] = {
    "EXECUTION_INTENT_AWAITING_CONFIRM": "Execution intent ожидает confirm path; новый execution шаг пока запрещён.",
    "EXECUTION_INTENT_CANCELLED": "Execution intent уже отменён и не может быть продолжен.",
    "EXECUTION_INTENT_EXPIRED": "Execution intent истёк и требует пересоздания.",
}


OPERATOR_CONTROL_REASON_REGISTRY: dict[str, str] = {
    "OPERATOR_NOT_ARMED": "Execution path требует явного arming operator control перед продолжением.",
    "OPERATOR_RELEASE_REQUESTED": "Release уже запрошен оператором; новый execution шаг запрещён до завершения release.",
    "OPERATOR_MANUAL_HOLD": "Оператор удерживает execution path в manual hold.",
}


def _build_controlled_confirm_truth(
    *,
    intent: ExecutionIntentTruth,
    control: OperatorControlTruth,
    blockers: tuple[ExecutionBlocker, ...],
) -> dict[str, bool | str]:
    """Build typed controlled-confirm skeleton truth without enabling exchange submit."""

    confirm_required = intent.confirm_required or intent.state in {'CREATED', 'RESERVED', 'AWAITING_CONFIRM'}
    submit_enabled = False

    if intent.state == 'AWAITING_CONFIRM':
        stage = 'awaiting_confirm'
        confirm_ready = False
    elif (
        confirm_required
        and intent.state in {'CREATED', 'RESERVED'}
        and control.armed
        and not control.release_requested
        and not control.manual_hold
        and not blockers
    ):
        stage = 'controlled_confirm_ready'
        confirm_ready = True
    elif confirm_required:
        stage = 'controlled_confirm_blocked'
        confirm_ready = False
    else:
        stage = 'gate_only'
        confirm_ready = False

    return {
        'stage': stage,
        'confirm_required': confirm_required,
        'confirm_ready': confirm_ready,
        'submit_enabled': submit_enabled,
    }


def _evaluate_intent(request: ExecutionRequest, intent: ExecutionIntentTruth) -> GateVerdict:
    """Evaluate lifecycle blockers for the current execution intent."""

    if intent.state == 'NONE':
        return GateVerdict(allowed=True, code='INTENT_NONE', scope='intent', message='intent none')

    if intent.symbol != request.symbol:
        return GateVerdict(allowed=True, code='INTENT_FOREIGN_SYMBOL', scope='intent', message='intent foreign symbol')

    if intent.owner is not None and intent.owner != request.strategy_id:
        return GateVerdict(allowed=True, code='INTENT_FOREIGN_OWNER', scope='intent', message='intent foreign owner')

    if intent.state == 'AWAITING_CONFIRM':
        return GateVerdict(
            allowed=False,
            code='EXECUTION_INTENT_AWAITING_CONFIRM',
            scope='intent',
            message=INTENT_REASON_REGISTRY['EXECUTION_INTENT_AWAITING_CONFIRM'],
        )

    if intent.state == 'CANCELLED':
        return GateVerdict(
            allowed=False,
            code='EXECUTION_INTENT_CANCELLED',
            scope='intent',
            message=INTENT_REASON_REGISTRY['EXECUTION_INTENT_CANCELLED'],
        )

    if intent.state == 'EXPIRED':
        return GateVerdict(
            allowed=False,
            code='EXECUTION_INTENT_EXPIRED',
            scope='intent',
            message=INTENT_REASON_REGISTRY['EXECUTION_INTENT_EXPIRED'],
        )

    return GateVerdict(allowed=True, code='INTENT_ALLOW', scope='intent', message='intent allow')



def _evaluate_operator_control(intent: ExecutionIntentTruth, control: OperatorControlTruth) -> GateVerdict:
    """Evaluate operator arming / release semantics for the current intent."""

    if control.manual_hold:
        return GateVerdict(
            allowed=False,
            code='OPERATOR_MANUAL_HOLD',
            scope='operator_control',
            message=OPERATOR_CONTROL_REASON_REGISTRY['OPERATOR_MANUAL_HOLD'],
        )

    if control.release_requested:
        return GateVerdict(
            allowed=False,
            code='OPERATOR_RELEASE_REQUESTED',
            scope='operator_control',
            message=OPERATOR_CONTROL_REASON_REGISTRY['OPERATOR_RELEASE_REQUESTED'],
        )

    if intent.state in {'CREATED', 'RESERVED', 'AWAITING_CONFIRM'} and not control.armed:
        return GateVerdict(
            allowed=False,
            code='OPERATOR_NOT_ARMED',
            scope='operator_control',
            message=OPERATOR_CONTROL_REASON_REGISTRY['OPERATOR_NOT_ARMED'],
        )

    return GateVerdict(
        allowed=True,
        code='OPERATOR_CONTROL_ALLOW',
        scope='operator_control',
        message='operator control allow',
    )


class Service:
    """Evaluate execution-facing requests through policy, risk, readiness, and exchange precheck."""

    def __init__(self, *, risk_service: RiskService, market_service: MarketService) -> None:
        self._risk_service = risk_service
        self._market_service = market_service

    def evaluate(
        self,
        request: ExecutionRequest,
        *,
        readiness: ReadinessSnapshot,
        ownership: OwnershipSnapshot,
        intent: ExecutionIntentTruth | None = None,
        operator_control: OperatorControlTruth | None = None,
    ) -> ExecutionDecision:
        policy_verdict, risk_verdict, readiness_evaluation = self._risk_service.evaluate(
            request,
            readiness=readiness,
            ownership=ownership,
        )
        connectivity_evaluation = self._market_service.evaluate_connectivity()
        precheck_evaluation = self._market_service.evaluate(request)
        intent_truth = intent or ExecutionIntentTruth()
        intent_verdict = _evaluate_intent(request, intent_truth)
        control_truth = operator_control or OperatorControlTruth()
        control_verdict = _evaluate_operator_control(intent_truth, control_truth)

        verdicts = (
            policy_verdict,
            risk_verdict,
            readiness_evaluation.verdict,
            connectivity_evaluation.verdict,
            precheck_evaluation.verdict,
            intent_verdict,
            control_verdict,
        )
        blockers = tuple(
            ExecutionBlocker(code=verdict.code, scope=verdict.scope, message=verdict.message)
            for verdict in verdicts
            if not verdict.allowed
        )

        primary_blocker = blockers[0] if blockers else None
        secondary_blockers = blockers[1:] if len(blockers) > 1 else ()
        controlled_confirm_truth = _build_controlled_confirm_truth(
            intent=intent_truth,
            control=control_truth,
            blockers=blockers,
        )

        reservation = ownership.reservation
        if reservation.state != 'FREE':
            ownership_symbol = reservation.symbol
            ownership_owner = reservation.owner
        else:
            ownership_symbol = ownership.active_symbol
            ownership_owner = ownership.active_owner

        why_not = ExecutionWhyNotSurface(
            ready=not blockers,
            primary_blocker=primary_blocker,
            secondary_blockers=secondary_blockers,
            safe_state_active=readiness_evaluation.safe_state.active,
            safe_state_code=readiness_evaluation.safe_state.code,
            safe_state_message=readiness_evaluation.safe_state.message,
            degraded_state_active=readiness_evaluation.degraded_state.active,
            degraded_reasons=readiness_evaluation.degraded_state.reasons,
            runtime_ready=readiness_evaluation.runtime_ready,
            market_data_fresh=readiness_evaluation.market_data_fresh,
            portfolio_synced=readiness_evaluation.portfolio_synced,
            readiness_checked_at=readiness_evaluation.evidence.checked_at,
            readiness_source=readiness_evaluation.evidence.source,
            readiness_blocker_codes=readiness_evaluation.evidence.blocker_codes,
            readiness_warning_codes=readiness_evaluation.evidence.warning_codes,
            readiness_next_action=readiness_evaluation.evidence.next_action,
            ownership_state=reservation.state,
            ownership_symbol=ownership_symbol,
            ownership_owner=ownership_owner,
            ownership_reservation_id=reservation.reservation_id,
            ownership_expires_at=reservation.expires_at,
            ownership_release_pending=reservation.release_pending,
            intent_state=intent_truth.state,
            intent_id=intent_truth.intent_id,
            intent_symbol=intent_truth.symbol,
            intent_owner=intent_truth.owner,
            intent_reservation_id=intent_truth.reservation_id,
            intent_created_at=intent_truth.created_at,
            intent_expires_at=intent_truth.expires_at,
            intent_confirm_required=intent_truth.confirm_required,
            intent_terminal=intent_truth.terminal,
            operator_armed=control_truth.armed,
            operator_armed_by=control_truth.armed_by,
            operator_armed_at=control_truth.armed_at,
            operator_release_requested=control_truth.release_requested,
            operator_release_requested_by=control_truth.release_requested_by,
            operator_release_requested_at=control_truth.release_requested_at,
            operator_manual_hold=control_truth.manual_hold,
            controlled_confirm_stage=str(controlled_confirm_truth['stage']),
            controlled_confirm_required=bool(controlled_confirm_truth['confirm_required']),
            controlled_confirm_ready=bool(controlled_confirm_truth['confirm_ready']),
            controlled_confirm_submit_enabled=bool(controlled_confirm_truth['submit_enabled']),
            exchange_precheck_ready=precheck_evaluation.verdict.allowed,
            exchange_connectivity_ready=connectivity_evaluation.verdict.allowed,
            exchange=precheck_evaluation.capability.exchange,
            exchange_capability_enabled=precheck_evaluation.capability.enabled,
            exchange_symbol_supported=precheck_evaluation.symbol_rule is not None,
            exchange_primary_reason=None if precheck_evaluation.verdict.allowed else precheck_evaluation.verdict.code,
            exchange_normalized_qty=precheck_evaluation.normalized_qty,
            exchange_notional=precheck_evaluation.notional,
            connectivity_configured=connectivity_evaluation.truth.configured,
            connectivity_api_key_present=connectivity_evaluation.truth.api_key_present,
            connectivity_api_secret_present=connectivity_evaluation.truth.api_secret_present,
            connectivity_enabled=connectivity_evaluation.truth.connectivity_enabled,
            connectivity_health_status=connectivity_evaluation.truth.health_status,
            connectivity_ping_ok=connectivity_evaluation.truth.ping_ok,
            connectivity_ping_latency_ms=connectivity_evaluation.truth.ping_latency_ms,
            connectivity_account_read_allowed=connectivity_evaluation.truth.account_read_allowed,
            connectivity_account_type=connectivity_evaluation.truth.account_type,
            connectivity_checked_at=connectivity_evaluation.truth.checked_at,
            connectivity_source=connectivity_evaluation.truth.source,
            connectivity_primary_reason=(
                connectivity_evaluation.truth.blocker_code
                if connectivity_evaluation.truth.blocker_code is not None
                else (None if connectivity_evaluation.verdict.allowed else connectivity_evaluation.verdict.code)
            ),
        )

        diagnostics = {
            "request": {
                "action": request.action,
                "symbol": request.symbol,
                "strategy_id": request.strategy_id,
                "mode": request.mode,
                "requested_qty": request.requested_qty,
                "requested_by": request.requested_by,
                "state_version": request.state_version,
                "reference_price": request.reference_price,
            },
            "policy_code": policy_verdict.code,
            "risk_code": risk_verdict.code,
            "readiness_code": readiness_evaluation.verdict.code,
            "connectivity_code": connectivity_evaluation.verdict.code,
            "market_precheck_code": precheck_evaluation.verdict.code,
            "blocker_count": len(blockers),
            "primary_blocker_code": primary_blocker.code if primary_blocker is not None else None,
            "degraded_reasons": list(readiness_evaluation.degraded_state.reasons),
            "safe_state_active": readiness_evaluation.safe_state.active,
            "readiness_checked_at": readiness_evaluation.evidence.checked_at,
            "readiness_source": readiness_evaluation.evidence.source,
            "readiness_blocker_codes": list(readiness_evaluation.evidence.blocker_codes),
            "readiness_warning_codes": list(readiness_evaluation.evidence.warning_codes),
            "readiness_next_action": readiness_evaluation.evidence.next_action,
            "ownership_state": reservation.state,
            "ownership_symbol": ownership_symbol,
            "ownership_owner": ownership_owner,
            "ownership_reservation_id": reservation.reservation_id,
            "ownership_expires_at": reservation.expires_at,
            "ownership_release_pending": reservation.release_pending,
            "intent_state": intent_truth.state,
            "intent_id": intent_truth.intent_id,
            "intent_symbol": intent_truth.symbol,
            "intent_owner": intent_truth.owner,
            "intent_reservation_id": intent_truth.reservation_id,
            "intent_created_at": intent_truth.created_at,
            "intent_expires_at": intent_truth.expires_at,
            "intent_confirm_required": intent_truth.confirm_required,
            "intent_terminal": intent_truth.terminal,
            "operator_armed": control_truth.armed,
            "operator_armed_by": control_truth.armed_by,
            "operator_armed_at": control_truth.armed_at,
            "operator_release_requested": control_truth.release_requested,
            "operator_release_requested_by": control_truth.release_requested_by,
            "operator_release_requested_at": control_truth.release_requested_at,
            "operator_manual_hold": control_truth.manual_hold,
            "controlled_confirm_stage": controlled_confirm_truth["stage"],
            "controlled_confirm_required": controlled_confirm_truth["confirm_required"],
            "controlled_confirm_ready": controlled_confirm_truth["confirm_ready"],
            "controlled_confirm_submit_enabled": controlled_confirm_truth["submit_enabled"],
            "exchange": precheck_evaluation.capability.exchange,
            "exchange_notional": precheck_evaluation.notional,
            "exchange_normalized_qty": precheck_evaluation.normalized_qty,
            "connectivity_configured": connectivity_evaluation.truth.configured,
            "connectivity_api_key_present": connectivity_evaluation.truth.api_key_present,
            "connectivity_api_secret_present": connectivity_evaluation.truth.api_secret_present,
            "connectivity_enabled": connectivity_evaluation.truth.connectivity_enabled,
            "connectivity_health_status": connectivity_evaluation.truth.health_status,
            "connectivity_ping_ok": connectivity_evaluation.truth.ping_ok,
            "connectivity_ping_latency_ms": connectivity_evaluation.truth.ping_latency_ms,
            "connectivity_account_read_allowed": connectivity_evaluation.truth.account_read_allowed,
            "connectivity_account_type": connectivity_evaluation.truth.account_type,
            "connectivity_checked_at": connectivity_evaluation.truth.checked_at,
            "connectivity_source": connectivity_evaluation.truth.source,
        }

        if blockers:
            return ExecutionDecision(
                allowed=False,
                stage="execution_denied",
                blockers=blockers,
                why_not=why_not,
                diagnostics=diagnostics,
            )

        return ExecutionDecision(
            allowed=True,
            stage="execution_allowed",
            why_not=why_not,
            diagnostics=diagnostics,
        )