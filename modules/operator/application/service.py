"""Application services for assisted trading foundation contracts."""

from __future__ import annotations

from modules.operator.application.models import (
    ASSISTED_AUTHORITY_NONE,
    ASSISTED_FOUNDATION_STATUS_READY,
    AssistedTradingContractRule,
    AssistedTradingFoundationContract,
    AssistedTradingFoundationResult,
)


class AssistedTradingFoundationService:
    """Build read-only assisted trading foundation contracts."""

    def build_foundation_contract(self) -> AssistedTradingFoundationResult:
        """Create the first assisted-trading stage contract without command authority."""

        rules = (
            AssistedTradingContractRule(
                rule_id='assisted_stage_is_contract_only',
                label='Stage-entry contract only',
                status='enforced',
                detail='v0.5.0 фиксирует assisted semantics, но не открывает confirm/cancel или submit endpoints.',
                authority=ASSISTED_AUTHORITY_NONE,
            ),
            AssistedTradingContractRule(
                rule_id='assisted_requires_operator_review_before_confirm',
                label='Review before confirm',
                status='enforced',
                detail='Любой будущий confirm должен идти после явного operator review и gate truth.',
                authority=ASSISTED_AUTHORITY_NONE,
            ),
            AssistedTradingContractRule(
                rule_id='assisted_submit_forbidden_in_foundation',
                label='Submit forbidden in foundation',
                status='enforced',
                detail='Foundation contract не создаёт execution intent, order submit, UI command path или execution authority.',
                authority=ASSISTED_AUTHORITY_NONE,
            ),
        )

        contract = AssistedTradingFoundationContract(
            status=ASSISTED_FOUNDATION_STATUS_READY,
            stage='0.5.x — Assisted Trading',
            mode='read_only_contract',
            primary_reason='ASSISTED_TRADING_FOUNDATION_CONTRACT_READY',
            allowed_inputs=(
                'operator_request_preview',
                'manual_confirm_preview',
                'operator_action_flow_preview',
                'recommendation_context_contract',
                'execution_gate_truth',
                'policy_risk_readiness_truth',
            ),
            state_machine=(
                'draft',
                'review_required',
                'review_blocked',
                'confirm_not_available_in_v0_5_0',
                'cancel_not_available_in_v0_5_0',
            ),
            forbidden_outputs=(
                'confirm_command',
                'cancel_command',
                'execution_intent',
                'order_submit',
                'ui_command_path',
                'execution_authority',
            ),
            rules=rules,
            blockers=(),
            warnings=('ASSISTED_TRADING_FOUNDATION_CONTRACT_ONLY',),
            authority=ASSISTED_AUTHORITY_NONE,
        )

        return AssistedTradingFoundationResult(
            accepted=True,
            status=ASSISTED_FOUNDATION_STATUS_READY,
            contract=contract,
            blockers=(),
            warnings=contract.warnings,
            authority=ASSISTED_AUTHORITY_NONE,
        )


class Service(AssistedTradingFoundationService):
    """Operator application service aggregate."""

    def execute(self) -> None:
        """Legacy placeholder method kept as a no-op until command services exist."""

        return None
