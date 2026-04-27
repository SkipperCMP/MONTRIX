"""Risk and readiness models for the canonical gate path."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class GateVerdict:
    """Single-gate verdict with an optional blocker payload."""

    allowed: bool
    code: str
    scope: str
    message: str


@dataclass(slots=True, frozen=True)
class SafeStateTruth:
    """Canonical safe-state truth for execution-facing paths."""

    active: bool = False
    code: str | None = None
    message: str | None = None


@dataclass(slots=True, frozen=True)
class DegradedStateTruth:
    """Canonical degraded-state truth for execution-facing paths."""

    active: bool = False
    reasons: tuple[str, ...] = ()


@dataclass(slots=True, frozen=True)
class ReadinessSnapshot:
    """Minimal execution-readiness truth used by the baseline gate path."""

    runtime_ready: bool = True
    market_data_fresh: bool = True
    portfolio_synced: bool = True
    safe_mode_active: bool = False
    evidence_checked_at: str = 'bootstrap-preview'
    evidence_source: str = 'snapshot'
    market_data_age_sec: float = 0.0
    portfolio_sync_age_sec: float = 0.0


@dataclass(slots=True, frozen=True)
class ReadinessEvidenceItem:
    """Single readiness evidence row for operator-facing diagnostics."""

    key: str
    status: str
    checked_at: str
    source: str
    blocking: bool
    code: str | None
    message: str
    remediation: str | None = None
    age_sec: float | None = None


@dataclass(slots=True, frozen=True)
class ReadinessEvidencePackage:
    """Typed readiness evidence package for operator-facing explain surfaces."""

    checked_at: str
    source: str
    items: tuple[ReadinessEvidenceItem, ...]
    blocker_codes: tuple[str, ...] = ()
    warning_codes: tuple[str, ...] = ()
    next_action: str = 'Readiness evidence complete.'


@dataclass(slots=True, frozen=True)
class ReadinessEvaluation:
    """Typed readiness result with safe/degraded truth attached."""

    verdict: GateVerdict
    safe_state: SafeStateTruth
    degraded_state: DegradedStateTruth
    runtime_ready: bool
    market_data_fresh: bool
    portfolio_synced: bool
    evidence: ReadinessEvidencePackage


@dataclass(slots=True, frozen=True)
class OwnershipReservationTruth:
    """Typed reservation truth for canonical execution ownership control."""

    state: str = 'FREE'
    symbol: str | None = None
    owner: str | None = None
    reservation_id: str | None = None
    expires_at: str | None = None
    release_pending: bool = False


@dataclass(slots=True, frozen=True)
class OwnershipSnapshot:
    """Ownership and reservation truth for execution arbitration."""

    active_symbol: str | None = None
    active_owner: str | None = None
    reservation: OwnershipReservationTruth = OwnershipReservationTruth()