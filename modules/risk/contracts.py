"""Contracts for the risk bounded context."""

from __future__ import annotations

from typing import Protocol

from modules.risk.application.models import (
    GateVerdict,
    OwnershipSnapshot,
    ReadinessEvaluation,
    ReadinessSnapshot,
)
from modules.trading.application.models import ExecutionRequest


class ServiceContract(Protocol):
    """Protocol for the canonical policy/risk/readiness evaluation service."""

    def evaluate(
        self,
        request: ExecutionRequest,
        *,
        readiness: ReadinessSnapshot,
        ownership: OwnershipSnapshot,
    ) -> tuple[GateVerdict, GateVerdict, ReadinessEvaluation]:
        ...