"""Execution application models for the canonical gate path."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True, frozen=True)
class ExecutionRequest:
    """A single execution-facing request entering the canonical gate path."""

    action: str
    symbol: str
    strategy_id: str
    mode: str
    requested_qty: float
    requested_by: str
    state_version: str
    reference_price: float | None = None


@dataclass(slots=True, frozen=True)
class ExecutionBlocker:
    """Operator-visible blocker produced by policy, risk, or readiness gates."""

    code: str
    scope: str
    message: str


@dataclass(slots=True, frozen=True)
class ExecutionIntentTruth:
    """Typed execution intent lifecycle truth for canonical execution control."""

    state: str = 'NONE'
    intent_id: str | None = None
    symbol: str | None = None
    owner: str | None = None
    reservation_id: str | None = None
    created_at: str | None = None
    expires_at: str | None = None
    confirm_required: bool = False
    terminal: bool = False



@dataclass(slots=True, frozen=True)
class OperatorControlTruth:
    """Typed operator arming / release truth for execution control."""

    armed: bool = False
    armed_by: str | None = None
    armed_at: str | None = None
    release_requested: bool = False
    release_requested_by: str | None = None
    release_requested_at: str | None = None
    manual_hold: bool = False


@dataclass(slots=True, frozen=True)
class ExecutionWhyNotSurface:
    """Typed explain surface for operator-facing why-not/readiness rendering."""

    ready: bool
    primary_blocker: ExecutionBlocker | None = None
    secondary_blockers: tuple[ExecutionBlocker, ...] = ()
    safe_state_active: bool = False
    safe_state_code: str | None = None
    safe_state_message: str | None = None
    degraded_state_active: bool = False
    degraded_reasons: tuple[str, ...] = ()
    runtime_ready: bool = True
    market_data_fresh: bool = True
    portfolio_synced: bool = True
    readiness_checked_at: str | None = None
    readiness_source: str | None = None
    readiness_blocker_codes: tuple[str, ...] = ()
    readiness_warning_codes: tuple[str, ...] = ()
    readiness_next_action: str | None = None
    ownership_state: str = 'FREE'
    ownership_symbol: str | None = None
    ownership_owner: str | None = None
    ownership_reservation_id: str | None = None
    ownership_expires_at: str | None = None
    ownership_release_pending: bool = False
    intent_state: str = 'NONE'
    intent_id: str | None = None
    intent_symbol: str | None = None
    intent_owner: str | None = None
    intent_reservation_id: str | None = None
    intent_created_at: str | None = None
    intent_expires_at: str | None = None
    intent_confirm_required: bool = False
    intent_terminal: bool = False
    operator_armed: bool = False
    operator_armed_by: str | None = None
    operator_armed_at: str | None = None
    operator_release_requested: bool = False
    operator_release_requested_by: str | None = None
    operator_release_requested_at: str | None = None
    operator_manual_hold: bool = False
    controlled_confirm_stage: str = 'gate_only'
    controlled_confirm_required: bool = False
    controlled_confirm_ready: bool = False
    controlled_confirm_submit_enabled: bool = False
    exchange_precheck_ready: bool = True
    exchange_connectivity_ready: bool = True
    exchange: str | None = None
    exchange_capability_enabled: bool = True
    exchange_symbol_supported: bool = True
    exchange_primary_reason: str | None = None
    exchange_normalized_qty: float | None = None
    exchange_notional: float | None = None
    connectivity_configured: bool = False
    connectivity_api_key_present: bool = False
    connectivity_api_secret_present: bool = False
    connectivity_enabled: bool = False
    connectivity_health_status: str | None = None
    connectivity_ping_ok: bool = False
    connectivity_ping_latency_ms: float | None = None
    connectivity_account_read_allowed: bool = False
    connectivity_account_type: str | None = None
    connectivity_checked_at: str | None = None
    connectivity_source: str | None = None
    connectivity_primary_reason: str | None = None


@dataclass(slots=True, frozen=True)
class ExecutionDecision:
    """Final canonical verdict for an execution-facing action."""

    allowed: bool
    stage: str
    blockers: tuple[ExecutionBlocker, ...] = ()
    why_not: ExecutionWhyNotSurface = field(default_factory=lambda: ExecutionWhyNotSurface(ready=True))
    diagnostics: dict[str, Any] = field(default_factory=dict)