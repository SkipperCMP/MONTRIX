"""Domain helpers for signal observations."""

from __future__ import annotations

from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE, SignalObservation


def assert_signal_has_no_execution_authority(observation: SignalObservation) -> None:
    """Raise when a signal tries to smuggle execution authority."""

    if observation.authority != SIGNAL_AUTHORITY_NONE or observation.has_execution_authority:
        raise ValueError('signals must not own execution authority')


class Service:
    """Small domain service for authority-boundary checks."""

    def assert_no_execution_authority(self, observation: SignalObservation) -> None:
        """Validate that the observation remains read-only context."""

        assert_signal_has_no_execution_authority(observation)