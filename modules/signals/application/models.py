"""Application models for signal intake."""

from __future__ import annotations

from dataclasses import dataclass

from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE, SignalObservation


@dataclass(frozen=True, slots=True)
class SignalIntakePolicy:
    """Deterministic intake policy for read-only signals."""

    max_observation_lag_sec: float = 120.0
    max_clock_skew_sec: float = 5.0


@dataclass(frozen=True, slots=True)
class SignalNormalizationResult:
    """Explicit normalization and freshness result for signal observations."""

    accepted: bool
    status: str
    freshness_status: str
    normalized_observation: SignalObservation | None
    lag_seconds: float | None = None
    normalized_fields: tuple[str, ...] = ()
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Normalization is read-only context and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose normalization/freshness evidence for future explain surfaces."""

        return {
            'accepted': self.accepted,
            'status': self.status,
            'freshness_status': self.freshness_status,
            'signal': None if self.normalized_observation is None else self.normalized_observation.to_read_model(),
            'lag_seconds': self.lag_seconds,
            'normalized_fields': tuple(self.normalized_fields),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
        }


@dataclass(frozen=True, slots=True)
class SignalIntakeResult:
    """Result of validating a signal observation for intelligence intake."""

    accepted: bool
    status: str
    freshness_status: str
    observation: SignalObservation | None
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    authority: str = SIGNAL_AUTHORITY_NONE
    normalization: SignalNormalizationResult | None = None

    @property
    def has_execution_authority(self) -> bool:
        """Intake results are read-only context and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose a JSON-friendly result for future runtime/explain surfaces."""

        return {
            'accepted': self.accepted,
            'status': self.status,
            'freshness_status': self.freshness_status,
            'signal': None if self.observation is None else self.observation.to_read_model(),
            'normalization': None if self.normalization is None else self.normalization.to_read_model(),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
        }


@dataclass(frozen=True, slots=True)
class SignalSourceReadinessItem:
    """Read-only readiness record for a future signal source kind."""

    source_kind: str
    label: str
    readiness_status: str
    primary_reason: str
    detail: str
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Signal source readiness never grants execution authority."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose a JSON-friendly readiness item for runtime/explain surfaces."""

        return {
            'source_kind': self.source_kind,
            'label': self.label,
            'readiness_status': self.readiness_status,
            'primary_reason': self.primary_reason,
            'detail': self.detail,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
        }


@dataclass(frozen=True, slots=True)
class SignalSourceReadinessResult:
    """Read-only readiness summary for future signal sources."""

    status: str
    items: tuple[SignalSourceReadinessItem, ...]
    ready_count: int = 0
    waiting_count: int = 0
    blocked_count: int = 0
    research_only_count: int = 0
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    next_action: str = 'Inspect source readiness and wait for future signal runtime.'
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Source readiness is read-only context and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose a compact read model for runtime/explain surfaces."""

        return {
            'status': self.status,
            'total_sources': len(self.items),
            'ready_count': self.ready_count,
            'waiting_count': self.waiting_count,
            'blocked_count': self.blocked_count,
            'research_only_count': self.research_only_count,
            'items': tuple(item.to_read_model() for item in self.items),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'next_action': self.next_action,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
        }


@dataclass(frozen=True, slots=True)
class SignalObservationRuntimeItem:
    """Read-only runtime observation class for future signal runtime."""

    observation_class: str
    label: str
    status: str
    primary_reason: str
    detail: str
    authority: str = SIGNAL_AUTHORITY_NONE

    @property
    def has_execution_authority(self) -> bool:
        """Observation runtime items are read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose a JSON-friendly observation runtime item without action authority."""

        return {
            'observation_class': self.observation_class,
            'label': self.label,
            'status': self.status,
            'primary_reason': self.primary_reason,
            'detail': self.detail,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
        }


@dataclass(frozen=True, slots=True)
class SignalObservationRuntimeResult:
    """Read-only runtime state for signal observations and intake fate."""

    status: str
    mode: str
    items: tuple[SignalObservationRuntimeItem, ...]
    blockers: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    next_action: str = 'Оставить наблюдения сигналов в skeleton-only режиме до отдельного runtime patch.'
    authority: str = SIGNAL_AUTHORITY_NONE
    primary_symbol: str = 'BTCUSDT'
    primary_reason: str = 'SIGNAL_OBSERVATION_RUNTIME_NOT_CONFIGURED'
    current_intake: SignalIntakeResult | None = None
    accepted_count: int = 0
    rejected_count: int = 0

    @property
    def has_execution_authority(self) -> bool:
        """Observation runtime result is read-only and cannot execute trades."""

        return False

    def to_read_model(self) -> dict[str, object]:
        """Expose a compact observation-runtime read model without action authority."""

        return {
            'status': self.status,
            'mode': self.mode,
            'primary_symbol': self.primary_symbol,
            'primary_reason': self.primary_reason,
            'total_classes': len(self.items),
            'accepted_count': self.accepted_count,
            'rejected_count': self.rejected_count,
            'current_intake': None if self.current_intake is None else self.current_intake.to_read_model(),
            'items': tuple(item.to_read_model() for item in self.items),
            'blockers': tuple(self.blockers),
            'warnings': tuple(self.warnings),
            'next_action': self.next_action,
            'authority': SIGNAL_AUTHORITY_NONE,
            'execution_authority': SIGNAL_AUTHORITY_NONE,
            'recommendation': None,
            'action_preview': None,
            'order_submit': None,
            'ui_command_path': None,
        }
