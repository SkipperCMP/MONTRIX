"""Contracts for intelligence bounded context."""

from __future__ import annotations

from typing import Protocol

from modules.intelligence.application.models import SignalMetricsResult
from modules.intelligence.context.models import MarketContextResult
from modules.intelligence.explanation.models import ExplanationInputsResult, IntelligenceAuditTrailResult, IntelligenceDiagnosticsResult, RankedOpportunityReadModelResult, SignalFateTrace
from modules.intelligence.scoring.models import OpportunityCandidateResult, OpportunityScore
from modules.signals.application.models import SignalIntakeResult


class SignalMetricsContract(Protocol):
    """Read-only contract for deriving shared signal metrics."""

    def derive_from_intake(self, intake: SignalIntakeResult) -> SignalMetricsResult:
        """Derive metric evidence without score/rank/execution authority."""
        ...


class OpportunityScoringContract(Protocol):
    """Read-only contract for deterministic opportunity scoring."""

    def score_from_metrics(self, metrics_result: SignalMetricsResult) -> OpportunityScore:
        """Derive deterministic score/rank bucket without recommendation authority."""
        ...


class OpportunityCandidateContract(Protocol):
    """Read-only contract for creating opportunity candidates from scores."""

    def candidate_from_score(self, score: OpportunityScore) -> OpportunityCandidateResult:
        """Create visible/suppressed candidate records without action authority."""
        ...


class SignalFateContract(Protocol):
    """Read-only contract for tracing signal fate across intelligence stages."""

    def trace_from_pipeline(
        self,
        intake: SignalIntakeResult,
        metrics_result: SignalMetricsResult,
        score: OpportunityScore,
        candidate_result: OpportunityCandidateResult,
    ) -> SignalFateTrace:
        """Connect observed/normalized/metrics/scored/candidate evidence without action authority."""
        ...


class MarketContextContract(Protocol):
    """Read-only contract for deriving compact market context from runtime truth."""

    def build_from_runtime(
        self,
        *,
        primary_market: dict[str, object] | None,
        market_data_ok: bool,
        time_sync_ok: bool,
        primary_reason: str,
        primary_symbol: str,
    ) -> MarketContextResult:
        """Build a read-only market context layer without action authority."""
        ...


class ExplanationInputsContract(Protocol):
    """Read-only contract for building explanation inputs from signal fate."""

    def build_from_fate(self, trace: SignalFateTrace) -> ExplanationInputsResult:
        """Create explain-ready facts without recommendation or action authority."""
        ...


class IntelligenceAuditTrailContract(Protocol):
    """Read-only contract for building audit trail records from explanation inputs."""

    def build_from_explanation(
        self,
        trace: SignalFateTrace,
        explanation_result: ExplanationInputsResult,
    ) -> IntelligenceAuditTrailResult:
        """Create audit-friendly records without recommendation or action authority."""
        ...


class RankedOpportunityReadModelContract(Protocol):
    """Read-only contract for building ranked opportunity read models."""

    def build_from_entries(
        self,
        entries: tuple[
            tuple[
                OpportunityCandidateResult,
                SignalFateTrace,
                ExplanationInputsResult,
                IntelligenceAuditTrailResult,
            ],
            ...,
        ],
    ) -> RankedOpportunityReadModelResult:
        """Create ranked opportunity rows without recommendation or action authority."""
        ...


class IntelligenceDiagnosticsContract(Protocol):
    """Read-only contract for building intelligence diagnostics."""

    def build_from_ranked_model(
        self,
        ranked_result: RankedOpportunityReadModelResult,
    ) -> IntelligenceDiagnosticsResult:
        """Create diagnostic summary without recommendation or action authority."""
        ...


class ServiceContract(SignalMetricsContract, MarketContextContract, Protocol):
    """Backward-compatible metrics service contract alias."""