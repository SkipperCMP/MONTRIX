"""Baseline policy, risk, and readiness evaluations for MONTRIX v0.2.x."""

from __future__ import annotations

from modules.risk.application.models import (
    DegradedStateTruth,
    GateVerdict,
    OwnershipSnapshot,
    ReadinessEvaluation,
    ReadinessEvidenceItem,
    ReadinessEvidencePackage,
    ReadinessSnapshot,
    SafeStateTruth,
)
from modules.trading.application.models import ExecutionRequest

SUPPORTED_ACTIONS = {"buy", "sell", "close"}
SUPPORTED_MODES = {"manual", "assisted", "bounded_auto"}
RISK_REASON_REGISTRY: dict[str, str] = {
    "POLICY_UNSUPPORTED_ACTION": "Действие не входит в разрешённый baseline execution contract.",
    "POLICY_UNSUPPORTED_MODE": "Execution mode не разрешён в baseline policy contract.",
    "RISK_INVALID_QUANTITY": "Количество должно быть строго положительным.",
    "RISK_MAX_POSITION_EXCEEDED": "Запрошенный объём превышает baseline risk limit.",
    "RISK_OWNERSHIP_CONFLICT": "По инструменту уже есть активный владелец позиции.",
    "RISK_RESERVATION_CONFLICT": "По инструменту уже существует активная reservation другим strategy owner.",
    "RISK_RELEASE_REQUIRED": "Перед новым execution path требуется release существующей reservation.",
    "READINESS_RUNTIME_NOT_READY": "Runtime не находится в execution-ready состоянии.",
    "READINESS_MARKET_STALE": "Market data stale; execution запрещён fail-closed.",
    "READINESS_PORTFOLIO_UNSYNCED": "Portfolio truth не синхронизирован с execution path.",
    "READINESS_SAFE_MODE": "SAFE MODE активен; execution запрещён.",
    "READINESS_MARKET_AGING": "Market data ещё допустимы, но freshness уже близка к границе.",
    "READINESS_PORTFOLIO_AGING": "Portfolio truth ещё допустим, но sync age уже близок к границе.",
}

MARKET_DATA_WARNING_AGE_SEC = 15.0
PORTFOLIO_WARNING_AGE_SEC = 30.0


def evaluate_policy(request: ExecutionRequest) -> GateVerdict:
    """Validate the baseline action/mode policy contract."""

    if request.action not in SUPPORTED_ACTIONS:
        return GateVerdict(
            allowed=False,
            code="POLICY_UNSUPPORTED_ACTION",
            scope="policy",
            message=RISK_REASON_REGISTRY["POLICY_UNSUPPORTED_ACTION"],
        )

    if request.mode not in SUPPORTED_MODES:
        return GateVerdict(
            allowed=False,
            code="POLICY_UNSUPPORTED_MODE",
            scope="policy",
            message=RISK_REASON_REGISTRY["POLICY_UNSUPPORTED_MODE"],
        )

    return GateVerdict(allowed=True, code="POLICY_ALLOW", scope="policy", message="policy allow")


def evaluate_risk(
    request: ExecutionRequest,
    ownership: OwnershipSnapshot,
    *,
    max_position_qty: float,
) -> GateVerdict:
    """Apply baseline risk constraints and ownership arbitration."""

    if request.requested_qty <= 0:
        return GateVerdict(
            allowed=False,
            code="RISK_INVALID_QUANTITY",
            scope="risk",
            message=RISK_REASON_REGISTRY["RISK_INVALID_QUANTITY"],
        )

    if request.requested_qty > max_position_qty:
        return GateVerdict(
            allowed=False,
            code="RISK_MAX_POSITION_EXCEEDED",
            scope="risk",
            message=RISK_REASON_REGISTRY["RISK_MAX_POSITION_EXCEEDED"],
        )

    if (
        ownership.active_symbol == request.symbol
        and ownership.active_owner is not None
        and ownership.active_owner != request.strategy_id
    ):
        return GateVerdict(
            allowed=False,
            code="RISK_OWNERSHIP_CONFLICT",
            scope="risk",
            message=RISK_REASON_REGISTRY["RISK_OWNERSHIP_CONFLICT"],
        )

    reservation = ownership.reservation
    if (
        reservation.state in {"RESERVED", "ACTIVE"}
        and reservation.symbol == request.symbol
        and reservation.owner is not None
        and reservation.owner != request.strategy_id
    ):
        return GateVerdict(
            allowed=False,
            code="RISK_RESERVATION_CONFLICT",
            scope="risk",
            message=RISK_REASON_REGISTRY["RISK_RESERVATION_CONFLICT"],
        )

    if (
        reservation.release_pending
        and reservation.symbol == request.symbol
        and reservation.owner == request.strategy_id
    ):
        return GateVerdict(
            allowed=False,
            code="RISK_RELEASE_REQUIRED",
            scope="risk",
            message=RISK_REASON_REGISTRY["RISK_RELEASE_REQUIRED"],
        )

    return GateVerdict(allowed=True, code="RISK_ALLOW", scope="risk", message="risk allow")


def _build_degraded_state(snapshot: ReadinessSnapshot) -> DegradedStateTruth:
    """Build degraded-state truth from canonical readiness booleans."""

    reasons: list[str] = []

    if not snapshot.runtime_ready:
        reasons.append("runtime_not_ready")

    if not snapshot.market_data_fresh:
        reasons.append("market_data_stale")

    if not snapshot.portfolio_synced:
        reasons.append("portfolio_unsynced")

    return DegradedStateTruth(active=bool(reasons), reasons=tuple(reasons))


def _build_safe_state(snapshot: ReadinessSnapshot) -> SafeStateTruth:
    """Build safe-state truth from readiness input."""

    if snapshot.safe_mode_active:
        return SafeStateTruth(
            active=True,
            code="READINESS_SAFE_MODE",
            message=RISK_REASON_REGISTRY["READINESS_SAFE_MODE"],
        )

    return SafeStateTruth()


def _runtime_item(snapshot: ReadinessSnapshot) -> ReadinessEvidenceItem:
    if snapshot.runtime_ready:
        return ReadinessEvidenceItem(
            key="runtime",
            status="READY",
            checked_at=snapshot.evidence_checked_at,
            source=snapshot.evidence_source,
            blocking=False,
            code=None,
            message="Runtime readiness подтверждён.",
        )

    return ReadinessEvidenceItem(
        key="runtime",
        status="BLOCKED",
        checked_at=snapshot.evidence_checked_at,
        source=snapshot.evidence_source,
        blocking=True,
        code="READINESS_RUNTIME_NOT_READY",
        message=RISK_REASON_REGISTRY["READINESS_RUNTIME_NOT_READY"],
        remediation="Проверить bootstrap/runtime health перед новым execution path.",
    )


def _market_item(snapshot: ReadinessSnapshot) -> ReadinessEvidenceItem:
    if not snapshot.market_data_fresh:
        return ReadinessEvidenceItem(
            key="market_data",
            status="BLOCKED",
            checked_at=snapshot.evidence_checked_at,
            source=snapshot.evidence_source,
            blocking=True,
            code="READINESS_MARKET_STALE",
            message=RISK_REASON_REGISTRY["READINESS_MARKET_STALE"],
            remediation="Обновить market data и подтвердить freshness перед execution.",
            age_sec=snapshot.market_data_age_sec,
        )

    if snapshot.market_data_age_sec >= MARKET_DATA_WARNING_AGE_SEC:
        return ReadinessEvidenceItem(
            key="market_data",
            status="WARNING",
            checked_at=snapshot.evidence_checked_at,
            source=snapshot.evidence_source,
            blocking=False,
            code="READINESS_MARKET_AGING",
            message=RISK_REASON_REGISTRY["READINESS_MARKET_AGING"],
            remediation="Желательно обновить market data, пока freshness ещё не потеряна.",
            age_sec=snapshot.market_data_age_sec,
        )

    return ReadinessEvidenceItem(
        key="market_data",
        status="READY",
        checked_at=snapshot.evidence_checked_at,
        source=snapshot.evidence_source,
        blocking=False,
        code=None,
        message="Market data freshness подтверждена.",
        age_sec=snapshot.market_data_age_sec,
    )


def _portfolio_item(snapshot: ReadinessSnapshot) -> ReadinessEvidenceItem:
    if not snapshot.portfolio_synced:
        return ReadinessEvidenceItem(
            key="portfolio",
            status="BLOCKED",
            checked_at=snapshot.evidence_checked_at,
            source=snapshot.evidence_source,
            blocking=True,
            code="READINESS_PORTFOLIO_UNSYNCED",
            message=RISK_REASON_REGISTRY["READINESS_PORTFOLIO_UNSYNCED"],
            remediation="Пересинхронизировать portfolio truth перед execution.",
            age_sec=snapshot.portfolio_sync_age_sec,
        )

    if snapshot.portfolio_sync_age_sec >= PORTFOLIO_WARNING_AGE_SEC:
        return ReadinessEvidenceItem(
            key="portfolio",
            status="WARNING",
            checked_at=snapshot.evidence_checked_at,
            source=snapshot.evidence_source,
            blocking=False,
            code="READINESS_PORTFOLIO_AGING",
            message=RISK_REASON_REGISTRY["READINESS_PORTFOLIO_AGING"],
            remediation="Желательно обновить portfolio sync evidence.",
            age_sec=snapshot.portfolio_sync_age_sec,
        )

    return ReadinessEvidenceItem(
        key="portfolio",
        status="READY",
        checked_at=snapshot.evidence_checked_at,
        source=snapshot.evidence_source,
        blocking=False,
        code=None,
        message="Portfolio sync подтверждён.",
        age_sec=snapshot.portfolio_sync_age_sec,
    )


def _safe_mode_item(snapshot: ReadinessSnapshot) -> ReadinessEvidenceItem:
    if snapshot.safe_mode_active:
        return ReadinessEvidenceItem(
            key="safe_mode",
            status="BLOCKED",
            checked_at=snapshot.evidence_checked_at,
            source=snapshot.evidence_source,
            blocking=True,
            code="READINESS_SAFE_MODE",
            message=RISK_REASON_REGISTRY["READINESS_SAFE_MODE"],
            remediation="Снять SAFE MODE только после проверки readiness gates оператором.",
        )

    return ReadinessEvidenceItem(
        key="safe_mode",
        status="READY",
        checked_at=snapshot.evidence_checked_at,
        source=snapshot.evidence_source,
        blocking=False,
        code=None,
        message="SAFE MODE не активирован.",
    )


def _build_readiness_evidence(snapshot: ReadinessSnapshot) -> ReadinessEvidencePackage:
    items = (
        _runtime_item(snapshot),
        _market_item(snapshot),
        _portfolio_item(snapshot),
        _safe_mode_item(snapshot),
    )
    blocker_codes = tuple(item.code for item in items if item.blocking and item.code is not None)
    warning_codes = tuple(
        item.code for item in items if not item.blocking and item.status == "WARNING" and item.code is not None
    )

    if blocker_codes:
        first = blocker_codes[0]
        next_action = {
            "READINESS_RUNTIME_NOT_READY": "Проверить runtime/bootstrap readiness перед новым execution path.",
            "READINESS_MARKET_STALE": "Обновить market data и повторно собрать readiness evidence.",
            "READINESS_PORTFOLIO_UNSYNCED": "Пересинхронизировать portfolio truth и повторить readiness gate.",
            "READINESS_SAFE_MODE": "Оставить execution заблокированным, пока SAFE MODE не будет снят оператором.",
        }.get(first, "Устранить главный readiness blocker перед execution.")
    elif warning_codes:
        next_action = "Readiness допускает execution, но evidence желательно обновить перед первым real запуском."
    else:
        next_action = "Readiness evidence complete."

    return ReadinessEvidencePackage(
        checked_at=snapshot.evidence_checked_at,
        source=snapshot.evidence_source,
        items=items,
        blocker_codes=blocker_codes,
        warning_codes=warning_codes,
        next_action=next_action,
    )


def evaluate_readiness(snapshot: ReadinessSnapshot) -> ReadinessEvaluation:
    """Fail-closed readiness checks plus typed safe/degraded truth."""

    safe_state = _build_safe_state(snapshot)
    degraded_state = _build_degraded_state(snapshot)
    evidence = _build_readiness_evidence(snapshot)

    if not snapshot.runtime_ready:
        verdict = GateVerdict(
            allowed=False,
            code="READINESS_RUNTIME_NOT_READY",
            scope="readiness",
            message=RISK_REASON_REGISTRY["READINESS_RUNTIME_NOT_READY"],
        )
    elif not snapshot.market_data_fresh:
        verdict = GateVerdict(
            allowed=False,
            code="READINESS_MARKET_STALE",
            scope="readiness",
            message=RISK_REASON_REGISTRY["READINESS_MARKET_STALE"],
        )
    elif not snapshot.portfolio_synced:
        verdict = GateVerdict(
            allowed=False,
            code="READINESS_PORTFOLIO_UNSYNCED",
            scope="readiness",
            message=RISK_REASON_REGISTRY["READINESS_PORTFOLIO_UNSYNCED"],
        )
    elif snapshot.safe_mode_active:
        verdict = GateVerdict(
            allowed=False,
            code="READINESS_SAFE_MODE",
            scope="readiness",
            message=RISK_REASON_REGISTRY["READINESS_SAFE_MODE"],
        )
    else:
        verdict = GateVerdict(
            allowed=True,
            code="READINESS_ALLOW",
            scope="readiness",
            message="readiness allow",
        )

    return ReadinessEvaluation(
        verdict=verdict,
        safe_state=safe_state,
        degraded_state=degraded_state,
        runtime_ready=snapshot.runtime_ready,
        market_data_fresh=snapshot.market_data_fresh,
        portfolio_synced=snapshot.portfolio_synced,
        evidence=evidence,
    )