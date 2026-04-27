"""Signal fate and explanation-input models for read-only intelligence explainability."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


SIGNAL_FATE_STAGES: tuple[str, ...] = (
    'observed',
    'normalized',
    'metrics_ready',
    'scored',
    'candidate',
)

SIGNAL_FATE_FINAL_STATES: tuple[str, ...] = (
    'candidate_visible',
    'candidate_suppressed',
    'candidate_blocked',
    'signal_rejected',
    'incomplete',
)

EXPLANATION_FACT_KINDS: tuple[str, ...] = (
    'identity',
    'stage',
    'score',
    'candidate',
    'blocker',
    'warning',
    'final_state',
)


@dataclass(frozen=True, slots=True)
class SignalFateStep:
    """One read-only step in the observed signal fate chain."""

    stage: str
    status: str
    accepted: bool
    details: Mapping[str, object] = field(default_factory=dict)
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Fate steps are explain/audit evidence and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose step evidence without action authority."""

        return {
            'stage': self.stage,
            'status': self.status,
            'accepted': self.accepted,
            'details': dict(self.details),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class SignalFateTrace:
    """Read-only trace connecting signal intake, metrics, score and candidate fate."""

    signal_id: str
    symbol: str
    venue: str
    timeframe: str
    final_state: str
    steps: tuple[SignalFateStep, ...]
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Fate traces are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose signal fate without recommendation/action authority."""

        return {
            'signal_id': self.signal_id,
            'symbol': self.symbol,
            'venue': self.venue,
            'timeframe': self.timeframe,
            'final_state': self.final_state,
            'steps': tuple(step.to_read_model() for step in self.steps),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class ExplanationInputFact:
    """One explain-ready fact extracted from a read-only signal fate trace."""

    fact_id: str
    kind: str
    source_stage: str
    title: str
    summary: str
    evidence: Mapping[str, object] = field(default_factory=dict)
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Explanation facts are read-only evidence and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose explanation fact without recommendation/action authority."""

        return {
            'fact_id': self.fact_id,
            'kind': self.kind,
            'source_stage': self.source_stage,
            'title': self.title,
            'summary': self.summary,
            'evidence': dict(self.evidence),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class SignalExplanationInputs:
    """Read-only explanation-input packet derived from a signal fate trace."""

    signal_id: str
    symbol: str
    venue: str
    timeframe: str
    final_state: str
    primary_reason_code: str
    facts: tuple[ExplanationInputFact, ...]
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Explanation input packets are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose explanation inputs without recommendation/action authority."""

        return {
            'signal_id': self.signal_id,
            'symbol': self.symbol,
            'venue': self.venue,
            'timeframe': self.timeframe,
            'final_state': self.final_state,
            'primary_reason_code': self.primary_reason_code,
            'facts': tuple(fact.to_read_model() for fact in self.facts),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class ExplanationInputsResult:
    """Result of building read-only explanation inputs from a fate trace."""

    accepted: bool
    status: str
    explanation: SignalExplanationInputs | None
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Explanation input results are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose explanation result without recommendation/action authority."""

        return {
            'accepted': self.accepted,
            'status': self.status,
            'explanation': None if self.explanation is None else self.explanation.to_read_model(),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


INTELLIGENCE_AUDIT_RECORD_KINDS: tuple[str, ...] = (
    'fate_trace',
    'explanation_inputs',
    'authority_boundary',
)


@dataclass(frozen=True, slots=True)
class IntelligenceAuditRecord:
    """One read-only audit record for an intelligence decision step."""

    audit_id: str
    record_kind: str
    signal_id: str
    stage: str
    status: str
    final_state: str
    input_summary: Mapping[str, object] = field(default_factory=dict)
    output_summary: Mapping[str, object] = field(default_factory=dict)
    primary_reason_code: str = ''
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Audit records are read-only evidence and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose audit evidence without recommendation/action authority."""

        return {
            'audit_id': self.audit_id,
            'record_kind': self.record_kind,
            'signal_id': self.signal_id,
            'stage': self.stage,
            'status': self.status,
            'final_state': self.final_state,
            'input_summary': dict(self.input_summary),
            'output_summary': dict(self.output_summary),
            'primary_reason_code': self.primary_reason_code,
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class IntelligenceAuditTrail:
    """Read-only audit trail for a signal intelligence pipeline result."""

    signal_id: str
    symbol: str
    venue: str
    timeframe: str
    final_state: str
    primary_reason_code: str
    records: tuple[IntelligenceAuditRecord, ...]
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Audit trails are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose audit trail without recommendation/action authority."""

        return {
            'signal_id': self.signal_id,
            'symbol': self.symbol,
            'venue': self.venue,
            'timeframe': self.timeframe,
            'final_state': self.final_state,
            'primary_reason_code': self.primary_reason_code,
            'records': tuple(record.to_read_model() for record in self.records),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class IntelligenceAuditTrailResult:
    """Result of building a read-only intelligence audit trail."""

    accepted: bool
    status: str
    audit_trail: IntelligenceAuditTrail | None
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Audit trail results are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose audit result without recommendation/action authority."""

        return {
            'accepted': self.accepted,
            'status': self.status,
            'audit_trail': None if self.audit_trail is None else self.audit_trail.to_read_model(),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


RANKED_OPPORTUNITY_SECTIONS: tuple[str, ...] = (
    'priority',
    'review',
    'watch',
    'suppressed',
    'blocked',
)


@dataclass(frozen=True, slots=True)
class RankedOpportunityItem:
    """One read-only ranked opportunity row for operator guidance surfaces."""

    item_id: str
    section: str
    candidate_id: str
    signal_id: str
    symbol: str
    venue: str
    timeframe: str
    score: float
    rank_bucket: str
    candidate_state: str
    visibility: str
    final_state: str
    primary_reason_code: str
    audit_record_count: int
    explanation_fact_count: int
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Ranked opportunity items are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose ranked item without recommendation/action authority."""

        return {
            'item_id': self.item_id,
            'section': self.section,
            'candidate_id': self.candidate_id,
            'signal_id': self.signal_id,
            'symbol': self.symbol,
            'venue': self.venue,
            'timeframe': self.timeframe,
            'score': float(self.score),
            'rank_bucket': self.rank_bucket,
            'candidate_state': self.candidate_state,
            'visibility': self.visibility,
            'final_state': self.final_state,
            'primary_reason_code': self.primary_reason_code,
            'audit_record_count': int(self.audit_record_count),
            'explanation_fact_count': int(self.explanation_fact_count),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class RankedOpportunityReadModel:
    """Read-only ranked opportunity surface model for future operator views."""

    items: tuple[RankedOpportunityItem, ...]
    section_counts: Mapping[str, int] = field(default_factory=dict)
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Ranked opportunity read models are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose ranked opportunities without recommendation/action authority."""

        return {
            'items': tuple(item.to_read_model() for item in self.items),
            'section_counts': dict(self.section_counts),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class RankedOpportunityReadModelResult:
    """Result of building a ranked read-only opportunity model."""

    accepted: bool
    status: str
    read_model: RankedOpportunityReadModel | None
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Ranked read-model results are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose ranked read-model result without recommendation/action authority."""

        return {
            'accepted': self.accepted,
            'status': self.status,
            'read_model': None if self.read_model is None else self.read_model.to_read_model(),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


RECOMMENDATION_CONTEXT_STATUSES: tuple[str, ...] = (
    'contract_ready',
    'blocked',
)


@dataclass(frozen=True, slots=True)
class RecommendationContractRule:
    """One read-only rule describing what recommendation context may and may not do."""

    rule_id: str
    label: str
    status: str
    detail: str
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Recommendation contract rules are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose the rule without action authority."""

        return {
            'rule_id': self.rule_id,
            'label': self.label,
            'status': self.status,
            'detail': self.detail,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class RecommendationContextContract:
    """Read-only contract for future recommendation context, not a trade recommendation."""

    status: str
    primary_reason: str
    context_kind: str
    allowed_inputs: tuple[str, ...]
    forbidden_outputs: tuple[str, ...]
    rules: tuple[RecommendationContractRule, ...]
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Recommendation context contracts are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose recommendation context contract without creating a recommendation."""

        return {
            'status': self.status,
            'primary_reason': self.primary_reason,
            'context_kind': self.context_kind,
            'allowed_inputs': tuple(self.allowed_inputs),
            'forbidden_outputs': tuple(self.forbidden_outputs),
            'rules': tuple(rule.to_read_model() for rule in self.rules),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class RecommendationContextContractResult:
    """Result of building the read-only recommendation context contract."""

    accepted: bool
    status: str
    contract: RecommendationContextContract | None
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Recommendation context contract results cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose contract result without recommendation/action authority."""

        return {
            'accepted': self.accepted,
            'status': self.status,
            'contract': None if self.contract is None else self.contract.to_read_model(),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


INTELLIGENCE_DIAGNOSTIC_HEALTH_STATUSES: tuple[str, ...] = (
    'green',
    'yellow',
    'red',
)


@dataclass(frozen=True, slots=True)
class IntelligenceDiagnosticReason:
    """Aggregated blocker/warning reason for intelligence diagnostics."""

    code: str
    count: int
    kind: str
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Diagnostic reasons are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose diagnostic reason without recommendation/action authority."""

        return {
            'code': self.code,
            'count': int(self.count),
            'kind': self.kind,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class IntelligenceDiagnostics:
    """Read-only health summary for the intelligence opportunity pipeline."""

    health_status: str
    total_items: int
    section_counts: Mapping[str, int] = field(default_factory=dict)
    visible_count: int = 0
    suppressed_count: int = 0
    blocked_count: int = 0
    audit_record_total: int = 0
    explanation_fact_total: int = 0
    top_blockers: tuple[IntelligenceDiagnosticReason, ...] = ()
    top_warnings: tuple[IntelligenceDiagnosticReason, ...] = ()
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Diagnostics are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose diagnostics without recommendation/action authority."""

        return {
            'health_status': self.health_status,
            'total_items': int(self.total_items),
            'section_counts': dict(self.section_counts),
            'visible_count': int(self.visible_count),
            'suppressed_count': int(self.suppressed_count),
            'blocked_count': int(self.blocked_count),
            'audit_record_total': int(self.audit_record_total),
            'explanation_fact_total': int(self.explanation_fact_total),
            'top_blockers': tuple(reason.to_read_model() for reason in self.top_blockers),
            'top_warnings': tuple(reason.to_read_model() for reason in self.top_warnings),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class IntelligenceDiagnosticsResult:
    """Result of building read-only intelligence diagnostics."""

    accepted: bool
    status: str
    diagnostics: IntelligenceDiagnostics | None
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Diagnostic results are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose diagnostics result without recommendation/action authority."""

        return {
            'accepted': self.accepted,
            'status': self.status,
            'diagnostics': None if self.diagnostics is None else self.diagnostics.to_read_model(),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }
