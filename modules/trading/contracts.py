"""Contracts for the trading bounded context."""

from __future__ import annotations

from typing import Protocol

from modules.risk.application.models import OwnershipSnapshot, ReadinessSnapshot
from modules.trading.application.models import (
    ExecutionDecision,
    ExecutionIntentTruth,
    ExecutionRequest,
    OperatorControlTruth,
)


class ServiceContract(Protocol):
    """Protocol for the canonical execution gate service."""

    def evaluate(
        self,
        request: ExecutionRequest,
        *,
        readiness: ReadinessSnapshot,
        ownership: OwnershipSnapshot,
        intent: ExecutionIntentTruth | None = None,
        operator_control: OperatorControlTruth | None = None,
    ) -> ExecutionDecision:
        ...