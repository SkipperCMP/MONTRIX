"""Read-only intelligence runtime surface builders."""

from __future__ import annotations

from modules.external_intelligence.application.service import ExternalIntelligenceContourService
from modules.intelligence.context.service import MarketContextService
from modules.intelligence.explanation.service import IntelligenceDiagnosticsService, RankedOpportunityReadModelService, RecommendationContextContractService
from modules.signals.application.service import SignalObservationRuntimeService, SignalSourceReadinessService
from modules.venues.application.service import VenueRegistryService


def build_ranked_opportunity_surface() -> dict:
    """Build a compact read-only ranked opportunity surface without scanner or actions."""

    ranked_result = RankedOpportunityReadModelService().build_from_entries(())
    read_model = ranked_result.to_read_model()

    return {
        "enabled": True,
        "status": ranked_result.status,
        "mode": "read_only_surface",
        "source": "platform.runtime.intelligence_surfaces.ranked_opportunities",
        "read_model": read_model.get("read_model"),
        "blockers": tuple(ranked_result.blockers),
        "warnings": tuple(ranked_result.warnings),
        "authority": "none",
        "execution_authority": "none",
        "recommendation": None,
        "action_preview": None,
        "order_submit": None,
        "ui_command_path": None,
        "notes": [
            "Ranked opportunity surface is read-only and derived from existing ranked read model.",
            "No scanner worker or signal ingestion runtime is started by this surface.",
            "Empty ranked read model means no signal source has produced ranked opportunities yet.",
        ],
    }


def build_intelligence_diagnostics_surface() -> dict:
    """Build a read-only intelligence diagnostics surface without scanner or actions."""

    ranked_result = RankedOpportunityReadModelService().build_from_entries(())
    diagnostics_result = IntelligenceDiagnosticsService().build_from_ranked_model(ranked_result)
    read_model = diagnostics_result.to_read_model()

    return {
        "enabled": True,
        "status": diagnostics_result.status,
        "mode": "read_only_surface",
        "source": "platform.runtime.intelligence_surfaces.diagnostics",
        "diagnostics": read_model.get("diagnostics"),
        "blockers": tuple(diagnostics_result.blockers),
        "warnings": tuple(diagnostics_result.warnings),
        "authority": "none",
        "execution_authority": "none",
        "recommendation": None,
        "action_preview": None,
        "order_submit": None,
        "ui_command_path": None,
        "notes": [
            "Diagnostics surface is read-only and derived from ranked opportunity read model.",
            "No scanner worker is started by this runtime surface.",
            "Empty diagnostics means no signal source has produced ranked opportunities yet.",
        ],
    }


def build_recommendation_contract_surface() -> dict:
    """Build a read-only recommendation context contract without action authority."""

    result = RecommendationContextContractService().build_read_only_contract()
    read_model = result.to_read_model()

    return {
        "enabled": True,
        "status": result.status,
        "mode": "read_only_contract",
        "source": "platform.runtime.intelligence_surfaces.recommendation_contracts",
        "read_model": read_model.get("contract"),
        "blockers": tuple(result.blockers),
        "warnings": tuple(result.warnings),
        "authority": "none",
        "execution_authority": "none",
        "recommendation": None,
        "action_preview": None,
        "order_submit": None,
        "ui_command_path": None,
        "notes": [
            "Recommendation contracts are read-only explain/audit context, not trade advice.",
            "No action preview, execution intent, order submit or UI command path is created.",
            "Future assisted trading must pass a separate operator review/confirm gate.",
        ],
    }


def build_signal_source_readiness_surface(runtime_context: dict | None = None) -> dict:
    """Build a compact read-only readiness surface for future signal sources."""

    runtime_context = runtime_context or {}
    time_sync = runtime_context.get("time_sync") or {}
    operator_request = runtime_context.get("operator_request") or {}

    result = SignalSourceReadinessService().build_source_readiness(
        market_data_ok=bool(runtime_context.get("market_data_ok")),
        time_sync_ok=bool(time_sync.get("time_sync_ok")),
        primary_reason=str(runtime_context.get("primary_reason") or "NONE"),
        primary_symbol=str(runtime_context.get("primary_symbol") or "BTCUSDT"),
        strategy_id=operator_request.get("strategy_id"),
    )
    read_model = result.to_read_model()

    return {
        "enabled": True,
        "status": result.status,
        "mode": "read_only_surface",
        "source": "platform.runtime.intelligence_surfaces.signal_source_readiness",
        "read_model": read_model,
        "blockers": tuple(result.blockers),
        "warnings": tuple(result.warnings),
        "authority": "none",
        "execution_authority": "none",
        "recommendation": None,
        "action_preview": None,
        "order_submit": None,
        "ui_command_path": None,
        "notes": [
            "Signal source readiness is read-only guidance for future signal sources.",
            "No scanner worker or signal ingestion runtime is started by this surface.",
            "Source readiness does not create recommendation, action preview or execution authority.",
        ],
    }


def build_market_context_surface(runtime_context: dict | None = None) -> dict:
    """Build a compact read-only market context surface for future signal sources."""

    runtime_context = runtime_context or {}
    primary_symbol = str(runtime_context.get("primary_symbol") or "BTCUSDT")
    markets = tuple(runtime_context.get("markets") or ())
    primary_market = next((item for item in markets if item.get("symbol") == primary_symbol), None)
    if primary_market is None and markets:
        primary_market = markets[0]

    result = MarketContextService().build_from_runtime(
        primary_market=primary_market,
        market_data_ok=bool(runtime_context.get("market_data_ok")),
        time_sync_ok=bool((runtime_context.get("time_sync") or {}).get("time_sync_ok")),
        primary_reason=str(runtime_context.get("primary_reason") or "NONE"),
        primary_symbol=primary_symbol,
    )
    read_model = result.to_read_model()

    return {
        "enabled": True,
        "status": result.status,
        "mode": "read_only_surface",
        "source": "platform.runtime.intelligence_surfaces.market_context",
        "read_model": read_model,
        "blockers": tuple(result.blockers),
        "warnings": tuple(result.warnings),
        "authority": "none",
        "execution_authority": "none",
        "recommendation": None,
        "action_preview": None,
        "order_submit": None,
        "ui_command_path": None,
        "notes": [
            "Market context is read-only guidance for future signal sources.",
            "No scanner worker or signal ingestion runtime is started by this surface.",
            "Market context does not create recommendation, action preview or execution authority.",
        ],
    }


def build_signal_observation_runtime_surface(runtime_context: dict | None = None) -> dict:
    """Build a compact read-only signal observation intake surface from current market truth."""

    runtime_context = runtime_context or {}
    primary_symbol = str(runtime_context.get("primary_symbol") or "BTCUSDT")
    markets = tuple(runtime_context.get("markets") or ())
    primary_market = next((item for item in markets if item.get("symbol") == primary_symbol), None)
    if primary_market is None and markets:
        primary_market = markets[0]
    received_at = (
        runtime_context.get("health", {}).get("checked_at")
        or runtime_context.get("time_sync", {}).get("synced_at")
    )

    result = SignalObservationRuntimeService().build_market_observation_intake(
        primary_market=primary_market,
        market_data_ok=bool(runtime_context.get("market_data_ok")),
        time_sync_ok=bool((runtime_context.get("time_sync") or {}).get("time_sync_ok")),
        primary_reason=str(runtime_context.get("primary_reason") or "NONE"),
        primary_symbol=primary_symbol,
        received_at=received_at,
    )
    read_model = result.to_read_model()

    return {
        "enabled": True,
        "status": result.status,
        "mode": result.mode,
        "source": "platform.runtime.intelligence_surfaces.signal_observation_runtime",
        "read_model": read_model,
        "blockers": tuple(result.blockers),
        "warnings": tuple(result.warnings),
        "authority": "none",
        "execution_authority": "none",
        "recommendation": None,
        "action_preview": None,
        "order_submit": None,
        "ui_command_path": None,
        "notes": [
            "Signal observation runtime binds one active market-derived observation into SignalIntakeService.",
            "No scanner worker or market-wide signal ingestion runtime is started by this surface.",
            "Observation intake does not create recommendation, action preview or execution authority.",
        ],
    }


def build_external_intelligence_contour_surface(runtime_context: dict | None = None) -> dict:
    """Build a compact read-only external intelligence contour surface."""

    runtime_context = runtime_context or {}
    settings = runtime_context.get("settings")
    source_ids = ('polymarket_profile_flow', 'hyperliquid_user_flow', 'birdeye_wallet_layer', 'etherscan_multichain_explorer')
    enabled = False
    if settings is not None:
        enabled = bool(getattr(settings, 'external_intelligence_enabled', False))
        configured_sources = tuple(str(item).strip().lower() for item in getattr(settings, 'external_intelligence_sources', ()) if str(item).strip())
        mapping = {
            'POLYMARKET': 'polymarket_profile_flow',
            'HYPERLIQUID': 'hyperliquid_user_flow',
            'BIRDEYE': 'birdeye_wallet_layer',
            'ETHERSCAN': 'etherscan_multichain_explorer',
        }
        if configured_sources:
            source_ids = tuple(mapping.get(item.upper(), item.lower()) for item in configured_sources)

    result = ExternalIntelligenceContourService().build_contour(
        source_ids=source_ids,
        enabled=enabled,
    )
    read_model = result.to_read_model()

    return {
        "enabled": True,
        "status": result.status,
        "mode": "read_only_surface",
        "source": "platform.runtime.intelligence_surfaces.external_intelligence_contour",
        "read_model": read_model,
        "blockers": (),
        "warnings": ('EXTERNAL_INTELLIGENCE_SKELETON_ONLY',),
        "authority": "none",
        "execution_authority": "none",
        "recommendation": None,
        "action_preview": None,
        "order_submit": None,
        "ui_command_path": None,
        "notes": [
            "External intelligence contour remains read-only and hypothesis-only in this stage.",
            "No live wallet/profile ingestion runtime is started by this surface.",
            "Final venue/market expression remains owned by MONTRIX core.",
        ],
    }


def build_venue_registry_surface() -> dict:
    """Build a compact read-only future venue registry surface."""

    result = VenueRegistryService().build_registry()
    read_model = result.to_read_model()

    return {
        "enabled": True,
        "status": result.status,
        "mode": "read_only_surface",
        "source": "platform.runtime.intelligence_surfaces.venue_registry",
        "read_model": read_model,
        "blockers": (),
        "warnings": ('FUTURE_VENUE_REGISTRY_FOUNDATION_ONLY',),
        "authority": "none",
        "execution_authority": "none",
        "recommendation": None,
        "action_preview": None,
        "order_submit": None,
        "ui_command_path": None,
        "notes": [
            "Venue registry remains read-only foundation in this stage.",
            "Only Binance remains operational execution venue now.",
            "Future venues do not open multi-exchange execution authority yet.",
        ],
    }


def build_intelligence_runtime_surfaces(runtime_context: dict | None = None) -> dict:
    """Build all read-only intelligence runtime surfaces behind one boundary."""

    return {
        "ranked_opportunities": build_ranked_opportunity_surface(),
        "intelligence_diagnostics": build_intelligence_diagnostics_surface(),
        "recommendation_contracts": build_recommendation_contract_surface(),
        "signal_source_readiness": build_signal_source_readiness_surface(runtime_context),
        "market_context": build_market_context_surface(runtime_context),
        "signal_observation_runtime": build_signal_observation_runtime_surface(runtime_context),
        "external_intelligence_contour": build_external_intelligence_contour_surface(runtime_context),
        "venue_registry": build_venue_registry_surface(),
    }


def ensure_foundation_intelligence_runtime_surfaces(runtime_payload: dict | None = None) -> dict:
    """Backfill critical foundation surfaces when a caller assembles runtime payload in parts."""

    runtime_payload = runtime_payload or {}
    runtime_payload.setdefault("recommendation_contracts", build_recommendation_contract_surface())
    runtime_payload.setdefault("signal_observation_runtime", build_signal_observation_runtime_surface(runtime_payload))
    runtime_payload.setdefault("external_intelligence_contour", build_external_intelligence_contour_surface(runtime_payload))
    runtime_payload.setdefault("venue_registry", build_venue_registry_surface())
    return runtime_payload