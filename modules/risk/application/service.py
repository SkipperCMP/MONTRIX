"""Risk application service for the canonical execution gate."""

from __future__ import annotations

from modules.risk.application.models import (
    GateVerdict,
    OwnershipSnapshot,
    ReadinessEvaluation,
    ReadinessSnapshot,
)
from modules.risk.policies.service import evaluate_policy, evaluate_readiness, evaluate_risk
from modules.trading.application.models import ExecutionRequest


class Service:
    """Compose policy, risk, and readiness gates in canonical order."""

    def __init__(self, *, max_position_qty: float) -> None:
        self._max_position_qty = max_position_qty

    def evaluate(
        self,
        request: ExecutionRequest,
        *,
        readiness: ReadinessSnapshot,
        ownership: OwnershipSnapshot,
    ) -> tuple[GateVerdict, GateVerdict, ReadinessEvaluation]:
        policy_verdict = evaluate_policy(request)
        risk_verdict = evaluate_risk(
            request,
            ownership,
            max_position_qty=self._max_position_qty,
        )
        readiness_evaluation = evaluate_readiness(readiness)
        return policy_verdict, risk_verdict, readiness_evaluation