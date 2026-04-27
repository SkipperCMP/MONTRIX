"""Binance precheck service for the canonical execution gate."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from modules.market.application.models import (
    BinanceConnectivityEvaluation,
    BinanceConnectivityTruth,
    BinancePrecheckEvaluation,
    BinancePrecheckSnapshot,
)
from modules.risk.application.models import GateVerdict
from modules.trading.application.models import ExecutionRequest

BINANCE_CONNECTIVITY_REASON_REGISTRY: dict[str, str] = {
    "BINANCE_CONNECTIVITY_DISABLED": "Binance connectivity foundation отключён конфигурацией.",
    "BINANCE_API_KEY_MISSING": "Не задан MONTRIX_BINANCE_API_KEY для Binance connectivity path.",
    "BINANCE_API_SECRET_MISSING": "Не задан MONTRIX_BINANCE_API_SECRET для Binance connectivity path.",
    "BINANCE_HEALTH_UNAVAILABLE": "Exchange health недоступен для Binance connectivity path.",
    "BINANCE_PING_FAILED": "Binance ping не подтверждён.",
    "BINANCE_ACCOUNT_READ_UNAVAILABLE": "Account capability не подтверждена для read-only Binance path.",
}

BINANCE_PRECHECK_REASON_REGISTRY: dict[str, str] = {
    "BINANCE_CAPABILITY_DISABLED": "Текущий execution exchange недоступен для canonical Binance precheck path.",
    "BINANCE_MODE_UNSUPPORTED": "Execution mode не поддерживается активным exchange capability profile.",
    "BINANCE_SYMBOL_UNSUPPORTED": "Инструмент отсутствует в baseline Binance symbol rules.",
    "BINANCE_SYMBOL_NOT_TRADING": "Инструмент не находится в TRADING status для Binance Spot path.",
    "BINANCE_REFERENCE_PRICE_MISSING": "Для Binance minNotional precheck требуется reference price.",
    "BINANCE_INVALID_REFERENCE_PRICE": "Reference price должен быть строго положительным.",
    "BINANCE_QTY_BELOW_MIN_QTY": "Количество меньше минимально допустимого Binance minQty.",
    "BINANCE_QTY_STEP_MISMATCH": "Количество не согласовано с Binance stepSize.",
    "BINANCE_MIN_NOTIONAL_FAILED": "Расчётный notional меньше Binance minNotional.",
}


def _to_decimal(value: float) -> Decimal:
    return Decimal(str(value))


def _with_connectivity_blocker(
    truth: BinanceConnectivityTruth,
    *,
    blocker_code: str,
    blocker_message: str,
) -> BinanceConnectivityTruth:
    return BinanceConnectivityTruth(
        configured=truth.configured,
        api_key_present=truth.api_key_present,
        api_secret_present=truth.api_secret_present,
        connectivity_enabled=truth.connectivity_enabled,
        health_status=truth.health_status,
        ping_ok=truth.ping_ok,
        ping_latency_ms=truth.ping_latency_ms,
        account_read_allowed=truth.account_read_allowed,
        account_type=truth.account_type,
        checked_at=truth.checked_at,
        source=truth.source,
        blocker_code=blocker_code,
        blocker_message=blocker_message,
    )


def _is_step_aligned(*, qty: Decimal, min_qty: Decimal, step_size: Decimal) -> bool:
    if step_size <= 0:
        return False
    if qty < min_qty:
        return False
    steps = (qty - min_qty) / step_size
    return steps == steps.to_integral_value()


class Service:
    """Evaluate Binance Spot capability, connectivity, symbol rules, and pre-submit constraints."""

    def __init__(
        self,
        *,
        snapshot: BinancePrecheckSnapshot,
        connectivity_truth: BinanceConnectivityTruth,
    ) -> None:
        self._snapshot = snapshot
        self._connectivity_truth = connectivity_truth

    def evaluate_connectivity(self) -> BinanceConnectivityEvaluation:
        truth = self._connectivity_truth

        if not truth.connectivity_enabled:
            return BinanceConnectivityEvaluation(
                verdict=GateVerdict(
                    allowed=True,
                    code="BINANCE_CONNECTIVITY_SKIPPED",
                    scope="exchange_connectivity",
                    message="binance connectivity skipped",
                ),
                truth=_with_connectivity_blocker(
                    truth,
                    blocker_code="BINANCE_CONNECTIVITY_DISABLED",
                    blocker_message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_CONNECTIVITY_DISABLED"],
                ),
            )

        if not truth.api_key_present:
            return BinanceConnectivityEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_API_KEY_MISSING",
                    scope="exchange_connectivity",
                    message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_API_KEY_MISSING"],
                ),
                truth=_with_connectivity_blocker(
                    truth,
                    blocker_code="BINANCE_API_KEY_MISSING",
                    blocker_message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_API_KEY_MISSING"],
                ),
            )

        if not truth.api_secret_present:
            return BinanceConnectivityEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_API_SECRET_MISSING",
                    scope="exchange_connectivity",
                    message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_API_SECRET_MISSING"],
                ),
                truth=_with_connectivity_blocker(
                    truth,
                    blocker_code="BINANCE_API_SECRET_MISSING",
                    blocker_message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_API_SECRET_MISSING"],
                ),
            )

        if truth.health_status != 'OK':
            return BinanceConnectivityEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_HEALTH_UNAVAILABLE",
                    scope="exchange_connectivity",
                    message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_HEALTH_UNAVAILABLE"],
                ),
                truth=_with_connectivity_blocker(
                    truth,
                    blocker_code="BINANCE_HEALTH_UNAVAILABLE",
                    blocker_message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_HEALTH_UNAVAILABLE"],
                ),
            )

        if not truth.ping_ok:
            return BinanceConnectivityEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_PING_FAILED",
                    scope="exchange_connectivity",
                    message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_PING_FAILED"],
                ),
                truth=_with_connectivity_blocker(
                    truth,
                    blocker_code="BINANCE_PING_FAILED",
                    blocker_message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_PING_FAILED"],
                ),
            )

        if not truth.account_read_allowed:
            return BinanceConnectivityEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_ACCOUNT_READ_UNAVAILABLE",
                    scope="exchange_connectivity",
                    message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_ACCOUNT_READ_UNAVAILABLE"],
                ),
                truth=_with_connectivity_blocker(
                    truth,
                    blocker_code="BINANCE_ACCOUNT_READ_UNAVAILABLE",
                    blocker_message=BINANCE_CONNECTIVITY_REASON_REGISTRY["BINANCE_ACCOUNT_READ_UNAVAILABLE"],
                ),
            )

        return BinanceConnectivityEvaluation(
            verdict=GateVerdict(
                allowed=True,
                code="BINANCE_CONNECTIVITY_ALLOW",
                scope="exchange_connectivity",
                message="binance connectivity allow",
            ),
            truth=truth,
        )

    def evaluate(self, request: ExecutionRequest) -> BinancePrecheckEvaluation:
        capability = self._snapshot.capability

        if not capability.enabled:
            return BinancePrecheckEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_CAPABILITY_DISABLED",
                    scope="exchange_precheck",
                    message=BINANCE_PRECHECK_REASON_REGISTRY["BINANCE_CAPABILITY_DISABLED"],
                ),
                capability=capability,
                symbol_rule=None,
                normalized_qty=None,
                notional=None,
            )

        mode_supported = {
            "manual": capability.supports_manual,
            "assisted": capability.supports_assisted,
            "bounded_auto": capability.supports_bounded_auto,
        }.get(request.mode, False)

        if not mode_supported:
            return BinancePrecheckEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_MODE_UNSUPPORTED",
                    scope="exchange_precheck",
                    message=BINANCE_PRECHECK_REASON_REGISTRY["BINANCE_MODE_UNSUPPORTED"],
                ),
                capability=capability,
                symbol_rule=None,
                normalized_qty=None,
                notional=None,
            )

        symbol_rule = self._snapshot.symbol_rules.get(request.symbol)
        if symbol_rule is None:
            return BinancePrecheckEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_SYMBOL_UNSUPPORTED",
                    scope="exchange_precheck",
                    message=BINANCE_PRECHECK_REASON_REGISTRY["BINANCE_SYMBOL_UNSUPPORTED"],
                ),
                capability=capability,
                symbol_rule=None,
                normalized_qty=None,
                notional=None,
            )

        if symbol_rule.status != "TRADING":
            return BinancePrecheckEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_SYMBOL_NOT_TRADING",
                    scope="exchange_precheck",
                    message=BINANCE_PRECHECK_REASON_REGISTRY["BINANCE_SYMBOL_NOT_TRADING"],
                ),
                capability=capability,
                symbol_rule=symbol_rule,
                normalized_qty=None,
                notional=None,
            )

        try:
            qty = _to_decimal(request.requested_qty)
            min_qty = _to_decimal(symbol_rule.min_qty)
            step_size = _to_decimal(symbol_rule.step_size)
        except InvalidOperation:
            return BinancePrecheckEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_QTY_STEP_MISMATCH",
                    scope="exchange_precheck",
                    message=BINANCE_PRECHECK_REASON_REGISTRY["BINANCE_QTY_STEP_MISMATCH"],
                ),
                capability=capability,
                symbol_rule=symbol_rule,
                normalized_qty=None,
                notional=None,
            )

        if qty < min_qty:
            return BinancePrecheckEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_QTY_BELOW_MIN_QTY",
                    scope="exchange_precheck",
                    message=BINANCE_PRECHECK_REASON_REGISTRY["BINANCE_QTY_BELOW_MIN_QTY"],
                ),
                capability=capability,
                symbol_rule=symbol_rule,
                normalized_qty=float(qty),
                notional=None,
            )

        if not _is_step_aligned(qty=qty, min_qty=min_qty, step_size=step_size):
            return BinancePrecheckEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_QTY_STEP_MISMATCH",
                    scope="exchange_precheck",
                    message=BINANCE_PRECHECK_REASON_REGISTRY["BINANCE_QTY_STEP_MISMATCH"],
                ),
                capability=capability,
                symbol_rule=symbol_rule,
                normalized_qty=float(qty),
                notional=None,
            )

        if request.reference_price is None:
            return BinancePrecheckEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_REFERENCE_PRICE_MISSING",
                    scope="exchange_precheck",
                    message=BINANCE_PRECHECK_REASON_REGISTRY["BINANCE_REFERENCE_PRICE_MISSING"],
                ),
                capability=capability,
                symbol_rule=symbol_rule,
                normalized_qty=float(qty),
                notional=None,
            )

        if request.reference_price <= 0:
            return BinancePrecheckEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_INVALID_REFERENCE_PRICE",
                    scope="exchange_precheck",
                    message=BINANCE_PRECHECK_REASON_REGISTRY["BINANCE_INVALID_REFERENCE_PRICE"],
                ),
                capability=capability,
                symbol_rule=symbol_rule,
                normalized_qty=float(qty),
                notional=None,
            )

        notional = qty * _to_decimal(request.reference_price)
        min_notional = _to_decimal(symbol_rule.min_notional)

        if notional < min_notional:
            return BinancePrecheckEvaluation(
                verdict=GateVerdict(
                    allowed=False,
                    code="BINANCE_MIN_NOTIONAL_FAILED",
                    scope="exchange_precheck",
                    message=BINANCE_PRECHECK_REASON_REGISTRY["BINANCE_MIN_NOTIONAL_FAILED"],
                ),
                capability=capability,
                symbol_rule=symbol_rule,
                normalized_qty=float(qty),
                notional=float(notional),
            )

        return BinancePrecheckEvaluation(
            verdict=GateVerdict(
                allowed=True,
                code="BINANCE_PRECHECK_ALLOW",
                scope="exchange_precheck",
                message="binance precheck allow",
            ),
            capability=capability,
            symbol_rule=symbol_rule,
            normalized_qty=float(qty),
            notional=float(notional),
        )