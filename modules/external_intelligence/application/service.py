"""Read-only service for the external intelligence contour."""

from __future__ import annotations

from modules.external_intelligence.application.models import (
    ExternalIntelligenceContourResult,
    ExternalIntelligenceSourceDescriptor,
)
from modules.external_intelligence.domain.models import (
    EXTERNAL_INTELLIGENCE_SOURCE_IDS,
    EXTERNAL_INTELLIGENCE_SOURCE_LABELS,
)
from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


class ExternalIntelligenceContourService:
    """Build a read-only summary of the future external intelligence contour."""

    def build_contour(
        self,
        *,
        source_ids: tuple[str, ...] = EXTERNAL_INTELLIGENCE_SOURCE_IDS,
        enabled: bool = False,
    ) -> ExternalIntelligenceContourResult:
        """Return a skeleton-only contour without live ingestion or trading authority."""

        descriptors = tuple(
            ExternalIntelligenceSourceDescriptor(
                source_id=source_id,
                label=EXTERNAL_INTELLIGENCE_SOURCE_LABELS.get(source_id, source_id),
                readiness_status='skeleton_only',
                role=(
                    'prediction / event-flow context' if source_id == 'polymarket_profile_flow'
                    else 'user-flow context' if source_id == 'hyperliquid_user_flow'
                    else 'wallet enrichment layer' if source_id == 'birdeye_wallet_layer'
                    else 'multichain evidence layer'
                ),
                detail=(
                    'Источник закреплён как future external-intelligence input и пока не создаёт live ingestion runtime, recommendation или execution authority.'
                ),
                authority=SIGNAL_AUTHORITY_NONE,
            )
            for source_id in source_ids
        )

        return ExternalIntelligenceContourResult(
            status='skeleton_only',
            enabled=enabled,
            descriptors=descriptors,
            primary_reason='EXTERNAL_INTELLIGENCE_SKELETON_ONLY',
            next_action='Оставить внешний контур read-only до отдельного source-readiness/live-ingestion patch.',
            portability_policy='Внешний контур поставляет hypothesis-only signals; final venue/market expression остаётся за MONTRIX core.',
            authority=SIGNAL_AUTHORITY_NONE,
        )


class Service(ExternalIntelligenceContourService):
    """Backward-compatible bounded-context service name."""