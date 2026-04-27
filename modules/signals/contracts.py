"""Contracts for signal intake bounded context."""

from __future__ import annotations

from typing import Protocol

from modules.signals.application.models import SignalIntakeResult, SignalSourceReadinessResult
from modules.signals.domain.models import SignalObservation


class SignalIntakeContract(Protocol):
    """Read-only contract for validating signal observations."""

    def ingest(self, observation: SignalObservation) -> SignalIntakeResult:
        """Validate signal observation and return accepted/degraded/rejected fate."""
        ...


class SignalSourceReadinessContract(Protocol):
    """Read-only contract for future signal source readiness surfaces."""

    def build_source_readiness(
        self,
        *,
        market_data_ok: bool,
        time_sync_ok: bool,
        primary_reason: str,
        primary_symbol: str,
        strategy_id: str | None = None,
    ) -> SignalSourceReadinessResult:
        """Build a no-authority readiness summary for future signal sources."""
        ...


class ServiceContract(SignalIntakeContract, SignalSourceReadinessContract, Protocol):
    """Backward-compatible service contract alias."""