"""Read-only runtime assembly for operator-facing API payloads."""

from __future__ import annotations

from platform.runtime.intelligence_surfaces import build_intelligence_runtime_surfaces
from platform.runtime.intelligence_surfaces import ensure_foundation_intelligence_runtime_surfaces
from modules.operator.application.service import AssistedTradingFoundationService
from modules.risk.application.models import OwnershipReservationTruth, OwnershipSnapshot, ReadinessSnapshot
from modules.trading.application.models import ExecutionIntentTruth, ExecutionRequest, OperatorControlTruth


def runtime_unavailable_payload(error: str, error_type: str) -> dict:
    """Build an operator-readable unavailable runtime payload."""

    return {
        "enabled": False,
        "exchange": "binance_spot",
        "configured": False,
        "market_data_ok": False,
        "account_read_enabled": False,
        "account_read_ok": False,
        "account_type": None,
        "can_trade": None,
        "health": {
            "ping_ok": False,
            "ping_latency_ms": None,
            "checked_at": "api-unavailable",
        },
        "time_sync": {
            "server_time_ms": None,
            "local_time_ms": None,
            "clock_offset_ms": None,
            "synced_at": "api-unavailable",
            "time_sync_ok": False,
            "max_allowed_offset_ms": None,
            "absolute_offset_ms": None,
            "repair_required": False,
            "repair_supported": True,
            "repair_requires_admin": True,
            "repair_command": r"powershell -ExecutionPolicy Bypass -File scripts\repair_time_sync_windows.ps1",
            "repair_hint": "Binance runtime недоступен; сначала восстановите runtime, затем повторите time-sync check.",
            "primary_reason": "BINANCE_RUNTIME_UNAVAILABLE",
            "source": "binance_rest_server_time",
        },
        "symbols": [],
        "tickers": [],
        "balances": [],
        "bnb_reserve": {
            "enabled": False,
            "reserve_symbol": "BNBUSDT",
            "min_qty": 0.0,
            "rebuy_qty": 0.0,
            "current_qty": 0.0,
            "reserve_needed": False,
        },
        "primary_symbol": "BTCUSDT",
        "primary_reason": "BINANCE_RUNTIME_UNAVAILABLE",
        "stream_readiness": build_binance_stream_readiness(
            primary_reason="BINANCE_RUNTIME_UNAVAILABLE",
            market_data_ok=False,
            account_read_ok=False,
        ),
        "market_stream_runtime": build_market_data_stream_runtime_skeleton(
            primary_symbol="BTCUSDT",
            primary_reason="BINANCE_RUNTIME_UNAVAILABLE",
            market_data_ok=False,
        ),
        "market_snapshot_merge": build_market_stream_snapshot_merge_policy({
            "primary_symbol": "BTCUSDT",
            "primary_reason": "BINANCE_RUNTIME_UNAVAILABLE",
            "market_data_ok": False,
            "markets": [],
            "market_stream_runtime": build_market_data_stream_runtime_skeleton(
                primary_symbol="BTCUSDT",
                primary_reason="BINANCE_RUNTIME_UNAVAILABLE",
                market_data_ok=False,
            ),
        }),
        "market_stream_transport_plan": build_market_stream_live_transport_plan({
            "primary_symbol": "BTCUSDT",
            "primary_reason": "BINANCE_RUNTIME_UNAVAILABLE",
            "market_data_ok": False,
            "market_stream_runtime": build_market_data_stream_runtime_skeleton(
                primary_symbol="BTCUSDT",
                primary_reason="BINANCE_RUNTIME_UNAVAILABLE",
                market_data_ok=False,
            ),
        }),
        "market_stream_runtime_boundary": build_market_stream_live_runtime_boundary({
            "primary_symbol": "BTCUSDT",
            "primary_reason": "BINANCE_RUNTIME_UNAVAILABLE",
            "market_data_ok": False,
            "market_stream_transport_plan": build_market_stream_live_transport_plan({
                "primary_symbol": "BTCUSDT",
                "primary_reason": "BINANCE_RUNTIME_UNAVAILABLE",
                "market_data_ok": False,
                "market_stream_runtime": build_market_data_stream_runtime_skeleton(
                    primary_symbol="BTCUSDT",
                    primary_reason="BINANCE_RUNTIME_UNAVAILABLE",
                    market_data_ok=False,
                ),
            }),
        }),
        "market_stream_snapshot_candidate": build_market_stream_snapshot_candidate({
            "primary_symbol": "BTCUSDT",
            "primary_reason": "BINANCE_RUNTIME_UNAVAILABLE",
            "market_data_ok": False,
        }),
        "user_data_stream_readiness": build_user_data_stream_readiness({
            "primary_reason": "BINANCE_RUNTIME_UNAVAILABLE",
            "account_read_ok": False,
            "account_read_enabled": False,
        }),
        "user_data_stream_runtime": build_user_data_stream_runtime_skeleton({
            "primary_reason": "BINANCE_RUNTIME_UNAVAILABLE",
            "account_read_ok": False,
            "account_read_enabled": False,
            "user_data_stream_readiness": build_user_data_stream_readiness({
                "primary_reason": "BINANCE_RUNTIME_UNAVAILABLE",
                "account_read_ok": False,
                "account_read_enabled": False,
            }),
        }),
        "journal_events": [],
        "error": error,
        "error_type": error_type,
    }


def build_binance_stream_readiness(
    *,
    primary_reason: str,
    market_data_ok: bool,
    account_read_ok: bool,
) -> dict:
    """Build a read-only Binance stream readiness surface without opening streams."""

    return {
        "enabled": False,
        "overall_status": "NOT_CONFIGURED",
        "primary_reason": "STREAM_RUNTIME_NOT_CONFIGURED",
        "source": "platform.runtime.stream_readiness",
        "mode": "readiness_only",
        "official_docs": {
            "market_streams": "Binance Spot WebSocket Streams",
            "user_data_stream": "Binance Spot WebSocket API User Data Stream",
        },
        "limits": {
            "connection_ttl_hours": 24,
            "incoming_messages_per_second": 5,
            "max_streams_per_connection": 1024,
            "connection_attempts_per_5m_per_ip": 300,
        },
        "streams": [
            {
                "name": "market_data",
                "kind": "public_market_stream",
                "status": "READY_FOR_SKELETON" if market_data_ok else "WAITING_FOR_MARKET_TRUTH",
                "required_for": "live market freshness / bid-ask / candles",
                "last_event_at": None,
                "lag_ms": None,
                "reconnect_required": False,
                "primary_reason": "MARKET_DATA_RUNTIME_CONFIRMED" if market_data_ok else primary_reason,
            },
            {
                "name": "user_data",
                "kind": "signed_account_stream",
                "status": "READY_FOR_SKELETON" if account_read_ok else "WAITING_FOR_ACCOUNT_READ_TRUTH",
                "required_for": "account updates / order updates / fills",
                "last_event_at": None,
                "lag_ms": None,
                "reconnect_required": False,
                "primary_reason": "SIGNED_ACCOUNT_READ_CONFIRMED" if account_read_ok else primary_reason,
            },
            {
                "name": "execution_reports",
                "kind": "signed_order_event_stream",
                "status": "BLOCKED_UNTIL_USER_DATA_STREAM",
                "required_for": "order status / fill truth after future submit path",
                "last_event_at": None,
                "lag_ms": None,
                "reconnect_required": False,
                "primary_reason": "USER_DATA_STREAM_NOT_CONFIGURED",
            },
        ],
        "notes": [
            "Readiness surface only: No WebSocket connection is opened in this stage.",
            "No listenKey/deprecated stream path is introduced.",
            "No execution authority or exchange submit is created.",
        ],
    }


def build_market_data_stream_runtime_skeleton(
    *,
    primary_symbol: str,
    primary_reason: str,
    market_data_ok: bool,
) -> dict:
    """Build a public/read-only Binance market stream runtime skeleton without opening sockets."""

    normalized_symbol = (primary_symbol or "BTCUSDT").lower()
    status = "SKELETON_READY" if market_data_ok else "WAITING_FOR_MARKET_TRUTH"

    return {
        "enabled": False,
        "status": status,
        "mode": "skeleton_only",
        "source": "platform.runtime.market_stream_skeleton",
        "primary_symbol": primary_symbol or "BTCUSDT",
        "primary_reason": "MARKET_DATA_RUNTIME_CONFIRMED" if market_data_ok else primary_reason,
        "websocket_connected": False,
        "connection_opened": False,
        "reconnect_required": False,
        "last_event_at": None,
        "lag_ms": None,
        "endpoint": "wss://stream.binance.com:9443/stream",
        "planned_streams": [
            f"{normalized_symbol}@bookTicker",
            f"{normalized_symbol}@trade",
            f"{normalized_symbol}@kline_1m",
        ],
        "limits": {
            "connection_ttl_hours": 24,
            "incoming_messages_per_second": 5,
            "max_streams_per_connection": 1024,
            "connection_attempts_per_5m_per_ip": 300,
        },
        "notes": [
            "Skeleton only: no WebSocket connection is opened in this stage.",
            "Public market stream must arrive before signed user-data stream.",
            "REST snapshot remains canonical until stream merge is explicitly implemented.",
        ],
    }


def build_market_stream_snapshot_merge_policy(runtime_payload: dict) -> dict:
    """Build an explicit REST/stream market snapshot merge policy without merging data."""

    markets = runtime_payload.get("markets", [])
    primary_symbol = runtime_payload.get("primary_symbol") or "BTCUSDT"
    primary_market = next((item for item in markets if item.get("symbol") == primary_symbol), None)
    if primary_market is None and markets:
        primary_market = markets[0]

    market_stream_runtime = runtime_payload.get("market_stream_runtime") or {}
    stream_connected = bool(market_stream_runtime.get("websocket_connected"))
    stream_last_event_at = market_stream_runtime.get("last_event_at")
    stream_lag_ms = market_stream_runtime.get("lag_ms")
    rest_snapshot_at = (
        (primary_market or {}).get("updated_at")
        or runtime_payload.get("time_sync", {}).get("server_time_iso")
        or runtime_payload.get("health", {}).get("checked_at")
        or "runtime"
    )

    return {
        "enabled": False,
        "status": "REST_SNAPSHOT_CANONICAL",
        "mode": "policy_only",
        "source": "platform.runtime.market_snapshot_merge_policy",
        "primary_symbol": primary_symbol,
        "canonical_source": "rest_snapshot",
        "candidate_source": "market_stream_runtime",
        "rest_snapshot_at": rest_snapshot_at,
        "stream_last_event_at": stream_last_event_at,
        "stream_lag_ms": stream_lag_ms,
        "stream_connected": stream_connected,
        "stream_merge_allowed": False,
        "primary_reason": (
            "STREAM_CANDIDATE_NOT_CONNECTED"
            if not stream_connected
            else "STREAM_CANDIDATE_REQUIRES_EXPLICIT_MERGE_GATE"
        ),
        "rules": [
            "REST snapshot remains canonical until stream snapshot merge is explicitly enabled.",
            "Public market stream candidate may inform freshness only after lag and event-time checks exist.",
            "Stream candidate must not overwrite REST snapshot truth in this stage.",
            "User data stream and execution reports are out of scope for market snapshot merge.",
        ],
    }


def build_market_stream_live_transport_plan(runtime_payload: dict) -> dict:
    """Build an explicit public market stream transport plan without opening sockets."""

    market_stream_runtime = runtime_payload.get("market_stream_runtime") or {}
    limits = market_stream_runtime.get("limits") or {}
    primary_symbol = runtime_payload.get("primary_symbol") or market_stream_runtime.get("primary_symbol") or "BTCUSDT"
    planned_streams = market_stream_runtime.get("planned_streams") or []
    market_data_ok = bool(runtime_payload.get("market_data_ok"))

    return {
        "enabled": False,
        "status": "PLAN_READY" if market_data_ok else "WAITING_FOR_MARKET_TRUTH",
        "mode": "transport_plan_only",
        "source": "platform.runtime.market_stream_transport_plan",
        "primary_symbol": primary_symbol,
        "primary_reason": "MARKET_DATA_RUNTIME_CONFIRMED" if market_data_ok else runtime_payload.get("primary_reason") or "MARKET_STREAM_TRANSPORT_WAITING_FOR_MARKET_TRUTH",
        "endpoint": market_stream_runtime.get("endpoint") or "wss://stream.binance.com:9443/stream",
        "planned_streams": planned_streams,
        "connection_opened": False,
        "websocket_worker_required": True,
        "process_boundary": {
            "owner": "platform.runtime.market_stream_worker",
            "ui_authority": "read_only",
            "execution_authority": "none",
            "user_data_stream": "out_of_scope",
        },
        "ping_pong_policy": {
            "connection_ttl_hours": limits.get("connection_ttl_hours") or 24,
            "server_ping_interval_seconds": 20,
            "pong_timeout_seconds": 60,
            "client_unsolicited_pong_allowed": True,
        },
        "message_budget": {
            "incoming_messages_per_second": limits.get("incoming_messages_per_second") or 5,
            "max_streams_per_connection": limits.get("max_streams_per_connection") or 1024,
            "connection_attempts_per_5m_per_ip": limits.get("connection_attempts_per_5m_per_ip") or 300,
            "subscribe_unsubscribe_counts_against_budget": True,
        },
        "reconnect_policy": {
            "enabled": False,
            "strategy": "exponential_backoff_with_jitter",
            "initial_delay_ms": 1000,
            "max_delay_ms": 60000,
            "preemptive_reconnect_before_ttl_minutes": 5,
        },
        "staleness_policy": {
            "last_event_required": True,
            "lag_ms_warn_threshold": 3000,
            "lag_ms_offline_threshold": 15000,
            "event_time_required_before_snapshot_merge": True,
        },
        "stop_conditions": [
            "operator_shutdown",
            "runtime_kill_switch",
            "message_budget_exceeded",
            "reconnect_budget_exceeded",
            "invalid_stream_payload",
        ],
        "failure_semantics": [
            "Transport failure must surface as DEGRADED/OFFLINE journal evidence.",
            "Transport failure must not change execution authority.",
            "REST snapshot remains canonical until explicit stream merge gate exists.",
        ],
        "notes": [
            "Transport plan only: no WebSocket connection is opened in this stage.",
            "Public market stream transport must arrive before signed user-data stream runtime.",
            "UI reads this surface as evidence only and cannot control the socket.",
        ],
    }


def build_market_stream_live_runtime_boundary(runtime_payload: dict) -> dict:
    """Build a public market stream runtime boundary without starting a worker."""

    transport_plan = runtime_payload.get("market_stream_transport_plan") or {}
    primary_symbol = runtime_payload.get("primary_symbol") or transport_plan.get("primary_symbol") or "BTCUSDT"
    market_data_ok = bool(runtime_payload.get("market_data_ok"))
    plan_ready = transport_plan.get("status") == "PLAN_READY"

    return {
        "enabled": False,
        "status": "BOUNDARY_READY" if market_data_ok and plan_ready else "WAITING_FOR_TRANSPORT_PLAN",
        "mode": "runtime_boundary_only",
        "source": "platform.runtime.market_stream_runtime_boundary",
        "primary_symbol": primary_symbol,
        "primary_reason": (
            "MARKET_STREAM_TRANSPORT_PLAN_CONFIRMED"
            if market_data_ok and plan_ready
            else runtime_payload.get("primary_reason") or "MARKET_STREAM_RUNTIME_BOUNDARY_WAITING_FOR_PLAN"
        ),
        "worker": {
            "owner": "platform.runtime.market_stream_worker",
            "state": "NOT_STARTED",
            "pid": None,
            "started_at": None,
            "stopped_at": None,
            "last_heartbeat_at": None,
            "supervisor_required": True,
        },
        "authority_boundary": {
            "ui_authority": "read_only",
            "api_route_authority": "read_only_snapshot",
            "execution_authority": "none",
            "exchange_submit_authority": "none",
            "user_data_stream": "out_of_scope",
        },
        "input_contract": {
            "transport_plan_required": True,
            "planned_streams_required": True,
            "market_data_runtime_required": True,
            "api_keys_required": False,
            "signed_account_required": False,
        },
        "output_contract": {
            "writes_snapshot_candidate": False,
            "writes_rest_snapshot": False,
            "writes_account_state": False,
            "writes_order_state": False,
            "emits_journal_evidence": True,
        },
        "allowed_states": [
            "NOT_STARTED",
            "STARTING",
            "CONNECTED",
            "DEGRADED",
            "RECONNECTING",
            "OFFLINE",
            "STOPPED",
        ],
        "allowed_transitions": [
            "NOT_STARTED->STARTING",
            "STARTING->CONNECTED",
            "CONNECTED->DEGRADED",
            "DEGRADED->RECONNECTING",
            "RECONNECTING->CONNECTED",
            "RECONNECTING->OFFLINE",
            "CONNECTED->STOPPED",
            "OFFLINE->STOPPED",
        ],
        "stop_conditions": transport_plan.get("stop_conditions") or [
            "operator_shutdown",
            "runtime_kill_switch",
            "message_budget_exceeded",
            "reconnect_budget_exceeded",
            "invalid_stream_payload",
        ],
        "guardrails": [
            "Runtime boundary only: no worker is started in this stage.",
            "API route must not own WebSocket lifecycle.",
            "UI must not control start/stop/reconnect.",
            "REST snapshot remains canonical until explicit stream candidate and merge gates exist.",
            "User data stream must be implemented as a separate signed/account-sensitive boundary.",
        ],
    }


def build_market_stream_snapshot_candidate(runtime_payload: dict) -> dict:
    """Build a public market stream snapshot candidate contract without writing market truth."""

    market_stream_runtime = runtime_payload.get("market_stream_runtime") or {}
    transport_plan = runtime_payload.get("market_stream_transport_plan") or {}
    runtime_boundary = runtime_payload.get("market_stream_runtime_boundary") or {}
    primary_symbol = (
        runtime_payload.get("primary_symbol")
        or runtime_boundary.get("primary_symbol")
        or transport_plan.get("primary_symbol")
        or "BTCUSDT"
    )
    planned_streams = transport_plan.get("planned_streams") or market_stream_runtime.get("planned_streams") or []
    boundary_ready = runtime_boundary.get("status") == "BOUNDARY_READY"
    market_data_ok = bool(runtime_payload.get("market_data_ok"))

    return {
        "enabled": False,
        "status": "CANDIDATE_GATE_READY" if market_data_ok and boundary_ready else "WAITING_FOR_RUNTIME_BOUNDARY",
        "mode": "snapshot_candidate_contract_only",
        "source": "platform.runtime.market_stream_snapshot_candidate",
        "primary_symbol": primary_symbol,
        "primary_reason": (
            "MARKET_STREAM_RUNTIME_BOUNDARY_CONFIRMED"
            if market_data_ok and boundary_ready
            else runtime_payload.get("primary_reason") or "MARKET_STREAM_SNAPSHOT_CANDIDATE_WAITING_FOR_BOUNDARY"
        ),
        "canonical_source": "rest_snapshot",
        "candidate_source": "market_stream_runtime_boundary",
        "rest_snapshot_remains_canonical": True,
        "candidate_writes_enabled": False,
        "stream_connected": False,
        "last_event_at": None,
        "last_event_type": None,
        "last_event_stream": None,
        "lag_ms": None,
        "merge_allowed": False,
        "accepted_streams": planned_streams,
        "accepted_event_types": ["bookTicker", "trade", "kline"],
        "event_time_policy": {
            "trade_event_time_field": "E",
            "trade_trade_time_field": "T",
            "kline_event_time_field": "E",
            "kline_open_time_field": "k.t",
            "kline_close_time_field": "k.T",
            "book_ticker_event_time_field": None,
            "book_ticker_receive_time_required": True,
            "book_ticker_update_id_field": "u",
        },
        "candidate_schema": {
            "bid_ask": ["bid_price", "bid_qty", "ask_price", "ask_qty", "book_update_id"],
            "last_trade": ["last_price", "last_qty", "trade_id", "trade_time"],
            "kline_1m": ["open", "high", "low", "close", "volume", "is_closed"],
        },
        "freshness_gate": {
            "lag_ms_warn_threshold": (transport_plan.get("staleness_policy") or {}).get("lag_ms_warn_threshold") or 3000,
            "lag_ms_offline_threshold": (transport_plan.get("staleness_policy") or {}).get("lag_ms_offline_threshold") or 15000,
            "event_time_required_before_merge": True,
        },
        "guardrails": [
            "Snapshot candidate only: no WebSocket connection is opened in this stage.",
            "Candidate must not overwrite REST snapshot truth.",
            "Candidate must reject unsupported stream names or event types.",
            "BookTicker candidate must use receive-time freshness because Spot bookTicker payload has no event time field.",
            "User data stream and execution reports are out of scope for market snapshot candidate.",
        ],
    }


def build_user_data_stream_readiness(runtime_payload: dict) -> dict:
    """Build a signed/account-sensitive user data stream readiness contract without subscribing."""

    account_read_ok = bool(runtime_payload.get("account_read_ok"))
    account_read_enabled = bool(runtime_payload.get("account_read_enabled"))
    primary_reason = runtime_payload.get("primary_reason") or "SIGNED_ACCOUNT_READ_NOT_CONFIRMED"

    return {
        "enabled": False,
        "status": "READINESS_READY" if account_read_ok else "WAITING_FOR_ACCOUNT_READ_TRUTH",
        "mode": "signed_readiness_only",
        "source": "platform.runtime.user_data_stream_readiness",
        "primary_reason": "SIGNED_ACCOUNT_READ_CONFIRMED" if account_read_ok else primary_reason,
        "account_read_enabled": account_read_enabled,
        "account_read_ok": account_read_ok,
        "websocket_connection_opened": False,
        "subscription_started": False,
        "listen_key_path_allowed": False,
        "execution_authority": "none",
        "exchange_submit_authority": "none",
        "auth_contract": {
            "websocket_api_required": True,
            "api_key_required": True,
            "signature_required": True,
            "session_logon_supported": True,
            "subscribe_signature_supported": True,
            "listen_key_path_deprecated": True,
            "ed25519_session_logon_preferred": True,
        },
        "subscription_contract": {
            "subscription_id_required": True,
            "one_active_subscription_per_account_per_connection": True,
            "active_subscriptions_limit_per_session": 1000,
            "lifetime_subscriptions_limit_per_session": 65535,
        },
        "accepted_events": [
            "outboundAccountPosition",
            "balanceUpdate",
            "executionReport",
            "listStatus",
            "eventStreamTerminated",
            "externalLockUpdate",
        ],
        "event_time_policy": {
            "event_time_field": "E",
            "account_update_time_field": "u",
            "transaction_time_field": "T",
            "subscription_id_required": True,
        },
        "read_model_targets": {
            "balances": "candidate_only",
            "orders": "candidate_only",
            "fills": "candidate_only",
            "account_locks": "candidate_only",
        },
        "guardrails": [
            "User data stream readiness only: no WebSocket API session is opened in this stage.",
            "No listenKey/deprecated wss://stream.binance.com user-data path is introduced.",
            "Account/order/fill events remain read-only candidates until runtime skeleton and merge gates exist.",
            "Execution reports must not create exchange submit authority.",
            "UI can read this surface only as operator evidence.",
        ],
    }


def build_user_data_stream_runtime_skeleton(runtime_payload: dict) -> dict:
    """Build a signed user data stream runtime skeleton without opening a session."""

    readiness = runtime_payload.get("user_data_stream_readiness") or {}
    account_read_ok = bool(runtime_payload.get("account_read_ok"))
    account_read_enabled = bool(runtime_payload.get("account_read_enabled"))
    readiness_ready = readiness.get("status") == "READINESS_READY"
    subscription_contract = readiness.get("subscription_contract") or {}
    accepted_events = readiness.get("accepted_events") or [
        "outboundAccountPosition",
        "balanceUpdate",
        "executionReport",
        "listStatus",
        "eventStreamTerminated",
        "externalLockUpdate",
    ]

    return {
        "enabled": False,
        "status": "SKELETON_READY" if account_read_ok and readiness_ready else "WAITING_FOR_READINESS",
        "mode": "runtime_skeleton_only",
        "source": "platform.runtime.user_data_stream_runtime_skeleton",
        "primary_reason": (
            "USER_DATA_STREAM_READINESS_CONFIRMED"
            if account_read_ok and readiness_ready
            else runtime_payload.get("primary_reason") or "USER_DATA_STREAM_RUNTIME_WAITING_FOR_READINESS"
        ),
        "account_read_enabled": account_read_enabled,
        "account_read_ok": account_read_ok,
        "endpoint": "wss://ws-api.binance.com:443/ws-api/v3",
        "testnet_endpoint": "wss://ws-api.testnet.binance.vision/ws-api/v3",
        "websocket_api_session_opened": False,
        "session_authenticated": False,
        "subscription_started": False,
        "subscription_id": None,
        "subscription_active": False,
        "listen_key_path_allowed": False,
        "worker": {
            "owner": "platform.runtime.user_data_stream_worker",
            "state": "NOT_STARTED",
            "pid": None,
            "started_at": None,
            "stopped_at": None,
            "last_heartbeat_at": None,
            "supervisor_required": True,
        },
        "authority_boundary": {
            "ui_authority": "read_only",
            "api_route_authority": "read_only_snapshot",
            "execution_authority": "none",
            "exchange_submit_authority": "none",
            "account_state_write_authority": "none",
            "order_state_write_authority": "none",
            "fill_state_write_authority": "none",
        },
        "auth_sequence": [
            "connect_websocket_api_session",
            "session.logon_or_signature_subscription",
            "session.status",
            "userDataStream.subscribe_or_userDataStream.subscribe.signature",
            "session.subscriptions",
            "userDataStream.unsubscribe_on_stop",
        ],
        "subscription_methods": {
            "authenticated_session": "userDataStream.subscribe",
            "signature_subscription": "userDataStream.subscribe.signature",
            "status_probe": "session.status",
            "active_subscription_flag": "userDataStream",
        },
        "limits": {
            "connection_ttl_hours": 24,
            "server_ping_interval_seconds": 20,
            "pong_timeout_seconds": 60,
            "session_logon_weight": 2,
            "subscription_request_weight": 2,
            "active_subscriptions_limit_per_session": subscription_contract.get("active_subscriptions_limit_per_session") or 1000,
            "lifetime_subscriptions_limit_per_session": subscription_contract.get("lifetime_subscriptions_limit_per_session") or 65535,
            "one_active_subscription_per_account_per_connection": bool(
                subscription_contract.get("one_active_subscription_per_account_per_connection", True)
            ),
        },
        "accepted_events": accepted_events,
        "event_envelope": {
            "subscription_id_required": True,
            "event_time_field": "E",
            "event_payload_format": "JSON",
            "timestamps_default_unit": "milliseconds",
        },
        "candidate_targets": {
            "balances": "candidate_only",
            "orders": "candidate_only",
            "fills": "candidate_only",
            "account_locks": "candidate_only",
        },
        "output_contract": {
            "writes_account_state": False,
            "writes_order_state": False,
            "writes_fill_state": False,
            "writes_execution_intent": False,
            "emits_journal_evidence": True,
        },
        "stop_conditions": [
            "operator_shutdown",
            "runtime_kill_switch",
            "session_logout",
            "eventStreamTerminated",
            "subscription_inactive",
            "auth_failed",
            "subscription_limit_exceeded",
            "invalid_user_data_event",
        ],
        "guardrails": [
            "Runtime skeleton only: no WebSocket API session is opened in this stage.",
            "No userDataStream.subscribe request is sent in this stage.",
            "No listenKey/deprecated wss://stream.binance.com user-data path is introduced.",
            "executionReport remains read-only event input and must not create exchange submit authority.",
            "Account/order/fill events must remain candidates until explicit merge gates exist.",
            "UI can read this surface only as operator evidence.",
        ],
    }


def _intelligence_diagnostics_status_label(health_status: object) -> str:
    """Translate diagnostics health status for operator-facing journal rows."""

    status = str(health_status or "unavailable").lower()
    labels = {
        "green": "НОРМА",
        "yellow": "ВНИМАНИЕ",
        "red": "БЛОК",
        "unavailable": "НЕТ ДАННЫХ",
    }
    return labels.get(status, "НЕТ ДАННЫХ")


def _signal_source_readiness_status_label(status: object) -> str:
    """Translate signal-source readiness status for operator-facing journal rows."""

    normalized = str(status or "unavailable").lower()
    labels = {
        "ready": "ГОТОВО",
        "partial": "ЧАСТИЧНО ГОТОВО",
        "degraded": "ВНИМАНИЕ",
        "blocked": "БЛОК",
        "unavailable": "НЕТ ДАННЫХ",
    }
    return labels.get(normalized, "НЕТ ДАННЫХ")


def _market_context_status_label(status: object) -> str:
    """Translate market-context status for operator-facing journal rows."""

    normalized = str(status or "unavailable").lower()
    labels = {
        "ready": "ГОТОВО",
        "degraded": "ВНИМАНИЕ",
        "blocked": "БЛОК",
        "unavailable": "НЕТ ДАННЫХ",
    }
    return labels.get(normalized, "НЕТ ДАННЫХ")


def _journal_event_status_label(status: object) -> str:
    """Translate runtime event status codes for screen-facing journal rows."""

    raw = str(status or "UNAVAILABLE")
    if any("а" <= char.lower() <= "я" for char in raw):
        return raw
    labels = {
        "OK": "НОРМА",
        "DEGRADED": "ВНИМАНИЕ",
        "NOT_CONFIGURED": "НЕ НАСТРОЕНО",
        "UNAVAILABLE": "НЕТ ДАННЫХ",
        "READY_FOR_SKELETON": "ГОТОВО К КАРКАСУ",
        "WAITING_FOR_MARKET_TRUTH": "ЖДЁТ ДАННЫЕ РЫНКА",
        "WAITING_FOR_ACCOUNT_READ_TRUTH": "ЖДЁТ ЧТЕНИЕ АККАУНТА",
        "WAITING_FOR_TRANSPORT_PLAN": "ЖДЁТ ПЛАН ТРАНСПОРТА",
        "WAITING_FOR_RUNTIME_BOUNDARY": "ЖДЁТ ГРАНИЦУ ЗАПУСКА",
        "WAITING_FOR_READINESS": "ЖДЁТ ГОТОВНОСТЬ",
        "SKELETON_READY": "КАРКАС ГОТОВ",
        "SKELETON_NOT_READY": "КАРКАС НЕ ГОТОВ",
        "REST_SNAPSHOT_CANONICAL": "REST-СНИМОК ОСНОВНОЙ",
        "PLAN_READY": "ПЛАН ГОТОВ",
        "TRANSPORT_PLAN_NOT_READY": "ПЛАН ТРАНСПОРТА НЕ ГОТОВ",
        "BOUNDARY_READY": "ГРАНИЦА ГОТОВА",
        "RUNTIME_BOUNDARY_NOT_READY": "ГРАНИЦА ЗАПУСКА НЕ ГОТОВА",
        "CANDIDATE_GATE_READY": "КАНДИДАТ ГОТОВ",
        "SNAPSHOT_CANDIDATE_NOT_READY": "КАНДИДАТ НЕ ГОТОВ",
        "READINESS_READY": "ГОТОВНОСТЬ ЕСТЬ",
        "USER_DATA_STREAM_READINESS_NOT_READY": "ГОТОВНОСТЬ НЕ ПОДТВЕРЖДЕНА",
        "USER_DATA_STREAM_RUNTIME_SKELETON_NOT_READY": "КАРКАС НЕ ГОТОВ",
        "AWAITING_OPERATOR_REVIEW": "ЖДЁТ ПРОВЕРКИ ОПЕРАТОРОМ",
        "READY_FOR_REVIEW": "ГОТОВО К ПРОВЕРКЕ",
        "AWAITING_CONFIRM": "ЖДЁТ ПОДТВЕРЖДЕНИЯ",
        "gate_only": "ТОЛЬКО ПРОВЕРКА",
        "controlled_confirm_blocked": "ПОДТВЕРЖДЕНИЕ ЗАБЛОКИРОВАНО",
        "confirm_preview_ready": "ПРЕВЬЮ ПОДТВЕРЖДЕНИЯ ГОТОВО",
    }
    return labels.get(raw, "НЕТ ДАННЫХ")


def _journal_event_reason_label(reason: object) -> str:
    """Translate runtime reason codes for screen-facing journal details."""

    raw = str(reason or "NONE")
    labels = {
        "NONE": "Причина не указана",
        "BINANCE_RUNTIME_UNAVAILABLE": "Серверный контур Binance недоступен",
        "STREAM_RUNTIME_NOT_CONFIGURED": "Потоки ещё не настроены",
        "MARKET_DATA_RUNTIME_CONFIRMED": "Данные рынка подтверждены",
        "PRIMARY_MARKET_RUNTIME_CONFIRMED": "Основной рынок подтверждён",
        "SIGNED_ACCOUNT_READ_CONFIRMED": "Подписанное чтение аккаунта подтверждено",
        "SIGNED_ACCOUNT_READ_NOT_CONFIRMED": "Подписанное чтение аккаунта не подтверждено",
        "STREAM_CANDIDATE_NOT_CONNECTED": "Кандидат потока не подключён",
        "STREAM_CANDIDATE_REQUIRES_EXPLICIT_MERGE_GATE": "Кандидат потока ждёт отдельный gate слияния",
        "REST_SNAPSHOT_REMAINS_CANONICAL": "REST-снимок остаётся основным источником",
        "MARKET_STREAM_RUNTIME_SKELETON_ONLY": "Каркас рыночного потока: подключение ещё не открыто",
        "MARKET_STREAM_TRANSPORT_PLAN_ONLY": "План транспорта рыночного потока: подключение ещё не открыто",
        "MARKET_STREAM_TRANSPORT_WAITING_FOR_MARKET_TRUTH": "Транспорт рыночного потока ждёт подтверждения данных рынка",
        "MARKET_STREAM_TRANSPORT_PLAN_CONFIRMED": "План транспорта рыночного потока подтверждён",
        "MARKET_STREAM_RUNTIME_BOUNDARY_ONLY": "Граница запуска рыночного потока: worker ещё не запущен",
        "MARKET_STREAM_RUNTIME_BOUNDARY_WAITING_FOR_PLAN": "Граница запуска рыночного потока ждёт план транспорта",
        "MARKET_STREAM_RUNTIME_BOUNDARY_CONFIRMED": "Граница запуска рыночного потока подтверждена",
        "MARKET_STREAM_SNAPSHOT_CANDIDATE_ONLY": "Кандидат снимка рыночного потока: записи запрещены",
        "MARKET_STREAM_SNAPSHOT_CANDIDATE_WAITING_FOR_BOUNDARY": "Кандидат снимка ждёт границу запуска рыночного потока",
        "USER_DATA_STREAM_READINESS_CONFIRMED": "Готовность пользовательского потока подтверждена",
        "USER_DATA_STREAM_READINESS_ONLY": "Готовность пользовательского потока: подписка ещё не открыта",
        "USER_DATA_STREAM_RUNTIME_WAITING_FOR_READINESS": "Каркас пользовательского потока ждёт готовность",
        "USER_DATA_STREAM_RUNTIME_SKELETON_ONLY": "Каркас пользовательского потока: сессия ещё не открыта",
        "USER_DATA_STREAM_NOT_CONFIGURED": "Пользовательский поток не настроен",
        "OPERATOR_NOT_ARMED": "Оператор не армирован",
        "OPERATOR_REQUEST_PREVIEW_UNAVAILABLE": "Превью запроса оператора недоступно",
        "MANUAL_CONFIRM_PREVIEW_UNAVAILABLE": "Превью ручного подтверждения недоступно",
        "OPERATOR_ACTION_FLOW_PREVIEW_UNAVAILABLE": "Превью пути действия оператора недоступно",
        "SIGNAL_SOURCE_MARKET_DATA_NOT_CONFIRMED": "Рыночные данные для signal sources не подтверждены",
        "SIGNAL_SOURCE_TIME_SYNC_NOT_CONFIRMED": "Синхронизация времени для signal sources не подтверждена",
        "STRATEGY_SIGNAL_RUNTIME_NOT_CONFIGURED": "Strategy-derived signal runtime ещё не настроен",
        "INDICATOR_SIGNAL_RUNTIME_NOT_CONFIGURED": "Indicator-derived signal runtime ещё не настроен",
        "OPERATOR_RESEARCH_READ_ONLY_FOUNDATION": "Operator research source доступен только как read-only foundation",
        "EXTERNAL_REFERENCE_READ_ONLY_FOUNDATION": "External reference source доступен только как read-only foundation",
        "EXTERNAL_INTELLIGENCE_SKELETON_ONLY": "Внешний контур зафиксирован только как skeleton-only foundation",
        "SIGNAL_OBSERVATION_RUNTIME_NOT_CONFIGURED": "Runtime наблюдений сигналов ещё не настроен",
        "FUTURE_VENUE_REGISTRY_FOUNDATION_ONLY": "Реестр venue зафиксирован только как foundation",
        "MARKET_CONTEXT_FOUNDATION_READY": "Foundation контекста рынка подтверждён",
        "MARKET_CONTEXT_PRIMARY_MARKET_UNAVAILABLE": "Контекст рынка не подтверждён: основной рынок недоступен",
        "MARKET_CONTEXT_TIME_SYNC_NOT_CONFIRMED": "Контекст рынка частичный: синхронизация времени не подтверждена",
        "MARKET_CONTEXT_SPREAD_UNAVAILABLE": "Контекст рынка частичный: bid/ask недоступны",
        "MARKET_CONTEXT_SPREAD_WIDE": "Контекст рынка предупреждает о широком спреде",
        "MARKET_CONTEXT_QUOTE_VOLUME_LOW": "Контекст рынка предупреждает о низкой ликвидности",
        "Operator request surface collected": "Поверхность запроса оператора собрана",
        "Manual confirm preview collected": "Поверхность ручного подтверждения собрана",
    }
    return labels.get(raw, raw if any("а" <= char.lower() <= "я" for char in raw) else "Причина не переведена")


def build_runtime_journal_events(runtime_payload: dict) -> list[dict]:
    """Build an honest read-only runtime event stream from canonical runtime truth."""

    def _event(
        *,
        timestamp: str,
        kind: str,
        title: str,
        status: str,
        detail: str,
        tone: str = "neutral",
        source: str = "platform.runtime.read_model",
    ) -> dict:
        return {
            "timestamp": timestamp or "runtime",
            "kind": kind,
            "title": title,
            "status": status,
            "detail": detail,
            "tone": tone,
            "source": source,
        }

    health = runtime_payload.get("health", {})
    time_sync = runtime_payload.get("time_sync", {})
    markets = runtime_payload.get("markets", [])
    primary_symbol = runtime_payload.get("primary_symbol") or "BTCUSDT"
    primary_market = next((item for item in markets if item.get("symbol") == primary_symbol), None)
    if primary_market is None and markets:
        primary_market = markets[0]

    runtime_timestamp = (
        health.get("checked_at")
        or time_sync.get("synced_at")
        or (primary_market or {}).get("updated_at")
        or "runtime"
    )
    primary_reason = runtime_payload.get("primary_reason") or "NONE"
    operator_request = runtime_payload.get("operator_request") or {}
    manual_confirm = runtime_payload.get("manual_confirm") or {}
    action_flow = runtime_payload.get("operator_action_flow") or {}
    stream_readiness = runtime_payload.get("stream_readiness") or {}
    market_stream_runtime = runtime_payload.get("market_stream_runtime") or {}
    market_snapshot_merge = runtime_payload.get("market_snapshot_merge") or {}
    market_stream_transport_plan = runtime_payload.get("market_stream_transport_plan") or {}
    market_stream_runtime_boundary = runtime_payload.get("market_stream_runtime_boundary") or {}
    market_stream_snapshot_candidate = runtime_payload.get("market_stream_snapshot_candidate") or {}
    user_data_stream_readiness = runtime_payload.get("user_data_stream_readiness") or {}
    user_data_stream_runtime = runtime_payload.get("user_data_stream_runtime") or {}
    intelligence_diagnostics = runtime_payload.get("intelligence_diagnostics") or {}
    diagnostics = intelligence_diagnostics.get("diagnostics") or {}
    signal_source_readiness = runtime_payload.get("signal_source_readiness") or {}
    source_readiness = signal_source_readiness.get("read_model") or {}
    market_context = runtime_payload.get("market_context") or {}
    market_context_read_model = market_context.get("read_model") or {}
    market_context_snapshot = market_context_read_model.get("context") or {}
    signal_observation_runtime = runtime_payload.get("signal_observation_runtime") or {}
    signal_observation_runtime_read_model = signal_observation_runtime.get("read_model") or {}
    external_intelligence_contour = runtime_payload.get("external_intelligence_contour") or {}
    external_intelligence_contour_read_model = external_intelligence_contour.get("read_model") or {}
    venue_registry = runtime_payload.get("venue_registry") or {}
    venue_registry_read_model = venue_registry.get("read_model") or {}

    events = [
        _event(
            timestamp=health.get("checked_at") or runtime_timestamp,
            kind="runtime",
            title="Связь с Binance",
            status=_journal_event_status_label("OK" if health.get("ping_ok") else "DEGRADED"),
            detail=(
                f"Пинг {health.get('ping_latency_ms')} мс"
                if health.get("ping_ok") and health.get("ping_latency_ms") is not None
                else _journal_event_reason_label(primary_reason)
            ),
            tone="good" if health.get("ping_ok") else "warn",
        ),
        _event(
            timestamp=time_sync.get("synced_at") or runtime_timestamp,
            kind="runtime",
            title="Синхронизация времени",
            status=_journal_event_status_label("OK" if time_sync.get("time_sync_ok") else "DEGRADED"),
            detail=(
                f"Смещение часов {time_sync.get('clock_offset_ms')} мс / порог {time_sync.get('max_allowed_offset_ms')} мс"
                if time_sync.get("time_sync_ok") and time_sync.get("clock_offset_ms") is not None
                else (
                    f"{_journal_event_reason_label(time_sync.get('primary_reason') or primary_reason)} · "
                    f"смещение {time_sync.get('clock_offset_ms')} мс / порог {time_sync.get('max_allowed_offset_ms')} мс · "
                    f"{time_sync.get('repair_hint') or 'Проверьте синхронизацию времени ОС'}"
                )
            ),
            tone="good" if time_sync.get("time_sync_ok") else "warn",
        ),
        _event(
            timestamp=runtime_timestamp,
            kind="runtime",
            title="Диагностика сигналов",
            status=_intelligence_diagnostics_status_label(diagnostics.get("health_status")),
            detail=(
                f"всего={diagnostics.get('total_items', 0)} "
                f"видимые={diagnostics.get('visible_count', 0)} "
                f"подавлены={diagnostics.get('suppressed_count', 0)} "
                f"блок={diagnostics.get('blocked_count', 0)}"
            ),
            tone={"green": "good", "yellow": "warn", "red": "danger"}.get(
                diagnostics.get("health_status"), "neutral"
            ),
        ),
        _event(
            timestamp=runtime_timestamp,
            kind="runtime",
            title="Готовность источников сигналов",
            status=_signal_source_readiness_status_label(signal_source_readiness.get("status") or source_readiness.get("status")),
            detail=(
                f"всего={source_readiness.get('total_sources', 0)} "
                f"готово={source_readiness.get('ready_count', 0)} "
                f"ожидание={source_readiness.get('waiting_count', 0)} "
                f"блок={source_readiness.get('blocked_count', 0)} "
                f"research={source_readiness.get('research_only_count', 0)}"
            ),
            tone={
                "ready": "good",
                "partial": "warn",
                "degraded": "warn",
                "blocked": "danger",
            }.get(signal_source_readiness.get("status") or source_readiness.get("status"), "neutral"),
        ),
        _event(
            timestamp=market_context_snapshot.get("updated_at") or runtime_timestamp,
            kind="runtime",
            title="Контекст рынка",
            status=_market_context_status_label(market_context.get("status") or market_context_read_model.get("status")),
            detail=(
                market_context_snapshot.get("summary")
                or market_context_read_model.get("next_action")
                or _journal_event_reason_label(primary_reason)
            ),
            tone={
                "ready": "good",
                "degraded": "warn",
                "blocked": "danger",
            }.get(market_context.get("status") or market_context_read_model.get("status"), "neutral"),
        ),
        _event(
            timestamp=runtime_timestamp,
            kind="runtime",
            title="Наблюдения сигналов",
            status=_journal_event_status_label("DEGRADED" if (signal_observation_runtime.get("status") or signal_observation_runtime_read_model.get("status")) == "skeleton_only" else "OK"),
            detail=(
                f"классов={signal_observation_runtime_read_model.get('total_classes', 0)} · "
                f"режим={signal_observation_runtime_read_model.get('mode') or signal_observation_runtime.get('mode') or 'skeleton_only'}"
            ),
            tone="warn",
        ),
        _event(
            timestamp=runtime_timestamp,
            kind="runtime",
            title="Внешний контур",
            status=_journal_event_status_label("DEGRADED" if (external_intelligence_contour.get("status") or external_intelligence_contour_read_model.get("status")) == "skeleton_only" else "OK"),
            detail=(
                f"источников={external_intelligence_contour_read_model.get('total_sources', 0)} · "
                f"{external_intelligence_contour_read_model.get('next_action') or _journal_event_reason_label(primary_reason)}"
            ),
            tone="warn",
        ),
        _event(
            timestamp=runtime_timestamp,
            kind="runtime",
            title="Реестр venue",
            status=_journal_event_status_label("DEGRADED" if (venue_registry.get("status") or venue_registry_read_model.get("status")) == "foundation_only" else "OK"),
            detail=(
                f"venue={venue_registry_read_model.get('total_venues', 0)} · "
                f"{venue_registry_read_model.get('next_action') or _journal_event_reason_label(primary_reason)}"
            ),
            tone="warn",
        ),
        _event(
            timestamp=(primary_market or {}).get("updated_at") or runtime_timestamp,
            kind="market",
            title="Рынок: подтверждение данных",
            status=_journal_event_status_label("OK" if runtime_payload.get("market_data_ok") else "DEGRADED"),
            detail=(
                f"{primary_symbol}: данные рынка подтверждены"
                if runtime_payload.get("market_data_ok")
                else _journal_event_reason_label(primary_reason)
            ),
            tone="good" if runtime_payload.get("market_data_ok") else "warn",
        ),
        _event(
            timestamp=runtime_timestamp,
            kind="account",
            title="Аккаунт: чтение данных",
            status=_journal_event_status_label("OK" if runtime_payload.get("account_read_ok") else "DEGRADED"),
            detail=(
                _journal_event_reason_label("SIGNED_ACCOUNT_READ_CONFIRMED")
                if runtime_payload.get("account_read_ok")
                else _journal_event_reason_label("SIGNED_ACCOUNT_READ_NOT_CONFIRMED")
            ),
            tone="good" if runtime_payload.get("account_read_ok") else "warn",
        ),
    ]

    if stream_readiness:
        events.append(
            _event(
                timestamp=runtime_timestamp,
                kind="runtime",
                title="Потоки Binance: готовность",
                status=_journal_event_status_label(stream_readiness.get("overall_status") or "NOT_CONFIGURED"),
                detail=_journal_event_reason_label(stream_readiness.get("primary_reason") or "STREAM_RUNTIME_NOT_CONFIGURED"),
                tone="warn",
            )
        )

    if market_stream_runtime:
        events.append(
            _event(
                timestamp=runtime_timestamp,
                kind="market",
                title="Рыночный поток: каркас",
                status=_journal_event_status_label(market_stream_runtime.get("status") or "SKELETON_NOT_READY"),
                detail=_journal_event_reason_label(market_stream_runtime.get("primary_reason") or "MARKET_STREAM_RUNTIME_SKELETON_ONLY"),
                tone="warn",
                source="platform.runtime.market_stream_skeleton",
            )
        )

    if market_snapshot_merge:
        events.append(
            _event(
                timestamp=runtime_timestamp,
                kind="market",
                title="Рыночный поток: правило снимка",
                status=_journal_event_status_label(market_snapshot_merge.get("status") or "REST_SNAPSHOT_CANONICAL"),
                detail=_journal_event_reason_label(market_snapshot_merge.get("primary_reason") or "REST_SNAPSHOT_REMAINS_CANONICAL"),
                tone="warn",
                source="platform.runtime.market_snapshot_merge_policy",
            )
        )

    if market_stream_transport_plan:
        events.append(
            _event(
                timestamp=runtime_timestamp,
                kind="market",
                title="Рыночный поток: транспорт",
                status=_journal_event_status_label(market_stream_transport_plan.get("status") or "TRANSPORT_PLAN_NOT_READY"),
                detail=_journal_event_reason_label(market_stream_transport_plan.get("primary_reason") or "MARKET_STREAM_TRANSPORT_PLAN_ONLY"),
                tone="warn",
                source="platform.runtime.market_stream_transport_plan",
            )
        )

    if market_stream_runtime_boundary:
        events.append(
            _event(
                timestamp=runtime_timestamp,
                kind="market",
                title="Рыночный поток: граница запуска",
                status=_journal_event_status_label(market_stream_runtime_boundary.get("status") or "RUNTIME_BOUNDARY_NOT_READY"),
                detail=_journal_event_reason_label(market_stream_runtime_boundary.get("primary_reason") or "MARKET_STREAM_RUNTIME_BOUNDARY_ONLY"),
                tone="warn",
                source="platform.runtime.market_stream_runtime_boundary",
            )
        )

    if market_stream_snapshot_candidate:
        events.append(
            _event(
                timestamp=runtime_timestamp,
                kind="market",
                title="Рыночный поток: кандидат снимка",
                status=_journal_event_status_label(market_stream_snapshot_candidate.get("status") or "SNAPSHOT_CANDIDATE_NOT_READY"),
                detail=_journal_event_reason_label(market_stream_snapshot_candidate.get("primary_reason") or "MARKET_STREAM_SNAPSHOT_CANDIDATE_ONLY"),
                tone="warn",
                source="platform.runtime.market_stream_snapshot_candidate",
            )
        )

    if user_data_stream_readiness:
        events.append(
            _event(
                timestamp=runtime_timestamp,
                kind="runtime",
                title="Пользовательский поток: готовность",
                status=_journal_event_status_label(user_data_stream_readiness.get("status") or "USER_DATA_STREAM_READINESS_NOT_READY"),
                detail=_journal_event_reason_label(user_data_stream_readiness.get("primary_reason") or "USER_DATA_STREAM_READINESS_ONLY"),
                tone="warn",
                source="platform.runtime.user_data_stream_readiness",
            )
        )

    if user_data_stream_runtime:
        events.append(
            _event(
                timestamp=runtime_timestamp,
                kind="runtime",
                title="Пользовательский поток: каркас",
                status=_journal_event_status_label(user_data_stream_runtime.get("status") or "USER_DATA_STREAM_RUNTIME_SKELETON_NOT_READY"),
                detail=_journal_event_reason_label(user_data_stream_runtime.get("primary_reason") or "USER_DATA_STREAM_RUNTIME_SKELETON_ONLY"),
                tone="warn",
                source="platform.runtime.user_data_stream_runtime_skeleton",
            )
        )

    if operator_request:
        events.append(
            _event(
                timestamp=operator_request.get("state_version") or runtime_timestamp,
                kind="operator",
                title="Запрос оператора",
                status=_journal_event_status_label(operator_request.get("review_status") or "UNAVAILABLE"),
                detail=_journal_event_reason_label(operator_request.get("primary_reason") or "Operator request surface collected"),
                tone="warn" if operator_request.get("primary_reason") else "neutral",
            )
        )

    if manual_confirm:
        events.append(
            _event(
                timestamp=runtime_timestamp,
                kind="operator",
                title="Ручное подтверждение",
                status=_journal_event_status_label(manual_confirm.get("stage") or "gate_only"),
                detail=_journal_event_reason_label(manual_confirm.get("primary_reason") or "Manual confirm preview collected"),
                tone="good" if manual_confirm.get("ready") else "warn",
            )
        )

    if action_flow:
        events.append(
            _event(
                timestamp=runtime_timestamp,
                kind="strategy",
                title="Путь действия оператора",
                status=action_flow.get("stage_label") or "НЕТ RUNTIME",
                detail=(
                    action_flow.get("next_allowed_action_label")
                    or _journal_event_reason_label(action_flow.get("primary_reason") or primary_reason)
                ),
                tone="good" if action_flow.get("stage") == "confirm_preview_ready" else "warn",
            )
        )

    return events


def build_assisted_trading_foundation_surface() -> dict:
    """Build the read-only stage-entry contract for assisted trading."""

    result = AssistedTradingFoundationService().build_foundation_contract()
    read_model = result.to_read_model()

    return {
        "enabled": True,
        "status": result.status,
        "mode": "read_only_contract",
        "source": "platform.runtime.assisted_trading_foundation",
        "read_model": read_model.get("contract"),
        "blockers": tuple(result.blockers),
        "warnings": tuple(result.warnings),
        "authority": "none",
        "execution_authority": "none",
        "recommendation": None,
        "action_preview": None,
        "execution_intent": None,
        "order_submit": None,
        "ui_command_path": None,
        "notes": [
            "Assisted trading foundation is contract-only in v0.5.0.",
            "No confirm/cancel endpoint, execution intent, order submit or UI command path is created.",
            "Future assisted flow must pass policy, risk, readiness, ownership and explicit operator review gates.",
        ],
    }


def build_operator_preview(container):
    """Evaluate the canonical preview gate used by read-only operator surfaces."""

    primary_symbol = container.settings.binance_primary_symbol
    request = ExecutionRequest(
        action="buy",
        symbol=primary_symbol,
        strategy_id="rocket_2_anchors",
        mode=container.settings.execution_default_mode,
        requested_qty=0.25,
        requested_by="operator",
        state_version="api-operator-request-preview",
        reference_price=container.settings.default_reference_price,
    )
    decision = container.trading_service.evaluate(
        request,
        readiness=ReadinessSnapshot(),
        ownership=OwnershipSnapshot(
            reservation=OwnershipReservationTruth(state="FREE"),
        ),
        intent=ExecutionIntentTruth(
            state="CREATED",
            intent_id="intent-preview",
            symbol=primary_symbol,
            owner="rocket_2_anchors",
            reservation_id="res-preview",
        ),
        operator_control=OperatorControlTruth(armed=False),
    )
    return request, decision


def build_manual_confirm_preview(container) -> dict:
    """Build the read-only manual-confirm presentation surface."""

    try:
        _, decision = build_operator_preview(container)
        primary_reason = (
            decision.why_not.primary_blocker.code if decision.why_not.primary_blocker else None
        )
        blockers = []
        if primary_reason is not None:
            blockers.append(primary_reason)
        blockers.extend(blocker.code for blocker in decision.why_not.secondary_blockers)

        return {
            "stage": decision.why_not.controlled_confirm_stage,
            "required": decision.why_not.controlled_confirm_required,
            "ready": decision.why_not.controlled_confirm_ready,
            "submit_enabled": decision.why_not.controlled_confirm_submit_enabled,
            "primary_reason": primary_reason,
            "blockers": blockers,
            "next_action": decision.why_not.readiness_next_action,
            "intent_state": decision.why_not.intent_state,
            "operator_armed": decision.why_not.operator_armed,
            "operator_release_requested": decision.why_not.operator_release_requested,
            "operator_manual_hold": decision.why_not.operator_manual_hold,
        }
    except Exception as exc:
        return {
            "stage": "gate_only",
            "required": False,
            "ready": False,
            "submit_enabled": False,
            "primary_reason": "MANUAL_CONFIRM_PREVIEW_UNAVAILABLE",
            "blockers": ["MANUAL_CONFIRM_PREVIEW_UNAVAILABLE"],
            "next_action": str(exc) or "manual confirm preview unavailable",
            "intent_state": "NONE",
            "operator_armed": False,
            "operator_release_requested": False,
            "operator_manual_hold": False,
        }


def build_operator_request_preview(container) -> dict:
    """Build the read-only operator-request presentation surface."""

    try:
        request, decision = build_operator_preview(container)
        primary_reason = (
            decision.why_not.primary_blocker.code if decision.why_not.primary_blocker else None
        )
        blockers = []
        if primary_reason is not None:
            blockers.append(primary_reason)
        blockers.extend(blocker.code for blocker in decision.why_not.secondary_blockers)

        if decision.why_not.controlled_confirm_ready:
            review_status = "READY_FOR_REVIEW"
        elif decision.why_not.controlled_confirm_required:
            review_status = "AWAITING_OPERATOR_REVIEW"
        else:
            review_status = "GATE_ONLY"

        return {
            "action": request.action,
            "symbol": request.symbol,
            "strategy_id": request.strategy_id,
            "mode": request.mode,
            "requested_qty": request.requested_qty,
            "requested_by": request.requested_by,
            "state_version": request.state_version,
            "reference_price": request.reference_price,
            "review_status": review_status,
            "primary_reason": primary_reason,
            "blockers": blockers,
            "next_action": decision.why_not.readiness_next_action,
            "intent_state": decision.why_not.intent_state,
            "operator_armed": decision.why_not.operator_armed,
            "submit_enabled": decision.why_not.controlled_confirm_submit_enabled,
        }
    except Exception as exc:
        return {
            "action": "buy",
            "symbol": "BTCUSDT",
            "strategy_id": "rocket_2_anchors",
            "mode": "bounded_auto",
            "requested_qty": 0.0,
            "requested_by": "operator",
            "state_version": "operator-request-preview-unavailable",
            "reference_price": None,
            "review_status": "UNAVAILABLE",
            "primary_reason": "OPERATOR_REQUEST_PREVIEW_UNAVAILABLE",
            "blockers": ["OPERATOR_REQUEST_PREVIEW_UNAVAILABLE"],
            "next_action": str(exc) or "operator request preview unavailable",
            "intent_state": "NONE",
            "operator_armed": False,
            "submit_enabled": False,
        }


def build_operator_action_flow_preview(container) -> dict:
    """Build the read-only operator action-flow preview surface."""

    try:
        _, decision = build_operator_preview(container)
        primary_reason = (
            decision.why_not.primary_blocker.code if decision.why_not.primary_blocker else None
        )
        blockers = []
        if primary_reason is not None:
            blockers.append(primary_reason)
        blockers.extend(blocker.code for blocker in decision.why_not.secondary_blockers)

        if decision.why_not.controlled_confirm_ready:
            review_status = "READY_FOR_REVIEW"
        elif decision.why_not.controlled_confirm_required:
            review_status = "AWAITING_OPERATOR_REVIEW"
        else:
            review_status = "GATE_ONLY"

        route_label = "ОБЪЯСНЕНИЕ → ПРЕВЬЮ ЗАПРОСА → ПРЕВЬЮ ПОДТВЕРЖДЕНИЯ"

        if decision.why_not.operator_manual_hold:
            stage = "manual_hold"
            stage_label = "РУЧНОЕ УДЕРЖАНИЕ"
            next_allowed_action = "release_manual_hold"
            next_allowed_action_label = "Снять ручное удержание"
        elif decision.why_not.operator_release_requested:
            stage = "release_requested"
            stage_label = "ОЖИДАЕТ ОСВОБОЖДЕНИЯ"
            next_allowed_action = "complete_release"
            next_allowed_action_label = "Завершить путь освобождения"
        elif decision.why_not.intent_state == "AWAITING_CONFIRM":
            stage = "awaiting_confirm_truth"
            stage_label = "ОЖИДАЕТ ПРЕВЬЮ ПОДТВЕРЖДЕНИЯ"
            next_allowed_action = "review_manual_confirm_preview"
            next_allowed_action_label = "Проверить превью подтверждения"
        elif not decision.why_not.operator_armed:
            stage = "awaiting_arming"
            stage_label = "ОЖИДАЕТ АРМИНГА"
            next_allowed_action = "arm_operator"
            next_allowed_action_label = "Включить арминг оператора"
        elif decision.why_not.controlled_confirm_ready:
            stage = "confirm_preview_ready"
            stage_label = "ПРЕВЬЮ ПОДТВЕРЖДЕНИЯ ГОТОВО"
            next_allowed_action = "review_manual_confirm_preview"
            next_allowed_action_label = "Проверить превью подтверждения"
        elif decision.why_not.controlled_confirm_required:
            stage = "review_blocked"
            stage_label = "ПРОВЕРКА ЗАПРОСА ЗАБЛОКИРОВАНА"
            next_allowed_action = "inspect_blockers"
            next_allowed_action_label = "Проверить блокировки и объяснение"
        else:
            stage = "gate_only"
            stage_label = "ТОЛЬКО GATE"
            next_allowed_action = "inspect_explain"
            next_allowed_action_label = "Проверить объяснение и следующее действие"

        next_steps = [next_allowed_action_label]
        if decision.why_not.readiness_next_action:
            next_steps.append(decision.why_not.readiness_next_action)
        next_steps.append(
            "UI остаётся read-only: surface пути действия не открывает confirm/cancel или exchange submit."
        )

        return {
            "stage": stage,
            "stage_label": stage_label,
            "route_label": route_label,
            "next_allowed_action": next_allowed_action,
            "next_allowed_action_label": next_allowed_action_label,
            "primary_reason": primary_reason,
            "blockers": blockers,
            "next_steps": next_steps,
            "review_status": review_status,
            "confirm_stage": decision.why_not.controlled_confirm_stage,
            "intent_state": decision.why_not.intent_state,
            "operator_armed": decision.why_not.operator_armed,
            "operator_release_requested": decision.why_not.operator_release_requested,
            "operator_manual_hold": decision.why_not.operator_manual_hold,
            "submit_enabled": decision.why_not.controlled_confirm_submit_enabled,
        }
    except Exception as exc:
        return {
            "stage": "unavailable",
            "stage_label": "НЕТ RUNTIME",
            "route_label": "ОБЪЯСНЕНИЕ → ПРЕВЬЮ ЗАПРОСА → ПРЕВЬЮ ПОДТВЕРЖДЕНИЯ",
            "next_allowed_action": "restore_runtime_truth",
            "next_allowed_action_label": "Поднять runtime truth",
            "primary_reason": "OPERATOR_ACTION_FLOW_PREVIEW_UNAVAILABLE",
            "blockers": ["OPERATOR_ACTION_FLOW_PREVIEW_UNAVAILABLE"],
            "next_steps": [
                str(exc) or "operator action flow preview unavailable",
                "UI остаётся read-only: surface пути действия не открывает confirm/cancel или exchange submit.",
            ],
            "review_status": "UNAVAILABLE",
            "confirm_stage": "gate_only",
            "intent_state": "NONE",
            "operator_armed": False,
            "operator_release_requested": False,
            "operator_manual_hold": False,
            "submit_enabled": False,
        }


def build_cockpit_projections(container, runtime_payload: dict) -> dict:
    """Build backend-owned compact cockpit projections from runtime truth."""

    def _as_float(value) -> float:
        try:
            return float(value or 0.0)
        except (TypeError, ValueError):
            return 0.0

    def _card(label: str, value: str, tone: str = "neutral") -> dict:
        return {
            "label": label,
            "value": value,
            "tone": tone,
        }

    balances = runtime_payload.get("balances", [])
    balances_by_asset = {item.get("asset"): item for item in balances}
    markets = runtime_payload.get("markets", [])
    primary_symbol = runtime_payload.get("primary_symbol") or container.settings.binance_primary_symbol

    primary_market = next((item for item in markets if item.get("symbol") == primary_symbol), None)
    if primary_market is None and markets:
        primary_market = markets[0]

    operator_request = runtime_payload.get("operator_request") or build_operator_request_preview(container)
    manual_confirm = runtime_payload.get("manual_confirm") or build_manual_confirm_preview(container)
    action_flow = runtime_payload.get("operator_action_flow") or build_operator_action_flow_preview(container)

    usdt_total = _as_float((balances_by_asset.get("USDT") or {}).get("total"))
    bnb_total = _as_float((balances_by_asset.get("BNB") or {}).get("total"))
    positions_count = sum(1 for item in balances if _as_float(item.get("total")) > 0.0)

    ping_ok = bool(runtime_payload.get("health", {}).get("ping_ok"))
    ping_latency_ms = runtime_payload.get("health", {}).get("ping_latency_ms")
    time_sync_ok = bool(runtime_payload.get("time_sync", {}).get("time_sync_ok"))
    clock_offset_ms = runtime_payload.get("time_sync", {}).get("clock_offset_ms")
    time_sync_threshold_ms = runtime_payload.get("time_sync", {}).get("max_allowed_offset_ms")
    time_sync_repair_hint = runtime_payload.get("time_sync", {}).get("repair_hint") or "Нет repair-подсказки."
    health_checked_at = runtime_payload.get("health", {}).get("checked_at") or "n/a"
    time_sync_checked_at = runtime_payload.get("time_sync", {}).get("synced_at") or "n/a"

    market_data_ok = bool(runtime_payload.get("market_data_ok"))
    account_read_ok = bool(runtime_payload.get("account_read_ok"))
    primary_reason = runtime_payload.get("primary_reason") or "NONE"

    last_price = _as_float((primary_market or {}).get("last_price"))
    bid_price = _as_float((primary_market or {}).get("bid_price"))
    ask_price = _as_float((primary_market or {}).get("ask_price"))
    quote_volume = _as_float((primary_market or {}).get("quote_volume"))
    market_status = (primary_market or {}).get("status") or "N/A"
    market_updated_at = (primary_market or {}).get("updated_at") or "n/a"

    bid_ask_value = (
        f"{bid_price:.8f} / {ask_price:.8f}"
        if bid_price > 0 and ask_price > 0
        else "НЕТ ДАННЫХ"
    )

    return {
        "operator": {
            "title": "Runtime projection / Оператор",
            "statusLabel": action_flow.get("stage_label") or "НЕТ ДАННЫХ",
            "primaryReason": action_flow.get("primary_reason") or primary_reason,
            "cards": [
                _card("Арминг", "ВКЛЮЧЕН" if action_flow.get("operator_armed") else "НЕ ВКЛЮЧЕН", "good" if action_flow.get("operator_armed") else "warn"),
                _card("Проверка запроса", operator_request.get("review_status") or "НЕТ ДАННЫХ", "warn"),
                _card("Стадия подтверждения", manual_confirm.get("stage") or "НЕТ ДАННЫХ", "warn"),
                _card("Следующий шаг", action_flow.get("next_allowed_action_label") or "НЕТ ДАННЫХ", "neutral"),
            ],
            "bullets": [
                action_flow.get("route_label") or "ОБЪЯСНЕНИЕ → ПРЕВЬЮ ЗАПРОСА → ПРЕВЬЮ ПОДТВЕРЖДЕНИЯ",
                "Проекция собирается backend-слоем и остаётся read-only.",
                "UI не открывает confirm/cancel authority и не отправляет ордер на биржу.",
            ],
        },
        "portfolio": {
            "title": "Runtime projection / Портфель",
            "statusLabel": "ACCOUNT READ OK" if account_read_ok else "ACCOUNT READ OFF",
            "primaryReason": primary_reason if not account_read_ok else "SIGNED_ACCOUNT_READ_CONFIRMED",
            "cards": [
                _card("Капитал USDT", f"{usdt_total:.2f}", "good" if account_read_ok else "warn"),
                _card("BNB баланс", f"{bnb_total:.4f}", "good" if account_read_ok else "warn"),
                _card("Ненулевые позиции", str(positions_count), "good" if positions_count > 0 else "neutral"),
                _card("Чтение аккаунта", "ПОДТВЕРЖДЕНО" if account_read_ok else "НЕ ПОДТВЕРЖДЕНО", "good" if account_read_ok else "warn"),
            ],
            "bullets": [
                "Проекция не заменяет отдельный position ledger и не придумывает сделки.",
                "Если signed account-read не подтверждён, cockpit обязан показывать degraded truth.",
                "Баланс и BNB приходят только из backend runtime path.",
            ],
        },
        "journal": {
            "title": "Runtime projection / Журнал",
            "statusLabel": "RUNTIME OK" if ping_ok and time_sync_ok else "RUNTIME DEGRADED",
            "primaryReason": primary_reason,
            "cards": [
                _card("Связь", f"OK / {_as_float(ping_latency_ms):.0f} ms" if ping_ok and ping_latency_ms is not None else "НЕДОСТУПНА", "good" if ping_ok else "warn"),
                _card(
                    "Синхронизация времени",
                    (
                        f"OK / {_as_float(clock_offset_ms):.0f} ms ≤ {_as_float(time_sync_threshold_ms):.0f} ms"
                        if time_sync_ok and clock_offset_ms is not None
                        else f"ОШИБКА / {_as_float(clock_offset_ms):.0f} ms > {_as_float(time_sync_threshold_ms):.0f} ms"
                    ),
                    "good" if time_sync_ok else "warn",
                ),
                _card("Health checked", health_checked_at, "neutral"),
                _card("Time sync checked", time_sync_checked_at, "neutral"),
            ],
            "bullets": [
                "Это runtime summary, а не полноценный event journal / replay stream.",
                f"Health checked at: {health_checked_at}",
                f"Time sync checked at: {time_sync_checked_at}",
                f"Time sync repair: {time_sync_repair_hint}",
            ],
        },
        "market": {
            "title": "Runtime projection / Рынок",
            "statusLabel": "MARKET DATA OK" if market_data_ok and primary_market is not None else "MARKET DATA OFF",
            "primaryReason": primary_reason if not market_data_ok else "PRIMARY_MARKET_RUNTIME_CONFIRMED",
            "cards": [
                _card("Основной символ", primary_symbol, "good"),
                _card("Последняя цена", f"{last_price:.8f}" if last_price > 0 else "НЕТ ДАННЫХ", "neutral"),
                _card("Bid / Ask", bid_ask_value, "neutral"),
                _card("Объём 24ч", f"{quote_volume:.2f}" if quote_volume > 0 else "НЕТ ДАННЫХ", "neutral"),
            ],
            "bullets": [
                f"Статус рынка: {market_status}",
                f"Последнее обновление: {market_updated_at}",
                "Проекция читает runtime market truth и не создаёт UI-owned market state.",
            ],
        },
    }


def assemble_binance_read_only_runtime_payload(container) -> dict:
    """Collect Binance read-only runtime truth and attach operator read-model surfaces."""

    payload = container.binance_runtime_service.collect_read_only_snapshot_payload()
    payload["stream_readiness"] = build_binance_stream_readiness(
        primary_reason=payload.get("primary_reason") or "NONE",
        market_data_ok=bool(payload.get("market_data_ok")),
        account_read_ok=bool(payload.get("account_read_ok")),
    )
    payload["market_stream_runtime"] = build_market_data_stream_runtime_skeleton(
        primary_symbol=payload.get("primary_symbol") or container.settings.binance_primary_symbol,
        primary_reason=payload.get("primary_reason") or "NONE",
        market_data_ok=bool(payload.get("market_data_ok")),
    )
    payload["market_snapshot_merge"] = build_market_stream_snapshot_merge_policy(payload)
    payload["market_stream_transport_plan"] = build_market_stream_live_transport_plan(payload)
    payload["market_stream_runtime_boundary"] = build_market_stream_live_runtime_boundary(payload)
    payload["market_stream_snapshot_candidate"] = build_market_stream_snapshot_candidate(payload)
    payload["user_data_stream_readiness"] = build_user_data_stream_readiness(payload)
    payload["user_data_stream_runtime"] = build_user_data_stream_runtime_skeleton(payload)
    payload["assisted_trading_foundation"] = build_assisted_trading_foundation_surface()
    payload["manual_confirm"] = build_manual_confirm_preview(container)
    payload["operator_request"] = build_operator_request_preview(container)
    payload["operator_action_flow"] = build_operator_action_flow_preview(container)
    payload.update(build_intelligence_runtime_surfaces(payload))
    ensure_foundation_intelligence_runtime_surfaces(payload)
    payload["journal_events"] = build_runtime_journal_events(payload)
    payload["cockpit_projections"] = build_cockpit_projections(container, payload)
    return payload


def assemble_binance_read_only_unavailable_payload(
    container,
    *,
    error: str,
    error_type: str,
) -> dict:
    """Build the unavailable Binance read-only runtime payload with preview surfaces."""

    payload = runtime_unavailable_payload(error=error, error_type=error_type)
    payload["stream_readiness"] = build_binance_stream_readiness(
        primary_reason=payload.get("primary_reason") or "BINANCE_RUNTIME_UNAVAILABLE",
        market_data_ok=False,
        account_read_ok=False,
    )
    payload["market_stream_runtime"] = build_market_data_stream_runtime_skeleton(
        primary_symbol=payload.get("primary_symbol") or "BTCUSDT",
        primary_reason=payload.get("primary_reason") or "BINANCE_RUNTIME_UNAVAILABLE",
        market_data_ok=False,
    )
    payload["market_snapshot_merge"] = build_market_stream_snapshot_merge_policy(payload)
    payload["market_stream_transport_plan"] = build_market_stream_live_transport_plan(payload)
    payload["market_stream_runtime_boundary"] = build_market_stream_live_runtime_boundary(payload)
    payload["market_stream_snapshot_candidate"] = build_market_stream_snapshot_candidate(payload)
    payload["user_data_stream_readiness"] = build_user_data_stream_readiness(payload)
    payload["user_data_stream_runtime"] = build_user_data_stream_runtime_skeleton(payload)
    payload["assisted_trading_foundation"] = build_assisted_trading_foundation_surface()
    payload["manual_confirm"] = build_manual_confirm_preview(container)
    payload["operator_request"] = build_operator_request_preview(container)
    payload["operator_action_flow"] = build_operator_action_flow_preview(container)
    payload.update(build_intelligence_runtime_surfaces(payload))
    ensure_foundation_intelligence_runtime_surfaces(payload)
    payload["journal_events"] = build_runtime_journal_events(payload)
    payload["cockpit_projections"] = build_cockpit_projections(container, payload)
    return payload


class Service:
    """Platform read-model assembler for read-only runtime payloads."""

    def assemble_binance_read_only_runtime_payload(self, container) -> dict:
        """Collect Binance read-only runtime truth and attach operator surfaces."""

        return assemble_binance_read_only_runtime_payload(container)

    def assemble_binance_read_only_unavailable_payload(
        self,
        container,
        *,
        error: str,
        error_type: str,
    ) -> dict:
        """Build unavailable runtime truth and attach operator surfaces."""

        return assemble_binance_read_only_unavailable_payload(
            container,
            error=error,
            error_type=error_type,
        )
