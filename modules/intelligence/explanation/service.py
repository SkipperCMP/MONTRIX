"""Read-only signal fate and explanation-input services."""

from __future__ import annotations

from modules.intelligence.application.models import SignalMetricsResult
from modules.intelligence.explanation.models import (
    EXPLANATION_FACT_KINDS,
    INTELLIGENCE_AUDIT_RECORD_KINDS,
    INTELLIGENCE_DIAGNOSTIC_HEALTH_STATUSES,
    RANKED_OPPORTUNITY_SECTIONS,
    SIGNAL_FATE_FINAL_STATES,
    SIGNAL_FATE_STAGES,
    ExplanationInputFact,
    ExplanationInputsResult,
    IntelligenceAuditRecord,
    IntelligenceAuditTrail,
    IntelligenceAuditTrailResult,
    IntelligenceDiagnosticReason,
    IntelligenceDiagnostics,
    IntelligenceDiagnosticsResult,
    RecommendationContextContract,
    RecommendationContextContractResult,
    RecommendationContractRule,
    RankedOpportunityItem,
    RankedOpportunityReadModel,
    RankedOpportunityReadModelResult,
    SignalExplanationInputs,
    SignalFateStep,
    SignalFateTrace,
)
from modules.intelligence.scoring.models import OpportunityCandidateResult, OpportunityScore
from modules.signals.application.models import SignalIntakeResult
from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


def _unique(values: tuple[str, ...] | list[str]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(values))


def _identity_from_pipeline(
    intake: SignalIntakeResult,
    metrics_result: SignalMetricsResult,
    score: OpportunityScore,
    candidate_result: OpportunityCandidateResult,
) -> tuple[str, str, str, str]:
    if candidate_result.candidate is not None:
        candidate = candidate_result.candidate
        return candidate.signal_id, candidate.symbol, candidate.venue, candidate.timeframe
    if score.signal_id:
        return score.signal_id, score.symbol, score.venue, score.timeframe
    if metrics_result.metrics is not None:
        metrics = metrics_result.metrics
        return metrics.signal_id, metrics.symbol, metrics.venue, metrics.timeframe
    if intake.observation is not None:
        observation = intake.observation
        return observation.signal_id, observation.symbol, observation.venue, observation.timeframe
    if intake.normalization is not None and intake.normalization.normalized_observation is not None:
        observation = intake.normalization.normalized_observation
        return observation.signal_id, observation.symbol, observation.venue, observation.timeframe
    return '', '', '', ''


def _final_state(candidate_result: OpportunityCandidateResult, intake: SignalIntakeResult) -> str:
    if candidate_result.accepted and candidate_result.candidate is not None:
        return 'candidate_visible'
    if candidate_result.status == 'suppressed':
        return 'candidate_suppressed'
    if candidate_result.status == 'blocked' or candidate_result.blockers:
        return 'candidate_blocked'
    if not intake.accepted:
        return 'signal_rejected'
    return 'incomplete'


def _primary_reason_code(trace: SignalFateTrace) -> str:
    if trace.blockers:
        return trace.blockers[0]
    if trace.warnings:
        return trace.warnings[0]
    return trace.final_state.upper()


def _fact_id(trace: SignalFateTrace, kind: str, suffix: str) -> str:
    signal_id = trace.signal_id or 'unknown_signal'
    return f'explain:{signal_id}:{kind}:{suffix}'


def _audit_id(trace: SignalFateTrace, record_kind: str, suffix: str) -> str:
    signal_id = trace.signal_id or 'unknown_signal'
    return f'audit:{signal_id}:{record_kind}:{suffix}'


def _ranked_item_id(signal_id: str, section: str) -> str:
    normalized_signal_id = signal_id or 'unknown_signal'
    return f'ranked:{section}:{normalized_signal_id}'


def _score_from_trace(trace: SignalFateTrace) -> float:
    for step in trace.steps:
        if step.stage == 'scored':
            raw_score = step.details.get('score', 0.0)
            if isinstance(raw_score, (int, float)):
                return float(raw_score)
    return 0.0


def _rank_bucket_from_trace(trace: SignalFateTrace) -> str:
    for step in trace.steps:
        if step.stage == 'scored':
            raw_bucket = step.details.get('rank_bucket', 'ignore')
            if isinstance(raw_bucket, str) and raw_bucket:
                return raw_bucket
    return 'ignore'


def _candidate_identity(trace: SignalFateTrace) -> tuple[str, str, str, str, str]:
    signal_id = trace.signal_id
    symbol = trace.symbol
    venue = trace.venue
    timeframe = trace.timeframe
    candidate_id = f'candidate:{signal_id}:{symbol}:{venue}:{timeframe}'
    for step in trace.steps:
        if step.stage == 'candidate':
            raw_candidate_id = step.details.get('candidate_id')
            if isinstance(raw_candidate_id, str) and raw_candidate_id:
                candidate_id = raw_candidate_id
    return candidate_id, signal_id, symbol, venue, timeframe


def _section_from_trace(trace: SignalFateTrace) -> str:
    if trace.final_state == 'candidate_blocked':
        return 'blocked'
    if trace.final_state == 'candidate_suppressed':
        return 'suppressed'
    bucket = _rank_bucket_from_trace(trace)
    if bucket in {'priority', 'review', 'watch'}:
        return bucket
    return 'suppressed'


def _candidate_state_from_trace(trace: SignalFateTrace) -> str:
    for step in trace.steps:
        if step.stage == 'candidate':
            raw_state = step.details.get('candidate_state')
            if isinstance(raw_state, str) and raw_state:
                return raw_state
    if trace.final_state == 'candidate_blocked':
        return 'blocked'
    if trace.final_state == 'candidate_suppressed':
        return 'suppressed'
    return 'suppressed'


def _visibility_from_trace(trace: SignalFateTrace) -> str:
    for step in trace.steps:
        if step.stage == 'candidate':
            raw_visibility = step.details.get('visibility')
            if isinstance(raw_visibility, str) and raw_visibility:
                return raw_visibility
    if trace.final_state == 'candidate_visible':
        return 'visible'
    return 'hidden'


def _explanation_fact_count(explanation_result: ExplanationInputsResult) -> int:
    if explanation_result.explanation is None:
        return 0
    return len(explanation_result.explanation.facts)


def _audit_record_count(audit_result: IntelligenceAuditTrailResult) -> int:
    if audit_result.audit_trail is None:
        return 0
    return len(audit_result.audit_trail.records)


def _rank_sort_key(item: RankedOpportunityItem) -> tuple[int, float, str]:
    section_order = {
        'priority': 0,
        'review': 1,
        'watch': 2,
        'suppressed': 3,
        'blocked': 4,
    }
    return (section_order.get(item.section, 99), -float(item.score), item.signal_id)


def _reason_counts(values: tuple[str, ...] | list[str], kind: str) -> tuple[IntelligenceDiagnosticReason, ...]:
    counts: dict[str, int] = {}
    for value in values:
        if not value:
            continue
        counts[value] = counts.get(value, 0) + 1
    return tuple(
        IntelligenceDiagnosticReason(code=code, count=count, kind=kind)
        for code, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:5]
    )


def _diagnostic_health_status(blocked_count: int, suppressed_count: int, warnings: tuple[str, ...]) -> str:
    if blocked_count > 0:
        return 'red'
    if suppressed_count > 0 or warnings:
        return 'yellow'
    return 'green'


class SignalFateService:
    """Build an explainable signal fate trace from the read-only intelligence chain."""

    def trace_from_pipeline(
        self,
        intake: SignalIntakeResult,
        metrics_result: SignalMetricsResult,
        score: OpportunityScore,
        candidate_result: OpportunityCandidateResult,
    ) -> SignalFateTrace:
        """Connect observed → normalized → metrics → scored → candidate without authority."""

        blockers: list[str] = []
        warnings: list[str] = []

        if intake.authority != SIGNAL_AUTHORITY_NONE or intake.has_execution_authority:
            blockers.append('SIGNAL_FATE_INTAKE_AUTHORITY_FORBIDDEN')
        if metrics_result.authority != SIGNAL_AUTHORITY_NONE or metrics_result.has_execution_authority:
            blockers.append('SIGNAL_FATE_METRICS_AUTHORITY_FORBIDDEN')
        if score.authority != SIGNAL_AUTHORITY_NONE or score.has_execution_authority:
            blockers.append('SIGNAL_FATE_SCORE_AUTHORITY_FORBIDDEN')
        if candidate_result.authority != SIGNAL_AUTHORITY_NONE or candidate_result.has_execution_authority:
            blockers.append('SIGNAL_FATE_CANDIDATE_AUTHORITY_FORBIDDEN')

        observed_step = SignalFateStep(
            stage='observed',
            status=intake.status,
            accepted=intake.accepted,
            details={
                'freshness_status': intake.freshness_status,
                'has_signal': intake.observation is not None,
            },
            blockers=tuple(intake.blockers),
            warnings=tuple(intake.warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        normalized_details: dict[str, object] = {}
        normalized_status = 'missing'
        normalized_accepted = False
        normalized_blockers: tuple[str, ...] = ()
        normalized_warnings: tuple[str, ...] = ()
        if intake.normalization is not None:
            normalization = intake.normalization
            normalized_status = normalization.status
            normalized_accepted = normalization.accepted
            normalized_details = {
                'freshness_status': normalization.freshness_status,
                'lag_seconds': normalization.lag_seconds,
                'normalized_fields': tuple(normalization.normalized_fields),
            }
            normalized_blockers = tuple(normalization.blockers)
            normalized_warnings = tuple(normalization.warnings)

        normalized_step = SignalFateStep(
            stage='normalized',
            status=normalized_status,
            accepted=normalized_accepted,
            details=normalized_details,
            blockers=normalized_blockers,
            warnings=normalized_warnings,
            authority=SIGNAL_AUTHORITY_NONE,
        )

        metrics_step = SignalFateStep(
            stage='metrics_ready',
            status=metrics_result.status,
            accepted=metrics_result.accepted,
            details={'has_metrics': metrics_result.metrics is not None},
            blockers=tuple(metrics_result.blockers),
            warnings=tuple(metrics_result.warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        scored_step = SignalFateStep(
            stage='scored',
            status=score.rank_bucket,
            accepted=not score.blockers,
            details={
                'score': float(score.score),
                'rank_bucket': score.rank_bucket,
                'contribution_keys': tuple(dict(score.contributions).keys()),
            },
            blockers=tuple(score.blockers),
            warnings=tuple(score.warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        candidate_details: dict[str, object] = {
            'has_candidate': candidate_result.candidate is not None,
        }
        if candidate_result.candidate is not None:
            candidate_details.update(
                {
                    'candidate_id': candidate_result.candidate.candidate_id,
                    'candidate_state': candidate_result.candidate.candidate_state,
                    'visibility': candidate_result.candidate.visibility,
                }
            )

        candidate_step = SignalFateStep(
            stage='candidate',
            status=candidate_result.status,
            accepted=candidate_result.accepted,
            details=candidate_details,
            blockers=tuple(candidate_result.blockers),
            warnings=tuple(candidate_result.warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        steps = (observed_step, normalized_step, metrics_step, scored_step, candidate_step)
        for step in steps:
            if step.stage not in SIGNAL_FATE_STAGES:
                blockers.append('SIGNAL_FATE_STAGE_UNKNOWN')
            warnings.extend(step.warnings)
            blockers.extend(step.blockers)

        final_state = _final_state(candidate_result, intake)
        if final_state not in SIGNAL_FATE_FINAL_STATES:
            blockers.append('SIGNAL_FATE_FINAL_STATE_UNKNOWN')
            final_state = 'incomplete'

        signal_id, symbol, venue, timeframe = _identity_from_pipeline(
            intake,
            metrics_result,
            score,
            candidate_result,
        )

        return SignalFateTrace(
            signal_id=signal_id,
            symbol=symbol,
            venue=venue,
            timeframe=timeframe,
            final_state=final_state,
            steps=steps,
            blockers=_unique(blockers),
            warnings=_unique(warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )


class ExplanationInputsService:
    """Build read-only explanation inputs from a signal fate trace."""

    def build_from_fate(self, trace: SignalFateTrace) -> ExplanationInputsResult:
        """Create explain-ready facts without recommendations or action authority."""

        blockers: list[str] = list(trace.blockers)
        warnings: list[str] = list(trace.warnings)
        authority_blockers: list[str] = []

        if trace.authority != SIGNAL_AUTHORITY_NONE or trace.has_execution_authority:
            authority_blockers.append('EXPLANATION_INPUTS_AUTHORITY_FORBIDDEN')

        facts: list[ExplanationInputFact] = [
            ExplanationInputFact(
                fact_id=_fact_id(trace, 'identity', 'scope'),
                kind='identity',
                source_stage='observed',
                title='Signal scope',
                summary='Signal identity and market scope prepared for explanation.',
                evidence={
                    'signal_id': trace.signal_id,
                    'symbol': trace.symbol,
                    'venue': trace.venue,
                    'timeframe': trace.timeframe,
                },
                authority=SIGNAL_AUTHORITY_NONE,
            ),
            ExplanationInputFact(
                fact_id=_fact_id(trace, 'final_state', trace.final_state),
                kind='final_state',
                source_stage='candidate',
                title='Final signal fate',
                summary=f'Signal final state is {trace.final_state}.',
                evidence={'final_state': trace.final_state},
                blockers=tuple(trace.blockers),
                warnings=tuple(trace.warnings),
                authority=SIGNAL_AUTHORITY_NONE,
            ),
        ]

        for step in trace.steps:
            if step.authority != SIGNAL_AUTHORITY_NONE or step.has_execution_authority:
                authority_blockers.append('EXPLANATION_INPUTS_STEP_AUTHORITY_FORBIDDEN')
            facts.append(
                ExplanationInputFact(
                    fact_id=_fact_id(trace, 'stage', step.stage),
                    kind='stage',
                    source_stage=step.stage,
                    title=f'Stage {step.stage}',
                    summary=f'{step.stage} finished with status {step.status}.',
                    evidence={
                        'status': step.status,
                        'accepted': step.accepted,
                        'details': dict(step.details),
                    },
                    blockers=tuple(step.blockers),
                    warnings=tuple(step.warnings),
                    authority=SIGNAL_AUTHORITY_NONE,
                )
            )
            for blocker in step.blockers:
                facts.append(
                    ExplanationInputFact(
                        fact_id=_fact_id(trace, 'blocker', f'{step.stage}:{blocker}'),
                        kind='blocker',
                        source_stage=step.stage,
                        title='Blocking reason',
                        summary=f'{step.stage} reported blocker {blocker}.',
                        evidence={'blocker': blocker, 'stage': step.stage, 'status': step.status},
                        blockers=(blocker,),
                        authority=SIGNAL_AUTHORITY_NONE,
                    )
                )
            for warning in step.warnings:
                facts.append(
                    ExplanationInputFact(
                        fact_id=_fact_id(trace, 'warning', f'{step.stage}:{warning}'),
                        kind='warning',
                        source_stage=step.stage,
                        title='Warning reason',
                        summary=f'{step.stage} reported warning {warning}.',
                        evidence={'warning': warning, 'stage': step.stage, 'status': step.status},
                        warnings=(warning,),
                        authority=SIGNAL_AUTHORITY_NONE,
                    )
                )
            if step.stage == 'scored':
                facts.append(
                    ExplanationInputFact(
                        fact_id=_fact_id(trace, 'score', 'deterministic_score'),
                        kind='score',
                        source_stage='scored',
                        title='Deterministic score evidence',
                        summary='Score and rank bucket were derived from shared signal metrics.',
                        evidence={
                            'score': step.details.get('score'),
                            'rank_bucket': step.details.get('rank_bucket'),
                            'contribution_keys': tuple(step.details.get('contribution_keys', ())),
                        },
                        blockers=tuple(step.blockers),
                        warnings=tuple(step.warnings),
                        authority=SIGNAL_AUTHORITY_NONE,
                    )
                )
            if step.stage == 'candidate':
                facts.append(
                    ExplanationInputFact(
                        fact_id=_fact_id(trace, 'candidate', step.status),
                        kind='candidate',
                        source_stage='candidate',
                        title='Candidate evidence',
                        summary='Candidate stage shows whether the scored signal became visible, suppressed or blocked.',
                        evidence=dict(step.details),
                        blockers=tuple(step.blockers),
                        warnings=tuple(step.warnings),
                        authority=SIGNAL_AUTHORITY_NONE,
                    )
                )

        for fact in facts:
            if fact.kind not in EXPLANATION_FACT_KINDS:
                authority_blockers.append('EXPLANATION_INPUTS_FACT_KIND_UNKNOWN')
            if fact.authority != SIGNAL_AUTHORITY_NONE or fact.has_execution_authority:
                authority_blockers.append('EXPLANATION_INPUTS_FACT_AUTHORITY_FORBIDDEN')

        if authority_blockers:
            return ExplanationInputsResult(
                accepted=False,
                status='blocked',
                explanation=None,
                blockers=_unique([*blockers, *authority_blockers]),
                warnings=_unique(warnings),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        explanation = SignalExplanationInputs(
            signal_id=trace.signal_id,
            symbol=trace.symbol,
            venue=trace.venue,
            timeframe=trace.timeframe,
            final_state=trace.final_state,
            primary_reason_code=_primary_reason_code(trace),
            facts=tuple(facts),
            blockers=_unique(blockers),
            warnings=_unique(warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        return ExplanationInputsResult(
            accepted=True,
            status='explanation_ready',
            explanation=explanation,
            blockers=_unique(blockers),
            warnings=_unique(warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )


class IntelligenceAuditTrailService:
    """Build read-only audit trail records from signal fate and explanation inputs."""

    def build_from_explanation(
        self,
        trace: SignalFateTrace,
        explanation_result: ExplanationInputsResult,
    ) -> IntelligenceAuditTrailResult:
        """Create audit records without recommendations or action authority."""

        blockers: list[str] = list(trace.blockers)
        warnings: list[str] = list(trace.warnings)

        if trace.authority != SIGNAL_AUTHORITY_NONE or trace.has_execution_authority:
            blockers.append('INTELLIGENCE_AUDIT_TRACE_AUTHORITY_FORBIDDEN')
        if explanation_result.authority != SIGNAL_AUTHORITY_NONE or explanation_result.has_execution_authority:
            blockers.append('INTELLIGENCE_AUDIT_EXPLANATION_AUTHORITY_FORBIDDEN')
        if not explanation_result.accepted or explanation_result.explanation is None:
            blockers.append('INTELLIGENCE_AUDIT_EXPLANATION_NOT_ACCEPTED')

        if blockers and explanation_result.explanation is None:
            return IntelligenceAuditTrailResult(
                accepted=False,
                status='blocked',
                audit_trail=None,
                blockers=_unique(blockers),
                warnings=_unique(warnings),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        explanation = explanation_result.explanation
        primary_reason_code = (
            explanation.primary_reason_code
            if explanation is not None
            else _primary_reason_code(trace)
        )
        if explanation is not None:
            blockers.extend(explanation.blockers)
            warnings.extend(explanation.warnings)

        records: list[IntelligenceAuditRecord] = [
            IntelligenceAuditRecord(
                audit_id=_audit_id(trace, 'fate_trace', 'summary'),
                record_kind='fate_trace',
                signal_id=trace.signal_id,
                stage='fate_trace',
                status=trace.final_state,
                final_state=trace.final_state,
                input_summary={
                    'step_count': len(trace.steps),
                    'stages': tuple(step.stage for step in trace.steps),
                },
                output_summary={
                    'final_state': trace.final_state,
                    'blocker_count': len(trace.blockers),
                    'warning_count': len(trace.warnings),
                },
                primary_reason_code=primary_reason_code,
                blockers=tuple(trace.blockers),
                warnings=tuple(trace.warnings),
                authority=SIGNAL_AUTHORITY_NONE,
            )
        ]

        for step in trace.steps:
            records.append(
                IntelligenceAuditRecord(
                    audit_id=_audit_id(trace, 'fate_trace', step.stage),
                    record_kind='fate_trace',
                    signal_id=trace.signal_id,
                    stage=step.stage,
                    status=step.status,
                    final_state=trace.final_state,
                    input_summary={
                        'accepted': step.accepted,
                        'details': dict(step.details),
                    },
                    output_summary={
                        'blocker_count': len(step.blockers),
                        'warning_count': len(step.warnings),
                    },
                    primary_reason_code=primary_reason_code,
                    blockers=tuple(step.blockers),
                    warnings=tuple(step.warnings),
                    authority=SIGNAL_AUTHORITY_NONE,
                )
            )

        if explanation is not None:
            records.append(
                IntelligenceAuditRecord(
                    audit_id=_audit_id(trace, 'explanation_inputs', 'summary'),
                    record_kind='explanation_inputs',
                    signal_id=explanation.signal_id,
                    stage='explanation_inputs',
                    status=explanation_result.status,
                    final_state=explanation.final_state,
                    input_summary={
                        'fact_count': len(explanation.facts),
                        'fact_kinds': tuple(dict.fromkeys(fact.kind for fact in explanation.facts)),
                    },
                    output_summary={
                        'primary_reason_code': explanation.primary_reason_code,
                        'blocker_count': len(explanation.blockers),
                        'warning_count': len(explanation.warnings),
                    },
                    primary_reason_code=explanation.primary_reason_code,
                    blockers=tuple(explanation.blockers),
                    warnings=tuple(explanation.warnings),
                    authority=SIGNAL_AUTHORITY_NONE,
                )
            )

        records.append(
            IntelligenceAuditRecord(
                audit_id=_audit_id(trace, 'authority_boundary', 'none'),
                record_kind='authority_boundary',
                signal_id=trace.signal_id,
                stage='authority_boundary',
                status='read_only',
                final_state=trace.final_state,
                input_summary={
                    'trace_authority': trace.authority,
                    'explanation_authority': explanation_result.authority,
                },
                output_summary={
                    'authority': SIGNAL_AUTHORITY_NONE,
                    'execution_authority': SIGNAL_AUTHORITY_NONE,
                    'recommendation': None,
                    'action_preview': None,
                    'order_submit': None,
                    'ui_command_path': None,
                },
                primary_reason_code=primary_reason_code,
                blockers=(),
                warnings=(),
                authority=SIGNAL_AUTHORITY_NONE,
            )
        )

        for record in records:
            if record.record_kind not in INTELLIGENCE_AUDIT_RECORD_KINDS:
                blockers.append('INTELLIGENCE_AUDIT_RECORD_KIND_UNKNOWN')
            if record.authority != SIGNAL_AUTHORITY_NONE or record.has_execution_authority:
                blockers.append('INTELLIGENCE_AUDIT_RECORD_AUTHORITY_FORBIDDEN')

        if blockers:
            return IntelligenceAuditTrailResult(
                accepted=False,
                status='blocked',
                audit_trail=None,
                blockers=_unique(blockers),
                warnings=_unique(warnings),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        audit_trail = IntelligenceAuditTrail(
            signal_id=trace.signal_id,
            symbol=trace.symbol,
            venue=trace.venue,
            timeframe=trace.timeframe,
            final_state=trace.final_state,
            primary_reason_code=primary_reason_code,
            records=tuple(records),
            blockers=_unique(blockers),
            warnings=_unique(warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        return IntelligenceAuditTrailResult(
            accepted=True,
            status='audit_ready',
            audit_trail=audit_trail,
            blockers=(),
            warnings=_unique(warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )


class RankedOpportunityReadModelService:
    """Build read-only ranked opportunity models from candidate/explain/audit evidence."""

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

        blockers: list[str] = []
        warnings: list[str] = []
        items: list[RankedOpportunityItem] = []

        for candidate_result, trace, explanation_result, audit_result in entries:
            if candidate_result.authority != SIGNAL_AUTHORITY_NONE or candidate_result.has_execution_authority:
                blockers.append('RANKED_OPPORTUNITY_CANDIDATE_AUTHORITY_FORBIDDEN')
            if trace.authority != SIGNAL_AUTHORITY_NONE or trace.has_execution_authority:
                blockers.append('RANKED_OPPORTUNITY_TRACE_AUTHORITY_FORBIDDEN')
            if explanation_result.authority != SIGNAL_AUTHORITY_NONE or explanation_result.has_execution_authority:
                blockers.append('RANKED_OPPORTUNITY_EXPLANATION_AUTHORITY_FORBIDDEN')
            if audit_result.authority != SIGNAL_AUTHORITY_NONE or audit_result.has_execution_authority:
                blockers.append('RANKED_OPPORTUNITY_AUDIT_AUTHORITY_FORBIDDEN')

            warnings.extend(candidate_result.warnings)
            warnings.extend(trace.warnings)
            warnings.extend(explanation_result.warnings)
            warnings.extend(audit_result.warnings)

            section = _section_from_trace(trace)
            if section not in RANKED_OPPORTUNITY_SECTIONS:
                blockers.append('RANKED_OPPORTUNITY_SECTION_UNKNOWN')
                section = 'blocked'

            candidate_id, signal_id, symbol, venue, timeframe = _candidate_identity(trace)
            primary_reason_code = (
                audit_result.audit_trail.primary_reason_code
                if audit_result.audit_trail is not None
                else _primary_reason_code(trace)
            )
            item_blockers = _unique(
                [
                    *candidate_result.blockers,
                    *trace.blockers,
                    *explanation_result.blockers,
                    *audit_result.blockers,
                ]
            )
            item_warnings = _unique(
                [
                    *candidate_result.warnings,
                    *trace.warnings,
                    *explanation_result.warnings,
                    *audit_result.warnings,
                ]
            )

            item = RankedOpportunityItem(
                item_id=_ranked_item_id(signal_id, section),
                section=section,
                candidate_id=candidate_id,
                signal_id=signal_id,
                symbol=symbol,
                venue=venue,
                timeframe=timeframe,
                score=_score_from_trace(trace),
                rank_bucket=_rank_bucket_from_trace(trace),
                candidate_state=_candidate_state_from_trace(trace),
                visibility=_visibility_from_trace(trace),
                final_state=trace.final_state,
                primary_reason_code=primary_reason_code,
                audit_record_count=_audit_record_count(audit_result),
                explanation_fact_count=_explanation_fact_count(explanation_result),
                blockers=item_blockers,
                warnings=item_warnings,
                authority=SIGNAL_AUTHORITY_NONE,
            )
            items.append(item)

        for item in items:
            if item.authority != SIGNAL_AUTHORITY_NONE or item.has_execution_authority:
                blockers.append('RANKED_OPPORTUNITY_ITEM_AUTHORITY_FORBIDDEN')
            if item.section not in RANKED_OPPORTUNITY_SECTIONS:
                blockers.append('RANKED_OPPORTUNITY_SECTION_UNKNOWN')

        if blockers:
            return RankedOpportunityReadModelResult(
                accepted=False,
                status='blocked',
                read_model=None,
                blockers=_unique(blockers),
                warnings=_unique(warnings),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        sorted_items = tuple(sorted(items, key=_rank_sort_key))
        section_counts = {
            section: sum(1 for item in sorted_items if item.section == section)
            for section in RANKED_OPPORTUNITY_SECTIONS
        }
        read_model = RankedOpportunityReadModel(
            items=sorted_items,
            section_counts=section_counts,
            blockers=(),
            warnings=_unique(warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        return RankedOpportunityReadModelResult(
            accepted=True,
            status='ranked_read_model_ready',
            read_model=read_model,
            blockers=(),
            warnings=_unique(warnings),
            authority=SIGNAL_AUTHORITY_NONE,
        )


class RecommendationContextContractService:
    """Build read-only recommendation context contracts without action authority."""

    def build_read_only_contract(self) -> RecommendationContextContractResult:
        """Create the foundation recommendation context contract for explain/audit only."""

        rules = (
            RecommendationContractRule(
                rule_id='recommendation_context_is_not_order',
                label='Контекст не является приказом',
                status='enforced',
                detail='Recommendation context может объяснять возможность, но не создаёт order submit.',
                authority=SIGNAL_AUTHORITY_NONE,
            ),
            RecommendationContractRule(
                rule_id='recommendation_context_has_no_action_preview',
                label='Нет action preview',
                status='enforced',
                detail='Contract не создаёт action preview, execution intent или UI command path.',
                authority=SIGNAL_AUTHORITY_NONE,
            ),
            RecommendationContractRule(
                rule_id='recommendation_context_requires_future_operator_gate',
                label='Будущий operator gate обязателен',
                status='enforced',
                detail='Любой будущий assisted path должен идти через отдельный review/confirm gate.',
                authority=SIGNAL_AUTHORITY_NONE,
            ),
        )

        contract = RecommendationContextContract(
            status='contract_ready',
            primary_reason='RECOMMENDATION_CONTEXT_READ_ONLY_CONTRACT_READY',
            context_kind='explain_only_recommendation_context',
            allowed_inputs=(
                'signal_observation_runtime',
                'ranked_opportunities',
                'market_context',
                'intelligence_diagnostics',
                'operator_readiness',
            ),
            forbidden_outputs=(
                'recommendation_order',
                'action_preview',
                'execution_intent',
                'order_submit',
                'ui_command_path',
                'execution_authority',
            ),
            rules=rules,
            blockers=(),
            warnings=('RECOMMENDATION_CONTEXT_NOT_TRADING_PERMISSION',),
            authority=SIGNAL_AUTHORITY_NONE,
        )

        return RecommendationContextContractResult(
            accepted=True,
            status='contract_ready',
            contract=contract,
            blockers=(),
            warnings=contract.warnings,
            authority=SIGNAL_AUTHORITY_NONE,
        )


class IntelligenceDiagnosticsService:
    """Build read-only diagnostics from ranked opportunity read models."""

    def build_from_ranked_model(
        self,
        ranked_result: RankedOpportunityReadModelResult,
    ) -> IntelligenceDiagnosticsResult:
        """Create intelligence health diagnostics without action authority."""

        blockers: list[str] = list(ranked_result.blockers)
        warnings: list[str] = list(ranked_result.warnings)

        if ranked_result.authority != SIGNAL_AUTHORITY_NONE or ranked_result.has_execution_authority:
            blockers.append('INTELLIGENCE_DIAGNOSTICS_RANKED_AUTHORITY_FORBIDDEN')
        if not ranked_result.accepted or ranked_result.read_model is None:
            blockers.append('INTELLIGENCE_DIAGNOSTICS_RANKED_MODEL_NOT_ACCEPTED')

        if blockers or ranked_result.read_model is None:
            return IntelligenceDiagnosticsResult(
                accepted=False,
                status='blocked',
                diagnostics=None,
                blockers=_unique(blockers),
                warnings=_unique(warnings),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        read_model = ranked_result.read_model
        if read_model.authority != SIGNAL_AUTHORITY_NONE or read_model.has_execution_authority:
            blockers.append('INTELLIGENCE_DIAGNOSTICS_READ_MODEL_AUTHORITY_FORBIDDEN')

        item_blockers: list[str] = []
        item_warnings: list[str] = []
        for item in read_model.items:
            if item.authority != SIGNAL_AUTHORITY_NONE or item.has_execution_authority:
                blockers.append('INTELLIGENCE_DIAGNOSTICS_ITEM_AUTHORITY_FORBIDDEN')
            item_blockers.extend(item.blockers)
            item_warnings.extend(item.warnings)

        if blockers:
            return IntelligenceDiagnosticsResult(
                accepted=False,
                status='blocked',
                diagnostics=None,
                blockers=_unique(blockers),
                warnings=_unique([*warnings, *item_warnings]),
                authority=SIGNAL_AUTHORITY_NONE,
            )

        section_counts = {section: int(read_model.section_counts.get(section, 0)) for section in RANKED_OPPORTUNITY_SECTIONS}
        visible_count = sum(1 for item in read_model.items if item.visibility == 'visible')
        suppressed_count = section_counts.get('suppressed', 0)
        blocked_count = section_counts.get('blocked', 0)
        all_warnings = _unique([*warnings, *read_model.warnings, *item_warnings])
        all_blockers = _unique([*read_model.blockers, *item_blockers])
        health_status = _diagnostic_health_status(blocked_count, suppressed_count, all_warnings)
        if health_status not in INTELLIGENCE_DIAGNOSTIC_HEALTH_STATUSES:
            all_blockers = _unique([*all_blockers, 'INTELLIGENCE_DIAGNOSTICS_HEALTH_STATUS_UNKNOWN'])
            health_status = 'red'

        diagnostics = IntelligenceDiagnostics(
            health_status=health_status,
            total_items=len(read_model.items),
            section_counts=section_counts,
            visible_count=visible_count,
            suppressed_count=suppressed_count,
            blocked_count=blocked_count,
            audit_record_total=sum(item.audit_record_count for item in read_model.items),
            explanation_fact_total=sum(item.explanation_fact_count for item in read_model.items),
            top_blockers=_reason_counts(all_blockers, 'blocker'),
            top_warnings=_reason_counts(all_warnings, 'warning'),
            blockers=all_blockers,
            warnings=all_warnings,
            authority=SIGNAL_AUTHORITY_NONE,
        )

        return IntelligenceDiagnosticsResult(
            accepted=True,
            status='diagnostics_ready',
            diagnostics=diagnostics,
            blockers=(),
            warnings=all_warnings,
            authority=SIGNAL_AUTHORITY_NONE,
        )


class Service(
    RecommendationContextContractService,
    IntelligenceDiagnosticsService,
    RankedOpportunityReadModelService,
    IntelligenceAuditTrailService,
    ExplanationInputsService,
    SignalFateService,
):
    """Backward-compatible bounded-context service name."""
