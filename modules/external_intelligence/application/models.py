"""Read-only models for the external intelligence contour."""

from __future__ import annotations

from dataclasses import dataclass

from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


@dataclass(frozen=True, slots=True)
class ExternalIntelligenceSourceDescriptor:
    """Read-only descriptor for one future external-intelligence source."""

    source_id: str
    label: str
    readiness_status: str
    role: str
    detail: str
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        return False

    def to_read_model(self) -> dict[str, object]:
        return {
            'source_id': self.source_id,
            'label': self.label,
            'readiness_status': self.readiness_status,
            'role': self.role,
            'detail': self.detail,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
        }


@dataclass(frozen=True, slots=True)
class ExternalIntelligenceContourResult:
    """Read-only contour summary for future external intelligence."""

    status: str
    enabled: bool
    descriptors: tuple[ExternalIntelligenceSourceDescriptor, ...]
    primary_reason: str
    next_action: str
    portability_policy: str
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        return False

    def to_read_model(self) -> dict[str, object]:
        return {
            'status': self.status,
            'enabled': self.enabled,
            'total_sources': len(self.descriptors),
            'descriptors': tuple(item.to_read_model() for item in self.descriptors),
            'primary_reason': self.primary_reason,
            'next_action': self.next_action,
            'portability_policy': self.portability_policy,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }