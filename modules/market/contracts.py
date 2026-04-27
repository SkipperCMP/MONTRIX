"""Contracts for the market bounded context."""

from __future__ import annotations

from typing import Protocol

from modules.market.application.models import BinancePrecheckEvaluation
from modules.market.integrations.models import BinanceReadOnlyRuntimeSnapshot
from modules.trading.application.models import ExecutionRequest


class ServiceContract(Protocol):
    """Protocol for Binance-facing precheck service."""

    def evaluate(self, request: ExecutionRequest) -> BinancePrecheckEvaluation:
        ...


class ReadOnlyRuntimeContract(Protocol):
    """Protocol for Binance real read-only runtime collection."""

    def collect_read_only_snapshot(self) -> BinanceReadOnlyRuntimeSnapshot:
        ...

    def collect_read_only_snapshot_payload(self) -> dict:
        ...