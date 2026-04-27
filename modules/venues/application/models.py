"""Read-only models for the future venue registry."""

from __future__ import annotations

from dataclasses import dataclass

from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


@dataclass(frozen=True, slots=True)
class VenueRegistryItem:
    """Read-only record for one venue in the future venue registry."""

    venue_id: str
    display_name: str
    role: str
    execution_class: str
    market_types: tuple[str, ...]
    readiness: str
    future_only: bool
    notes: str
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        return False

    def to_read_model(self) -> dict[str, object]:
        return {
            'venue_id': self.venue_id,
            'display_name': self.display_name,
            'role': self.role,
            'execution_class': self.execution_class,
            'market_types': tuple(self.market_types),
            'readiness': self.readiness,
            'future_only': self.future_only,
            'notes': self.notes,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
        }


@dataclass(frozen=True, slots=True)
class VenueRegistryResult:
    """Read-only future venue registry summary."""

    status: str
    items: tuple[VenueRegistryItem, ...]
    primary_reason: str
    next_action: str
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        return False

    def to_read_model(self) -> dict[str, object]:
        return {
            'status': self.status,
            'total_venues': len(self.items),
            'items': tuple(item.to_read_model() for item in self.items),
            'primary_reason': self.primary_reason,
            'next_action': self.next_action,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }