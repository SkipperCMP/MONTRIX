"""Application models for assisted trading foundation contracts."""

from __future__ import annotations

from dataclasses import dataclass

ASSISTED_AUTHORITY_NONE = 'none'
ASSISTED_FOUNDATION_STATUS_READY = 'foundation_ready'


@dataclass(frozen=True, slots=True)
class AssistedTradingContractRule:
    """One read-only assisted-trading foundation rule."""

    rule_id: str
    label: str
    status: str
    detail: str
    authority: str = ASSISTED_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Contract rules never execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose the rule without command or execution authority."""

        return {
            'rule_id': self.rule_id,
            'label': self.label,
            'status': self.status,
            'detail': self.detail,
            'authority': ASSISTED_AUTHORITY_NONE,
            'execution_authority': ASSISTED_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'execution_intent': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class AssistedTradingFoundationContract:
    """Read-only foundation contract for the assisted trading stage."""

    status: str
    stage: str
    mode: str
    primary_reason: str
    allowed_inputs: tuple[str, ...]
    state_machine: tuple[str, ...]
    forbidden_outputs: tuple[str, ...]
    rules: tuple[AssistedTradingContractRule, ...]
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = ASSISTED_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Foundation contracts are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose assisted foundation semantics without command authority."""

        return {
            'status': self.status,
            'stage': self.stage,
            'mode': self.mode,
            'primary_reason': self.primary_reason,
            'allowed_inputs': tuple(self.allowed_inputs),
            'state_machine': tuple(self.state_machine),
            'forbidden_outputs': tuple(self.forbidden_outputs),
            'rules': tuple(rule.to_read_model() for rule in self.rules),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': ASSISTED_AUTHORITY_NONE,
            'execution_authority': ASSISTED_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'execution_intent': None,
            'order_submit': None,
            'ui_command_path': None,
        }


@dataclass(frozen=True, slots=True)
class AssistedTradingFoundationResult:
    """Result of building the assisted trading foundation contract."""

    accepted: bool
    status: str
    contract: AssistedTradingFoundationContract
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = ASSISTED_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Foundation result is read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose the result without recommendation, command, or submit authority."""

        return {
            'accepted': self.accepted,
            'status': self.status,
            'contract': self.contract.to_read_model(),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': ASSISTED_AUTHORITY_NONE,
            'execution_authority': ASSISTED_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'execution_intent': None,
            'order_submit': None,
            'ui_command_path': None,
        }
