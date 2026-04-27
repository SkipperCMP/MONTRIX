"""Read-only service for the future venue registry."""

from __future__ import annotations

from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE
from modules.venues.application.models import VenueRegistryItem, VenueRegistryResult
from modules.venues.domain.models import VENUE_REGISTRY_ITEMS


class VenueRegistryService:
    """Build the read-only future venue registry without opening execution paths."""

    def build_registry(self) -> VenueRegistryResult:
        items = tuple(
            VenueRegistryItem(
                venue_id=str(item['venue_id']),
                display_name=str(item['display_name']),
                role=str(item['role']),
                execution_class=str(item['execution_class']),
                market_types=tuple(item['market_types']),
                readiness=str(item['readiness']),
                future_only=bool(item['future_only']),
                notes=str(item['notes']),
                authority=SIGNAL_AUTHORITY_NONE,
            )
            for item in VENUE_REGISTRY_ITEMS
        )
        return VenueRegistryResult(
            status='foundation_only',
            items=items,
            primary_reason='FUTURE_VENUE_REGISTRY_FOUNDATION_ONLY',
            next_action='Оставить venue registry read-only до отдельного multi-venue readiness/execution patch.',
            authority=SIGNAL_AUTHORITY_NONE,
        )


class Service(VenueRegistryService):
    """Backward-compatible bounded-context service name."""