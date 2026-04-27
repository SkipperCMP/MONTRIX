from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import montrix_bootstrap  # noqa: F401

ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "ui" / "frontend"
DOCS = ROOT / "docs"

from platform.runtime.service import (
    build_binance_stream_readiness,
    build_cockpit_projections,
    build_market_data_stream_runtime_skeleton,
    build_market_stream_live_runtime_boundary,
    build_market_stream_live_transport_plan,
    build_market_stream_snapshot_candidate,
    build_market_stream_snapshot_merge_policy,
    build_user_data_stream_readiness,
    build_user_data_stream_runtime_skeleton,
    build_operator_action_flow_preview,
    build_runtime_journal_events,
)


def _decision(
    *,
    primary_reason: str | None,
    secondary_blockers: tuple[str, ...] = (),
    controlled_confirm_required: bool = False,
    controlled_confirm_ready: bool = False,
    controlled_confirm_stage: str = "gate_only",
    readiness_next_action: str | None = "Проверить explain и blockers.",
    intent_state: str = "NONE",
    operator_armed: bool = False,
    operator_release_requested: bool = False,
    operator_manual_hold: bool = False,
):
    why_not = SimpleNamespace(
        primary_blocker=SimpleNamespace(code=primary_reason) if primary_reason is not None else None,
        secondary_blockers=tuple(SimpleNamespace(code=code) for code in secondary_blockers),
        controlled_confirm_required=controlled_confirm_required,
        controlled_confirm_ready=controlled_confirm_ready,
        controlled_confirm_stage=controlled_confirm_stage,
        controlled_confirm_submit_enabled=False,
        readiness_next_action=readiness_next_action,
        intent_state=intent_state,
        operator_armed=operator_armed,
        operator_release_requested=operator_release_requested,
        operator_manual_hold=operator_manual_hold,
    )
    return SimpleNamespace(why_not=why_not)


def test_operator_action_flow_preview_points_to_arming_when_operator_is_not_armed() -> None:
    with patch(
        "platform.runtime.service.build_operator_preview",
        return_value=(SimpleNamespace(), _decision(primary_reason="OPERATOR_NOT_ARMED", controlled_confirm_required=True)),
    ):
        payload = build_operator_action_flow_preview(SimpleNamespace())

    assert payload["stage"] == "awaiting_arming"
    assert payload["stage_label"] == "ОЖИДАЕТ АРМИНГА"
    assert payload["next_allowed_action"] == "arm_operator"
    assert payload["next_allowed_action_label"] == "Включить арминг оператора"
    assert payload["blockers"][0] == "OPERATOR_NOT_ARMED"
    assert payload["submit_enabled"] is False


def test_operator_action_flow_preview_points_to_manual_confirm_preview_when_ready() -> None:
    with patch(
        "platform.runtime.service.build_operator_preview",
        return_value=(
            SimpleNamespace(),
            _decision(
                primary_reason=None,
                controlled_confirm_required=True,
                controlled_confirm_ready=True,
                controlled_confirm_stage="controlled_confirm_ready",
                intent_state="CREATED",
                operator_armed=True,
            ),
        ),
    ):
        payload = build_operator_action_flow_preview(SimpleNamespace())

    assert payload["stage"] == "confirm_preview_ready"
    assert payload["stage_label"] == "ПРЕВЬЮ ПОДТВЕРЖДЕНИЯ ГОТОВО"
    assert payload["next_allowed_action"] == "review_manual_confirm_preview"
    assert payload["next_allowed_action_label"] == "Проверить превью подтверждения"
    assert payload["review_status"] == "READY_FOR_REVIEW"
    assert payload["confirm_stage"] == "controlled_confirm_ready"
    assert payload["submit_enabled"] is False
    
def test_cockpit_projections_collect_operator_portfolio_journal_and_market_sections() -> None:
    container = SimpleNamespace(settings=SimpleNamespace(binance_primary_symbol="BTCUSDT"))
    payload = {
        "primary_symbol": "BTCUSDT",
        "primary_reason": "OPERATOR_NOT_ARMED",
        "market_data_ok": True,
        "account_read_ok": True,
        "balances": [
            {"asset": "USDT", "total": 124.5},
            {"asset": "BNB", "total": 0.031},
        ],
        "health": {
            "ping_ok": True,
            "ping_latency_ms": 42.0,
            "checked_at": "2026-04-14T10:00:00Z",
        },
        "time_sync": {
            "time_sync_ok": True,
            "clock_offset_ms": 12.0,
            "synced_at": "2026-04-14T10:00:01Z",
        },
        "markets": [
            {
                "symbol": "BTCUSDT",
                "last_price": 84500.0,
                "bid_price": 84499.5,
                "ask_price": 84500.5,
                "quote_volume": 1250000000.0,
                "status": "TRADING",
                "updated_at": "2026-04-14T10:00:02Z",
            }
        ],
        "operator_request": {
            "review_status": "AWAITING_OPERATOR_REVIEW",
        },
        "manual_confirm": {
            "stage": "gate_only",
        },
        "operator_action_flow": {
            "stage_label": "ОЖИДАЕТ АРМИНГА",
            "route_label": "ОБЪЯСНЕНИЕ → ПРЕВЬЮ ЗАПРОСА → ПРЕВЬЮ ПОДТВЕРЖДЕНИЯ",
            "next_allowed_action_label": "Включить арминг оператора",
            "primary_reason": "OPERATOR_NOT_ARMED",
            "next_steps": ["Включить арминг оператора"],
        },
    }

    projections = build_cockpit_projections(container, payload)

    assert projections["operator"]["title"] == "Runtime projection / Оператор"
    assert projections["portfolio"]["title"] == "Runtime projection / Портфель"
    assert projections["journal"]["title"] == "Runtime projection / Журнал"
    assert projections["market"]["title"] == "Runtime projection / Рынок"
    assert projections["operator"]["cards"][0]["label"] == "Арминг"
    assert projections["operator"]["cards"][3]["label"] == "Следующий шаг"
    assert projections["portfolio"]["cards"][0]["label"] == "Капитал USDT"
    assert projections["journal"]["cards"][0]["label"] == "Связь"
    assert projections["journal"]["cards"][2]["label"] == "Health checked"
    assert projections["market"]["cards"][2]["label"] == "Bid / Ask"
    assert projections["market"]["cards"][0]["value"] == "BTCUSDT"


def test_runtime_journal_events_are_built_from_runtime_truth() -> None:
    payload = {
        "primary_symbol": "BTCUSDT",
        "primary_reason": "OPERATOR_NOT_ARMED",
        "market_data_ok": True,
        "account_read_ok": False,
        "health": {
            "ping_ok": True,
            "ping_latency_ms": 31.0,
            "checked_at": "2026-04-18T10:00:00Z",
        },
        "time_sync": {
            "time_sync_ok": True,
            "clock_offset_ms": 4.0,
            "synced_at": "2026-04-18T10:00:01Z",
        },
        "markets": [
            {
                "symbol": "BTCUSDT",
                "updated_at": "2026-04-18T10:00:02Z",
            }
        ],
        "operator_request": {
            "state_version": "api-operator-request-preview",
            "review_status": "AWAITING_OPERATOR_REVIEW",
            "primary_reason": "OPERATOR_NOT_ARMED",
        },
        "manual_confirm": {
            "stage": "gate_only",
            "ready": False,
            "primary_reason": "OPERATOR_NOT_ARMED",
        },
        "operator_action_flow": {
            "stage": "awaiting_arming",
            "stage_label": "ОЖИДАЕТ АРМИНГА",
            "next_allowed_action_label": "Включить арминг оператора",
            "primary_reason": "OPERATOR_NOT_ARMED",
        },
    }

    events = build_runtime_journal_events(payload)

    assert {event["kind"] for event in events} >= {"runtime", "market", "account", "operator", "strategy"}
    assert events[0]["title"] == "Связь с Binance"
    assert events[0]["status"] == "НОРМА"
    assert events[0]["detail"] == "Пинг 31.0 мс"
    assert any(event["title"] == "Рынок: подтверждение данных" for event in events)
    assert any(event["title"] == "Аккаунт: чтение данных" for event in events)
    assert any(event["title"] == "Путь действия оператора" for event in events)
    assert any(event["status"] == "ЖДЁТ ПРОВЕРКИ ОПЕРАТОРОМ" for event in events)
    assert any(event["status"] == "ТОЛЬКО ПРОВЕРКА" for event in events)
    assert all(event["source"] == "platform.runtime.read_model" for event in events)
    assert not any(event["title"] == "Market runtime truth" for event in events)
    assert not any(event["title"] == "Account read truth" for event in events)


def test_binance_stream_readiness_is_contract_only_and_does_not_open_streams() -> None:
    readiness = build_binance_stream_readiness(
        primary_reason="BINANCE_READ_ONLY_RUNTIME_OK",
        market_data_ok=True,
        account_read_ok=False,
    )

    assert readiness["enabled"] is False
    assert readiness["overall_status"] == "NOT_CONFIGURED"
    assert readiness["mode"] == "readiness_only"
    assert readiness["limits"]["connection_ttl_hours"] == 24
    assert readiness["limits"]["incoming_messages_per_second"] == 5
    assert readiness["limits"]["max_streams_per_connection"] == 1024
    assert {stream["name"] for stream in readiness["streams"]} == {
        "market_data",
        "user_data",
        "execution_reports",
    }
    assert readiness["streams"][0]["status"] == "READY_FOR_SKELETON"
    assert readiness["streams"][1]["status"] == "WAITING_FOR_ACCOUNT_READ_TRUTH"
    assert all(note for note in readiness["notes"])


def test_market_data_stream_runtime_skeleton_is_public_and_read_only() -> None:
    skeleton = build_market_data_stream_runtime_skeleton(
        primary_symbol="BTCUSDT",
        primary_reason="BINANCE_READ_ONLY_RUNTIME_OK",
        market_data_ok=True,
    )

    assert skeleton["enabled"] is False
    assert skeleton["status"] == "SKELETON_READY"
    assert skeleton["mode"] == "skeleton_only"
    assert skeleton["websocket_connected"] is False
    assert skeleton["connection_opened"] is False
    assert skeleton["planned_streams"] == ["btcusdt@bookTicker", "btcusdt@trade", "btcusdt@kline_1m"]
    assert skeleton["limits"]["connection_ttl_hours"] == 24
    assert skeleton["limits"]["incoming_messages_per_second"] == 5
    assert "REST snapshot remains canonical" in skeleton["notes"][2]


def test_market_stream_snapshot_merge_policy_keeps_rest_snapshot_canonical() -> None:
    payload = {
        "primary_symbol": "BTCUSDT",
        "primary_reason": "BINANCE_READ_ONLY_RUNTIME_OK",
        "health": {"checked_at": "2026-04-18T10:00:00Z"},
        "markets": [
            {
                "symbol": "BTCUSDT",
                "updated_at": "2026-04-18T10:00:02Z",
            }
        ],
        "market_stream_runtime": build_market_data_stream_runtime_skeleton(
            primary_symbol="BTCUSDT",
            primary_reason="BINANCE_READ_ONLY_RUNTIME_OK",
            market_data_ok=True,
        ),
    }

    policy = build_market_stream_snapshot_merge_policy(payload)

    assert policy["enabled"] is False
    assert policy["status"] == "REST_SNAPSHOT_CANONICAL"
    assert policy["mode"] == "policy_only"
    assert policy["canonical_source"] == "rest_snapshot"
    assert policy["candidate_source"] == "market_stream_runtime"
    assert policy["rest_snapshot_at"] == "2026-04-18T10:00:02Z"
    assert policy["stream_merge_allowed"] is False
    assert policy["primary_reason"] == "STREAM_CANDIDATE_NOT_CONNECTED"
    assert "REST snapshot remains canonical" in policy["rules"][0]


def test_market_stream_live_transport_plan_is_transport_only() -> None:
    payload = {
        "primary_symbol": "BTCUSDT",
        "primary_reason": "BINANCE_READ_ONLY_RUNTIME_OK",
        "market_data_ok": True,
        "market_stream_runtime": build_market_data_stream_runtime_skeleton(
            primary_symbol="BTCUSDT",
            primary_reason="BINANCE_READ_ONLY_RUNTIME_OK",
            market_data_ok=True,
        ),
    }

    plan = build_market_stream_live_transport_plan(payload)

    assert plan["enabled"] is False
    assert plan["status"] == "PLAN_READY"
    assert plan["mode"] == "transport_plan_only"
    assert plan["connection_opened"] is False
    assert plan["process_boundary"]["ui_authority"] == "read_only"
    assert plan["process_boundary"]["execution_authority"] == "none"
    assert plan["process_boundary"]["user_data_stream"] == "out_of_scope"
    assert plan["ping_pong_policy"]["server_ping_interval_seconds"] == 20
    assert plan["ping_pong_policy"]["pong_timeout_seconds"] == 60
    assert plan["message_budget"]["incoming_messages_per_second"] == 5
    assert plan["reconnect_policy"]["enabled"] is False
    assert "REST snapshot remains canonical" in plan["failure_semantics"][2]


def test_market_stream_live_runtime_boundary_does_not_start_worker_or_open_authority() -> None:
    payload = {
        "primary_symbol": "BTCUSDT",
        "primary_reason": "BINANCE_READ_ONLY_RUNTIME_OK",
        "market_data_ok": True,
        "market_stream_runtime": build_market_data_stream_runtime_skeleton(
            primary_symbol="BTCUSDT",
            primary_reason="BINANCE_READ_ONLY_RUNTIME_OK",
            market_data_ok=True,
        ),
    }
    payload["market_stream_transport_plan"] = build_market_stream_live_transport_plan(payload)

    boundary = build_market_stream_live_runtime_boundary(payload)

    assert boundary["enabled"] is False
    assert boundary["status"] == "BOUNDARY_READY"
    assert boundary["mode"] == "runtime_boundary_only"
    assert boundary["worker"]["state"] == "NOT_STARTED"
    assert boundary["worker"]["pid"] is None
    assert boundary["authority_boundary"]["ui_authority"] == "read_only"
    assert boundary["authority_boundary"]["api_route_authority"] == "read_only_snapshot"
    assert boundary["authority_boundary"]["execution_authority"] == "none"
    assert boundary["authority_boundary"]["exchange_submit_authority"] == "none"
    assert boundary["authority_boundary"]["user_data_stream"] == "out_of_scope"
    assert boundary["input_contract"]["api_keys_required"] is False
    assert boundary["output_contract"]["writes_rest_snapshot"] is False
    assert boundary["output_contract"]["writes_account_state"] is False
    assert "STARTING->CONNECTED" in boundary["allowed_transitions"]
    assert "API route must not own WebSocket lifecycle." in boundary["guardrails"]


def test_market_stream_snapshot_candidate_is_contract_only_and_keeps_rest_canonical() -> None:
    payload = {
        "primary_symbol": "BTCUSDT",
        "primary_reason": "BINANCE_READ_ONLY_RUNTIME_OK",
        "market_data_ok": True,
        "market_stream_runtime": build_market_data_stream_runtime_skeleton(
            primary_symbol="BTCUSDT",
            primary_reason="BINANCE_READ_ONLY_RUNTIME_OK",
            market_data_ok=True,
        ),
    }
    payload["market_stream_transport_plan"] = build_market_stream_live_transport_plan(payload)
    payload["market_stream_runtime_boundary"] = build_market_stream_live_runtime_boundary(payload)

    candidate = build_market_stream_snapshot_candidate(payload)

    assert candidate["enabled"] is False
    assert candidate["status"] == "CANDIDATE_GATE_READY"
    assert candidate["mode"] == "snapshot_candidate_contract_only"
    assert candidate["canonical_source"] == "rest_snapshot"
    assert candidate["candidate_source"] == "market_stream_runtime_boundary"
    assert candidate["rest_snapshot_remains_canonical"] is True
    assert candidate["candidate_writes_enabled"] is False
    assert candidate["merge_allowed"] is False
    assert candidate["accepted_streams"] == ["btcusdt@bookTicker", "btcusdt@trade", "btcusdt@kline_1m"]
    assert candidate["event_time_policy"]["book_ticker_receive_time_required"] is True
    assert candidate["candidate_schema"]["bid_ask"] == ["bid_price", "bid_qty", "ask_price", "ask_qty", "book_update_id"]
    assert "Candidate must not overwrite REST snapshot truth." in candidate["guardrails"]


def test_journal_runtime_events_are_russian_first_screen_facing_sweep() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "_journal_event_status_label" in runtime_service_text
    assert "_journal_event_reason_label" in runtime_service_text
    assert 'title="Рынок: подтверждение данных"' in runtime_service_text
    assert 'title="Аккаунт: чтение данных"' in runtime_service_text
    assert 'title="Потоки Binance: готовность"' in runtime_service_text
    assert 'title="Рыночный поток: каркас"' in runtime_service_text
    assert 'title="Рыночный поток: правило снимка"' in runtime_service_text
    assert 'title="Рыночный поток: транспорт"' in runtime_service_text
    assert 'title="Рыночный поток: граница запуска"' in runtime_service_text
    assert 'title="Рыночный поток: кандидат снимка"' in runtime_service_text
    assert 'title="Пользовательский поток: готовность"' in runtime_service_text
    assert 'title="Пользовательский поток: каркас"' in runtime_service_text
    assert 'title="Market runtime truth"' not in runtime_service_text
    assert 'title="Account read truth"' not in runtime_service_text
    assert 'title="Binance stream readiness"' not in runtime_service_text
    assert 'title="Market data stream skeleton"' not in runtime_service_text
    assert 'title="Market stream snapshot merge policy"' not in runtime_service_text
    assert 'title="Market stream live transport plan"' not in runtime_service_text
    assert 'title="Market stream live runtime boundary"' not in runtime_service_text
    assert 'title="Market stream snapshot candidate"' not in runtime_service_text
    assert 'title="User data stream readiness"' not in runtime_service_text
    assert 'title="User data stream runtime skeleton"' not in runtime_service_text
    assert 'f"Ping {health.get' not in runtime_service_text
    assert 'f"Clock offset {time_sync.get' not in runtime_service_text
    assert "Пинг" in runtime_service_text
    assert "Смещение часов" in runtime_service_text
    assert "ПЛАН ГОТОВ" in runtime_service_text
    assert "ГРАНИЦА ГОТОВА" in runtime_service_text
    assert "REST-СНИМОК ОСНОВНОЙ" in runtime_service_text
    assert "ЖДЁТ ПРОВЕРКИ ОПЕРАТОРОМ" in runtime_service_text
    assert "journalEventSourceLabel" in runtime_text
    assert "серверный источник" in runtime_text
    assert "Journal Runtime Events Russian-first Sweep v1" in ui_contract_text
    assert "journal runtime events russian-first sweep v1" in ssot_text
    assert "journal runtime events Russian-first sweep" in architecture_text
    assert "journal runtime events Russian-first sweep" in roadmap_text


def test_user_data_stream_readiness_is_signed_readiness_only_without_subscription() -> None:
    payload = {
        "primary_reason": "BINANCE_READ_ONLY_RUNTIME_OK",
        "account_read_enabled": True,
        "account_read_ok": True,
    }

    readiness = build_user_data_stream_readiness(payload)

    assert readiness["enabled"] is False
    assert readiness["status"] == "READINESS_READY"
    assert readiness["mode"] == "signed_readiness_only"
    assert readiness["websocket_connection_opened"] is False
    assert readiness["subscription_started"] is False
    assert readiness["listen_key_path_allowed"] is False
    assert readiness["execution_authority"] == "none"
    assert readiness["exchange_submit_authority"] == "none"
    assert readiness["auth_contract"]["websocket_api_required"] is True
    assert readiness["auth_contract"]["api_key_required"] is True
    assert readiness["auth_contract"]["signature_required"] is True
    assert readiness["auth_contract"]["listen_key_path_deprecated"] is True
    assert readiness["subscription_contract"]["subscription_id_required"] is True
    assert readiness["subscription_contract"]["one_active_subscription_per_account_per_connection"] is True
    assert readiness["subscription_contract"]["active_subscriptions_limit_per_session"] == 1000
    assert readiness["subscription_contract"]["lifetime_subscriptions_limit_per_session"] == 65535
    assert "outboundAccountPosition" in readiness["accepted_events"]
    assert "executionReport" in readiness["accepted_events"]
    assert readiness["event_time_policy"]["event_time_field"] == "E"
    assert "Execution reports must not create exchange submit authority." in readiness["guardrails"]


def test_user_data_stream_runtime_skeleton_does_not_open_session_or_subscription() -> None:
    payload = {
        "primary_reason": "BINANCE_READ_ONLY_RUNTIME_OK",
        "account_read_enabled": True,
        "account_read_ok": True,
    }
    payload["user_data_stream_readiness"] = build_user_data_stream_readiness(payload)

    skeleton = build_user_data_stream_runtime_skeleton(payload)

    assert skeleton["enabled"] is False
    assert skeleton["status"] == "SKELETON_READY"
    assert skeleton["mode"] == "runtime_skeleton_only"
    assert skeleton["endpoint"] == "wss://ws-api.binance.com:443/ws-api/v3"
    assert skeleton["websocket_api_session_opened"] is False
    assert skeleton["session_authenticated"] is False
    assert skeleton["subscription_started"] is False
    assert skeleton["subscription_id"] is None
    assert skeleton["subscription_active"] is False
    assert skeleton["listen_key_path_allowed"] is False
    assert skeleton["worker"]["owner"] == "platform.runtime.user_data_stream_worker"
    assert skeleton["worker"]["state"] == "NOT_STARTED"
    assert skeleton["authority_boundary"]["execution_authority"] == "none"
    assert skeleton["authority_boundary"]["exchange_submit_authority"] == "none"
    assert skeleton["subscription_methods"]["authenticated_session"] == "userDataStream.subscribe"
    assert skeleton["subscription_methods"]["signature_subscription"] == "userDataStream.subscribe.signature"
    assert skeleton["limits"]["server_ping_interval_seconds"] == 20
    assert skeleton["limits"]["pong_timeout_seconds"] == 60
    assert skeleton["limits"]["active_subscriptions_limit_per_session"] == 1000
    assert skeleton["limits"]["lifetime_subscriptions_limit_per_session"] == 65535
    assert "executionReport" in skeleton["accepted_events"]
    assert skeleton["output_contract"]["writes_order_state"] is False
    assert "No userDataStream.subscribe request is sent in this stage." in skeleton["guardrails"]