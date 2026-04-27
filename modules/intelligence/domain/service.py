"""Domain service helpers for intelligence metrics."""

from __future__ import annotations

from modules.intelligence.domain.models import SignalMetricVector
from modules.signals.domain.models import SIGNAL_AUTHORITY_NONE


def assert_metrics_have_no_execution_authority(metrics: SignalMetricVector) -> None:
    """Raise when metrics try to smuggle execution authority."""

    if metrics.authority != SIGNAL_AUTHORITY_NONE or metrics.has_execution_authority:
        raise ValueError('signal metrics must not own execution authority')


class Service:
    """Small domain service for metric authority-boundary checks."""

    def assert_no_execution_authority(self, metrics: SignalMetricVector) -> None:
        """Validate that metrics remain read-only evidence."""

        assert_metrics_have_no_execution_authority(metrics)