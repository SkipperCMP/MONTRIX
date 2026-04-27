import type {
  AssistedTradingFoundationSurface,
  CockpitProjectionsSurface,
  ExternalIntelligenceContourSurface,
  IntelligenceDiagnosticsSurface,
  MarketContextSurface,
  PanelRow,
  RankedOpportunityItemSurface,
  RankedOpportunitiesSurface,
  RecommendationContractSurface,
  ShellSurfaces,
  SignalObservationRuntimeSurface,
  SignalSourceReadinessItemSurface,
  SignalSourceReadinessSurface,
  Tone,
  VenueRegistrySurface,
} from "../contracts/shell";
import { SHELL_SURFACES } from "./demo-shell-data";

type RuntimeJournalEvent = {
  timestamp: string;
  kind: "runtime" | "market" | "account" | "operator" | "strategy" | "trade" | "execution";
  title: string;
  status: string;
  detail: string;
  tone?: "neutral" | "good" | "warn" | "danger";
  source: string;
};

type RuntimeStreamReadiness = {
  enabled: boolean;
  overall_status: "NOT_CONFIGURED" | "READY_FOR_SKELETON" | "DEGRADED" | "OFFLINE";
  primary_reason: string;
  source: string;
  mode: "readiness_only";
  streams: Array<{
    name: "market_data" | "user_data" | "execution_reports";
    kind: string;
    status: string;
    required_for: string;
    last_event_at: string | null;
    lag_ms: number | null;
    reconnect_required: boolean;
    primary_reason: string;
  }>;
};

type RuntimeMarketStreamRuntime = {
  enabled: boolean;
  status: "SKELETON_READY" | "WAITING_FOR_MARKET_TRUTH" | "DEGRADED" | "OFFLINE";
  mode: "skeleton_only";
  source: string;
  primary_symbol: string;
  primary_reason: string;
  websocket_connected: boolean;
  connection_opened: boolean;
  reconnect_required: boolean;
  last_event_at: string | null;
  lag_ms: number | null;
  endpoint: string;
  planned_streams: string[];
};

type RuntimeMarketSnapshotMerge = {
  enabled: boolean;
  status: "REST_SNAPSHOT_CANONICAL" | "STREAM_CANDIDATE_READY" | "DEGRADED";
  mode: "policy_only";
  source: string;
  primary_symbol: string;
  canonical_source: "rest_snapshot";
  candidate_source: "market_stream_runtime";
  rest_snapshot_at: string;
  stream_last_event_at: string | null;
  stream_lag_ms: number | null;
  stream_connected: boolean;
  stream_merge_allowed: boolean;
  primary_reason: string;
  rules: string[];
};

type RuntimeMarketStreamTransportPlan = {
  enabled: boolean;
  status: "PLAN_READY" | "WAITING_FOR_MARKET_TRUTH" | "DEGRADED" | "OFFLINE";
  mode: "transport_plan_only";
  source: string;
  primary_symbol: string;
  primary_reason: string;
  endpoint: string;
  planned_streams: string[];
  connection_opened: boolean;
  websocket_worker_required: boolean;
  process_boundary: {
    owner: string;
    ui_authority: "read_only";
    execution_authority: "none";
    user_data_stream: "out_of_scope";
  };
  ping_pong_policy: {
    connection_ttl_hours: number;
    server_ping_interval_seconds: number;
    pong_timeout_seconds: number;
    client_unsolicited_pong_allowed: boolean;
  };
  message_budget: {
    incoming_messages_per_second: number;
    max_streams_per_connection: number;
    connection_attempts_per_5m_per_ip: number;
    subscribe_unsubscribe_counts_against_budget: boolean;
  };
  reconnect_policy: {
    enabled: boolean;
    strategy: string;
    initial_delay_ms: number;
    max_delay_ms: number;
    preemptive_reconnect_before_ttl_minutes: number;
  };
  staleness_policy: {
    last_event_required: boolean;
    lag_ms_warn_threshold: number;
    lag_ms_offline_threshold: number;
    event_time_required_before_snapshot_merge: boolean;
  };
  stop_conditions: string[];
  failure_semantics: string[];
  notes: string[];
};

type RuntimeMarketStreamRuntimeBoundary = {
  enabled: boolean;
  status: "BOUNDARY_READY" | "WAITING_FOR_TRANSPORT_PLAN" | "DEGRADED" | "OFFLINE";
  mode: "runtime_boundary_only";
  source: string;
  primary_symbol: string;
  primary_reason: string;
  worker: {
    owner: string;
    state: "NOT_STARTED" | "STARTING" | "CONNECTED" | "DEGRADED" | "RECONNECTING" | "OFFLINE" | "STOPPED";
    pid: number | null;
    started_at: string | null;
    stopped_at: string | null;
    last_heartbeat_at: string | null;
    supervisor_required: boolean;
  };
  authority_boundary: {
    ui_authority: "read_only";
    api_route_authority: "read_only_snapshot";
    execution_authority: "none";
    exchange_submit_authority: "none";
    user_data_stream: "out_of_scope";
  };
  input_contract: {
    transport_plan_required: boolean;
    planned_streams_required: boolean;
    market_data_runtime_required: boolean;
    api_keys_required: boolean;
    signed_account_required: boolean;
  };
  output_contract: {
    writes_snapshot_candidate: boolean;
    writes_rest_snapshot: boolean;
    writes_account_state: boolean;
    writes_order_state: boolean;
    emits_journal_evidence: boolean;
  };
  allowed_states: string[];
  allowed_transitions: string[];
  stop_conditions: string[];
  guardrails: string[];
};

type RuntimeMarketStreamSnapshotCandidate = {
  enabled: boolean;
  status: "CANDIDATE_GATE_READY" | "WAITING_FOR_RUNTIME_BOUNDARY" | "DEGRADED" | "OFFLINE";
  mode: "snapshot_candidate_contract_only";
  source: string;
  primary_symbol: string;
  primary_reason: string;
  canonical_source: "rest_snapshot";
  candidate_source: "market_stream_runtime_boundary";
  rest_snapshot_remains_canonical: boolean;
  candidate_writes_enabled: boolean;
  stream_connected: boolean;
  last_event_at: string | null;
  last_event_type: string | null;
  last_event_stream: string | null;
  lag_ms: number | null;
  merge_allowed: boolean;
  accepted_streams: string[];
  accepted_event_types: string[];
  event_time_policy: Record<string, string | boolean | null>;
  candidate_schema: Record<string, string[]>;
  freshness_gate: {
    lag_ms_warn_threshold: number;
    lag_ms_offline_threshold: number;
    event_time_required_before_merge: boolean;
  };
  guardrails: string[];
};

type RuntimeUserDataStreamReadiness = {
  enabled: boolean;
  status: "READINESS_READY" | "WAITING_FOR_ACCOUNT_READ_TRUTH" | "DEGRADED" | "OFFLINE";
  mode: "signed_readiness_only";
  source: string;
  primary_reason: string;
  account_read_enabled: boolean;
  account_read_ok: boolean;
  websocket_connection_opened: boolean;
  subscription_started: boolean;
  listen_key_path_allowed: boolean;
  execution_authority: "none";
  exchange_submit_authority: "none";
  auth_contract: {
    websocket_api_required: boolean;
    api_key_required: boolean;
    signature_required: boolean;
    session_logon_supported: boolean;
    subscribe_signature_supported: boolean;
    listen_key_path_deprecated: boolean;
    ed25519_session_logon_preferred: boolean;
  };
  subscription_contract: {
    subscription_id_required: boolean;
    one_active_subscription_per_account_per_connection: boolean;
    active_subscriptions_limit_per_session: number;
    lifetime_subscriptions_limit_per_session: number;
  };
  accepted_events: string[];
  event_time_policy: Record<string, string | boolean>;
  read_model_targets: Record<string, string>;
  guardrails: string[];
};

type RuntimeUserDataStreamRuntime = {
  enabled: boolean;
  status: "SKELETON_READY" | "WAITING_FOR_READINESS" | "DEGRADED" | "OFFLINE";
  mode: "runtime_skeleton_only";
  source: string;
  primary_reason: string;
  account_read_enabled: boolean;
  account_read_ok: boolean;
  endpoint: string;
  testnet_endpoint: string;
  websocket_api_session_opened: boolean;
  session_authenticated: boolean;
  subscription_started: boolean;
  subscription_id: number | null;
  subscription_active: boolean;
  listen_key_path_allowed: boolean;
  worker: {
    owner: string;
    state: "NOT_STARTED" | "STARTING" | "AUTHENTICATED" | "SUBSCRIBED" | "DEGRADED" | "OFFLINE" | "STOPPED";
    pid: number | null;
    started_at: string | null;
    stopped_at: string | null;
    last_heartbeat_at: string | null;
    supervisor_required: boolean;
  };
  authority_boundary: Record<string, string>;
  auth_sequence: string[];
  subscription_methods: Record<string, string>;
  limits: Record<string, number | boolean>;
  accepted_events: string[];
  event_envelope: Record<string, string | boolean>;
  candidate_targets: Record<string, string>;
  output_contract: Record<string, boolean>;
  stop_conditions: string[];
  guardrails: string[];
};

type RuntimeDiagnosticReason = {
  code: string;
  count: number;
  kind: "blocker" | "warning";
};

type RuntimeIntelligenceDiagnosticsPayload = {
  enabled: boolean;
  status: string;
  mode: "read_only_surface";
  source: string;
  diagnostics: {
    health_status: "green" | "yellow" | "red";
    total_items: number;
    section_counts: Record<"priority" | "review" | "watch" | "suppressed" | "blocked", number>;
    visible_count: number;
    suppressed_count: number;
    blocked_count: number;
    audit_record_total: number;
    explanation_fact_total: number;
    top_blockers: RuntimeDiagnosticReason[];
    top_warnings: RuntimeDiagnosticReason[];
  } | null;
  blockers: string[];
  warnings: string[];
  authority: "none";
  execution_authority: "none";
  recommendation: null;
  action_preview: null;
  order_submit: null;
  ui_command_path: null;
};

type RuntimeRankedOpportunityPayload = {
  enabled: boolean;
  status: string;
  mode: "read_only_surface";
  source: string;
  read_model: {
    items: Array<{
      item_id: string;
      section: "priority" | "review" | "watch" | "suppressed" | "blocked";
      candidate_id: string;
      signal_id: string;
      symbol: string;
      venue: string;
      timeframe: string;
      score: number;
      rank_bucket: string;
      candidate_state: string;
      visibility: string;
      final_state: string;
      primary_reason_code: string;
      audit_record_count: number;
      explanation_fact_count: number;
      blockers: string[];
      warnings: string[];
      authority: "none";
      execution_authority: "none";
      recommendation: null;
      action_preview: null;
      order_submit: null;
      ui_command_path: null;
    }>;
    section_counts: Record<"priority" | "review" | "watch" | "suppressed" | "blocked", number>;
    blockers: string[];
    warnings: string[];
    authority: "none";
    execution_authority: "none";
    recommendation: null;
    action_preview: null;
    order_submit: null;
    ui_command_path: null;
  } | null;
  blockers: string[];
  warnings: string[];
  authority: "none";
  execution_authority: "none";
  recommendation: null;
  action_preview: null;
  order_submit: null;
  ui_command_path: null;
};

type RuntimeSignalSourceReadinessPayload = {
  enabled: boolean;
  status: string;
  mode: "read_only_surface";
  source: string;
  read_model: {
    status: string;
    total_sources: number;
    ready_count: number;
    waiting_count: number;
    blocked_count: number;
    research_only_count: number;
    items: Array<{
      source_kind: "market_derived" | "strategy_derived" | "indicator_derived" | "operator_research" | "external_reference" | "external_intelligence";
      label: string;
      readiness_status: "ready" | "waiting" | "blocked" | "research_only";
      primary_reason: string;
      detail: string;
      authority: "none";
      execution_authority: "none";
    }>;
    blockers: string[];
    warnings: string[];
    next_action: string;
    authority: "none";
    execution_authority: "none";
  } | null;
  blockers: string[];
  warnings: string[];
  authority: "none";
  execution_authority: "none";
  recommendation: null;
  action_preview: null;
  order_submit: null;
  ui_command_path: null;
};

type RuntimeMarketContextPayload = {
  enabled: boolean;
  status: string;
  mode: "read_only_surface";
  source: string;
  read_model: {
    status: string;
    context: {
      symbol: string;
      status: string;
      regime: string;
      liquidity_band: string;
      volatility_band: string;
      spread_bps: number | null;
      price_change_percent: number;
      quote_volume: number;
      last_price: number;
      bid_price: number;
      ask_price: number;
      context_score: number;
      updated_at: string;
      primary_reason_code: string;
      summary: string;
      blockers: string[];
      warnings: string[];
      authority: "none";
      execution_authority: "none";
      recommendation: null;
      action_preview: null;
      order_submit: null;
      ui_command_path: null;
    } | null;
    blockers: string[];
    warnings: string[];
    next_action: string;
    authority: "none";
    execution_authority: "none";
    recommendation: null;
    action_preview: null;
    order_submit: null;
    ui_command_path: null;
  } | null;
  blockers: string[];
  warnings: string[];
  authority: "none";
  execution_authority: "none";
  recommendation: null;
  action_preview: null;
  order_submit: null;
  ui_command_path: null;
};

type RuntimeSignalObservationRuntimePayload = {
  enabled: boolean;
  status: string;
  mode: string;
  source: string;
  read_model: {
    status: string;
    mode: string;
    primary_symbol: string;
    primary_reason: string;
    total_classes: number;
    accepted_count: number;
    rejected_count: number;
    current_intake: {
      accepted: boolean;
      status: string;
      freshness_status: string;
      signal: {
        symbol: string;
        timeframe: string;
        direction: string;
        features: Record<string, string | number | boolean | null>;
      } | null;
      blockers: string[];
      warnings: string[];
      authority: "none";
      execution_authority: "none";
    } | null;
    items: Array<{
      observation_class: string;
      label: string;
      status: string;
      primary_reason: string;
      detail: string;
      authority: "none";
      execution_authority: "none";
    }>;
    blockers: string[];
    warnings: string[];
    next_action: string;
    authority: "none";
    execution_authority: "none";
    recommendation: null;
    action_preview: null;
    order_submit: null;
    ui_command_path: null;
  } | null;
  blockers: string[];
  warnings: string[];
  authority: "none";
  execution_authority: "none";
  recommendation: null;
  action_preview: null;
  order_submit: null;
  ui_command_path: null;
};

type RuntimeAssistedTradingFoundationPayload = {
  enabled: boolean;
  status: string;
  mode: "read_only_contract";
  source: string;
  read_model: {
    status: string;
    stage: string;
    mode: string;
    primary_reason: string;
    allowed_inputs: string[];
    state_machine: string[];
    forbidden_outputs: string[];
    rules: Array<{
      rule_id: string;
      label: string;
      status: string;
      detail: string;
      authority: "none";
      execution_authority: "none";
    }>;
    blockers: string[];
    warnings: string[];
    authority: "none";
    execution_authority: "none";
    recommendation: null;
    action_preview: null;
    execution_intent: null;
    order_submit: null;
    ui_command_path: null;
  } | null;
  blockers: string[];
  warnings: string[];
  authority: "none";
  execution_authority: "none";
  recommendation: null;
  action_preview: null;
  execution_intent: null;
  order_submit: null;
  ui_command_path: null;
};

type RuntimeRecommendationContractPayload = {
  enabled: boolean;
  status: string;
  mode: "read_only_contract";
  source: string;
  read_model: {
    status: string;
    primary_reason: string;
    context_kind: string;
    allowed_inputs: string[];
    forbidden_outputs: string[];
    rules: Array<{
      rule_id: string;
      label: string;
      status: string;
      detail: string;
      authority: "none";
      execution_authority: "none";
    }>;
    blockers: string[];
    warnings: string[];
    authority: "none";
    execution_authority: "none";
    recommendation: null;
    action_preview: null;
    order_submit: null;
    ui_command_path: null;
  } | null;
  blockers: string[];
  warnings: string[];
  authority: "none";
  execution_authority: "none";
  recommendation: null;
  action_preview: null;
  order_submit: null;
  ui_command_path: null;
};

type RuntimeExternalIntelligenceContourPayload = {
  enabled: boolean;
  status: string;
  mode: "read_only_surface";
  source: string;
  read_model: {
    status: string;
    enabled: boolean;
    total_sources: number;
    descriptors: Array<{
      source_id: string;
      label: string;
      readiness_status: string;
      role: string;
      detail: string;
      authority: "none";
      execution_authority: "none";
    }>;
    primary_reason: string;
    next_action: string;
    portability_policy: string;
    authority: "none";
    execution_authority: "none";
    recommendation: null;
    action_preview: null;
    order_submit: null;
    ui_command_path: null;
  } | null;
  blockers: string[];
  warnings: string[];
  authority: "none";
  execution_authority: "none";
  recommendation: null;
  action_preview: null;
  order_submit: null;
  ui_command_path: null;
};

type RuntimeVenueRegistryPayload = {
  enabled: boolean;
  status: string;
  mode: "read_only_surface";
  source: string;
  read_model: {
    status: string;
    total_venues: number;
    items: Array<{
      venue_id: string;
      display_name: string;
      role: string;
      execution_class: string;
      market_types: string[];
      readiness: string;
      future_only: boolean;
      notes: string;
      authority: "none";
      execution_authority: "none";
    }>;
    primary_reason: string;
    next_action: string;
    authority: "none";
    execution_authority: "none";
    recommendation: null;
    action_preview: null;
    order_submit: null;
    ui_command_path: null;
  } | null;
  blockers: string[];
  warnings: string[];
  authority: "none";
  execution_authority: "none";
  recommendation: null;
  action_preview: null;
  order_submit: null;
  ui_command_path: null;
};

type RuntimeSnapshot = {
  enabled: boolean;
  exchange: string;
  configured: boolean;
  market_data_ok: boolean;
  account_read_enabled: boolean;
  account_read_ok: boolean;
  account_type: string | null;
  can_trade: boolean | null;
  health: {
    ping_ok: boolean;
    ping_latency_ms: number | null;
    checked_at: string;
  };
  time_sync: {
    server_time_ms: number | null;
    server_time_iso?: string;
    local_time_ms: number | null;
    clock_offset_ms: number | null;
    synced_at: string;
    time_sync_ok: boolean;
    max_allowed_offset_ms?: number | null;
    absolute_offset_ms?: number | null;
    repair_required?: boolean;
    repair_supported?: boolean;
    repair_requires_admin?: boolean;
    repair_command?: string;
    repair_hint?: string;
    primary_reason: string | null;
  };
  symbols: Array<{ symbol: string; status: string; base_asset: string; quote_asset: string }>;
  tickers: Array<{
    symbol: string;
    last_price: number;
    bid_price: number;
    ask_price: number;
    price_change_percent: number;
    quote_volume: number;
  }>;
  markets: Array<{
    symbol: string;
    base_asset: string;
    quote_asset: string;
    last_price: number;
    bid_price: number;
    ask_price: number;
    price_change_percent: number;
    quote_volume: number;
    status: string;
    updated_at: string;
  }>;
  balances: Array<{
    asset: string;
    free: number;
    locked: number;
    total: number;
  }>;
  bnb_reserve: {
    enabled: boolean;
    reserve_symbol: string;
    min_qty: number;
    rebuy_qty: number;
    current_qty: number;
    reserve_needed: boolean;
  };
  primary_symbol: string;
  primary_reason: string | null;
  manual_confirm?: {
    stage: string;
    required: boolean;
    ready: boolean;
    submit_enabled: boolean;
    primary_reason: string | null;
    blockers: string[];
    next_action: string | null;
    intent_state: string;
    operator_armed: boolean;
    operator_release_requested: boolean;
    operator_manual_hold: boolean;
  };
  operator_request?: {
    action: string;
    symbol: string;
    strategy_id: string;
    mode: string;
    requested_qty: number;
    requested_by: string;
    state_version: string;
    reference_price: number | null;
    review_status: string;
    primary_reason: string | null;
    blockers: string[];
    next_action: string | null;
    intent_state: string;
    operator_armed: boolean;
    submit_enabled: boolean;
  };
  operator_action_flow?: {
    stage: string;
    stage_label: string;
    route_label: string;
    next_allowed_action: string;
    next_allowed_action_label: string;
    primary_reason: string | null;
    blockers: string[];
    next_steps: string[];
    review_status: string;
    confirm_stage: string;
    intent_state: string;
    operator_armed: boolean;
    operator_release_requested: boolean;
    operator_manual_hold: boolean;
    submit_enabled: boolean;
  };
  cockpit_projections?: CockpitProjectionsSurface;
  ranked_opportunities?: RuntimeRankedOpportunityPayload;
  signal_source_readiness?: RuntimeSignalSourceReadinessPayload;
  market_context?: RuntimeMarketContextPayload;
  signal_observation_runtime?: RuntimeSignalObservationRuntimePayload;
  recommendation_contracts?: RuntimeRecommendationContractPayload;
  assisted_trading_foundation?: RuntimeAssistedTradingFoundationPayload;
  external_intelligence_contour?: RuntimeExternalIntelligenceContourPayload;
  venue_registry?: RuntimeVenueRegistryPayload;
  intelligence_diagnostics?: RuntimeIntelligenceDiagnosticsPayload;
  journal_events?: RuntimeJournalEvent[];
  stream_readiness?: RuntimeStreamReadiness;
  market_stream_runtime?: RuntimeMarketStreamRuntime;
  market_snapshot_merge?: RuntimeMarketSnapshotMerge;
  market_stream_transport_plan?: RuntimeMarketStreamTransportPlan;
  market_stream_runtime_boundary?: RuntimeMarketStreamRuntimeBoundary;
  market_stream_snapshot_candidate?: RuntimeMarketStreamSnapshotCandidate;
  user_data_stream_readiness?: RuntimeUserDataStreamReadiness;
  user_data_stream_runtime?: RuntimeUserDataStreamRuntime;
  error?: string;
};

const BOOTSTRAP_RUNTIME_SNAPSHOT: RuntimeSnapshot = {
  enabled: false,
  exchange: "binance_spot",
  configured: false,
  market_data_ok: false,
  account_read_enabled: false,
  account_read_ok: false,
  account_type: null,
  can_trade: null,
  health: {
    ping_ok: false,
    ping_latency_ms: null,
    checked_at: "bootstrap-unavailable",
  },
  time_sync: {
    server_time_ms: null,
    local_time_ms: null,
    clock_offset_ms: null,
    synced_at: "bootstrap-unavailable",
    time_sync_ok: false,
    max_allowed_offset_ms: null,
    absolute_offset_ms: null,
    repair_required: false,
    repair_supported: true,
    repair_requires_admin: true,
    repair_command: "powershell -ExecutionPolicy Bypass -File scripts\\repair_time_sync_windows.ps1",
    repair_hint: "Runtime ещё не подключён; repair времени требуется только при подтверждённом time-sync blocker.",
    primary_reason: "BINANCE_READ_ONLY_RUNTIME_DISABLED",
  },
  symbols: [],
  tickers: [],
  markets: [],
  balances: [],
  bnb_reserve: {
    enabled: false,
    reserve_symbol: "BNBUSDT",
    min_qty: 0,
    rebuy_qty: 0,
    current_qty: 0,
    reserve_needed: false,
  },
  primary_symbol: "BTCUSDT",
  primary_reason: "BINANCE_READ_ONLY_RUNTIME_DISABLED",
  stream_readiness: {
    enabled: false,
    overall_status: "NOT_CONFIGURED",
    primary_reason: "STREAM_RUNTIME_NOT_CONFIGURED",
    source: "platform.runtime.stream_readiness",
    mode: "readiness_only",
    streams: [],
  },
  market_stream_runtime: {
    enabled: false,
    status: "WAITING_FOR_MARKET_TRUTH",
    mode: "skeleton_only",
    source: "platform.runtime.market_stream_skeleton",
    primary_symbol: "BTCUSDT",
    primary_reason: "BINANCE_READ_ONLY_RUNTIME_DISABLED",
    websocket_connected: false,
    connection_opened: false,
    reconnect_required: false,
    last_event_at: null,
    lag_ms: null,
    endpoint: "wss://stream.binance.com:9443/stream",
    planned_streams: [],
  },
  market_snapshot_merge: {
    enabled: false,
    status: "REST_SNAPSHOT_CANONICAL",
    mode: "policy_only",
    source: "platform.runtime.market_snapshot_merge_policy",
    primary_symbol: "BTCUSDT",
    canonical_source: "rest_snapshot",
    candidate_source: "market_stream_runtime",
    rest_snapshot_at: "bootstrap-unavailable",
    stream_last_event_at: null,
    stream_lag_ms: null,
    stream_connected: false,
    stream_merge_allowed: false,
    primary_reason: "STREAM_CANDIDATE_NOT_CONNECTED",
    rules: [],
  },
  market_stream_transport_plan: {
    enabled: false,
    status: "WAITING_FOR_MARKET_TRUTH",
    mode: "transport_plan_only",
    source: "platform.runtime.market_stream_transport_plan",
    primary_symbol: "BTCUSDT",
    primary_reason: "BINANCE_READ_ONLY_RUNTIME_DISABLED",
    endpoint: "wss://stream.binance.com:9443/stream",
    planned_streams: [],
    connection_opened: false,
    websocket_worker_required: true,
    process_boundary: {
      owner: "platform.runtime.market_stream_worker",
      ui_authority: "read_only",
      execution_authority: "none",
      user_data_stream: "out_of_scope",
    },
    ping_pong_policy: {
      connection_ttl_hours: 24,
      server_ping_interval_seconds: 20,
      pong_timeout_seconds: 60,
      client_unsolicited_pong_allowed: true,
    },
    message_budget: {
      incoming_messages_per_second: 5,
      max_streams_per_connection: 1024,
      connection_attempts_per_5m_per_ip: 300,
      subscribe_unsubscribe_counts_against_budget: true,
    },
    reconnect_policy: {
      enabled: false,
      strategy: "exponential_backoff_with_jitter",
      initial_delay_ms: 1000,
      max_delay_ms: 60000,
      preemptive_reconnect_before_ttl_minutes: 5,
    },
    staleness_policy: {
      last_event_required: true,
      lag_ms_warn_threshold: 3000,
      lag_ms_offline_threshold: 15000,
      event_time_required_before_snapshot_merge: true,
    },
    stop_conditions: [],
    failure_semantics: [],
    notes: [],
  },
  market_stream_runtime_boundary: {
    enabled: false,
    status: "WAITING_FOR_TRANSPORT_PLAN",
    mode: "runtime_boundary_only",
    source: "platform.runtime.market_stream_runtime_boundary",
    primary_symbol: "BTCUSDT",
    primary_reason: "BINANCE_READ_ONLY_RUNTIME_DISABLED",
    worker: {
      owner: "platform.runtime.market_stream_worker",
      state: "NOT_STARTED",
      pid: null,
      started_at: null,
      stopped_at: null,
      last_heartbeat_at: null,
      supervisor_required: true,
    },
    authority_boundary: {
      ui_authority: "read_only",
      api_route_authority: "read_only_snapshot",
      execution_authority: "none",
      exchange_submit_authority: "none",
      user_data_stream: "out_of_scope",
    },
    input_contract: {
      transport_plan_required: true,
      planned_streams_required: true,
      market_data_runtime_required: true,
      api_keys_required: false,
      signed_account_required: false,
    },
    output_contract: {
      writes_snapshot_candidate: false,
      writes_rest_snapshot: false,
      writes_account_state: false,
      writes_order_state: false,
      emits_journal_evidence: true,
    },
    allowed_states: [],
    allowed_transitions: [],
    stop_conditions: [],
    guardrails: [],
  },
  market_stream_snapshot_candidate: {
    enabled: false,
    status: "WAITING_FOR_RUNTIME_BOUNDARY",
    mode: "snapshot_candidate_contract_only",
    source: "platform.runtime.market_stream_snapshot_candidate",
    primary_symbol: "BTCUSDT",
    primary_reason: "BINANCE_READ_ONLY_RUNTIME_DISABLED",
    canonical_source: "rest_snapshot",
    candidate_source: "market_stream_runtime_boundary",
    rest_snapshot_remains_canonical: true,
    candidate_writes_enabled: false,
    stream_connected: false,
    last_event_at: null,
    last_event_type: null,
    last_event_stream: null,
    lag_ms: null,
    merge_allowed: false,
    accepted_streams: [],
    accepted_event_types: [],
    event_time_policy: {},
    candidate_schema: {},
    freshness_gate: {
      lag_ms_warn_threshold: 3000,
      lag_ms_offline_threshold: 15000,
      event_time_required_before_merge: true,
    },
    guardrails: [],
  },
  user_data_stream_readiness: {
    enabled: false,
    status: "WAITING_FOR_ACCOUNT_READ_TRUTH",
    mode: "signed_readiness_only",
    source: "platform.runtime.user_data_stream_readiness",
    primary_reason: "BINANCE_READ_ONLY_RUNTIME_DISABLED",
    account_read_enabled: false,
    account_read_ok: false,
    websocket_connection_opened: false,
    subscription_started: false,
    listen_key_path_allowed: false,
    execution_authority: "none",
    exchange_submit_authority: "none",
    auth_contract: {
      websocket_api_required: true,
      api_key_required: true,
      signature_required: true,
      session_logon_supported: true,
      subscribe_signature_supported: true,
      listen_key_path_deprecated: true,
      ed25519_session_logon_preferred: true,
    },
    subscription_contract: {
      subscription_id_required: true,
      one_active_subscription_per_account_per_connection: true,
      active_subscriptions_limit_per_session: 1000,
      lifetime_subscriptions_limit_per_session: 65535,
    },
    accepted_events: [],
    event_time_policy: {},
    read_model_targets: {},
    guardrails: [],
  },
  user_data_stream_runtime: {
    enabled: false,
    status: "WAITING_FOR_READINESS",
    mode: "runtime_skeleton_only",
    source: "platform.runtime.user_data_stream_runtime_skeleton",
    primary_reason: "BINANCE_READ_ONLY_RUNTIME_DISABLED",
    account_read_enabled: false,
    account_read_ok: false,
    endpoint: "wss://ws-api.binance.com:443/ws-api/v3",
    testnet_endpoint: "wss://ws-api.testnet.binance.vision/ws-api/v3",
    websocket_api_session_opened: false,
    session_authenticated: false,
    subscription_started: false,
    subscription_id: null,
    subscription_active: false,
    listen_key_path_allowed: false,
    worker: {
      owner: "platform.runtime.user_data_stream_worker",
      state: "NOT_STARTED",
      pid: null,
      started_at: null,
      stopped_at: null,
      last_heartbeat_at: null,
      supervisor_required: true,
    },
    authority_boundary: {},
    auth_sequence: [],
    subscription_methods: {},
    limits: {},
    accepted_events: [],
    event_envelope: {},
    candidate_targets: {},
    output_contract: {},
    stop_conditions: [],
    guardrails: [],
  },
  error: "Bootstrap shell стартует от canonical unavailable runtime state.",
};

export function buildBootstrapShellSurfaces(): ShellSurfaces {
  return buildRuntimeShellSurfaces(BOOTSTRAP_RUNTIME_SNAPSHOT);
}

function formatNumber(value: number, digits = 2): string {
  return new Intl.NumberFormat("ru-RU", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(value);
}

function findBalance(snapshot: RuntimeSnapshot, asset: string) {
  return snapshot.balances.find((item) => item.asset === asset);
}

function pickPrimaryTicker(snapshot: RuntimeSnapshot) {
  return snapshot.tickers.find((item) => item.symbol === snapshot.primary_symbol) ?? snapshot.tickers[0];
}

function buildPositionsRows(snapshot: RuntimeSnapshot): PanelRow[] {
  const nonZeroBalances = snapshot.balances.filter((balance) => balance.total > 0);

  if (nonZeroBalances.length === 0) {
    return [
      {
        c1: "Нет подтверждённых позиций",
        c2: "READ-ONLY КОНТУР",
        c3: "—",
        c4: "Текущий runtime path не отдаёт отдельный position ledger.",
        tone: "warn",
      },
    ];
  }

  return nonZeroBalances.map((balance) => ({
    c1: balance.asset,
    c2: `Всего ${formatNumber(balance.total, balance.total < 1 ? 6 : 4)}`,
    c3: `Свободно ${formatNumber(balance.free, balance.free < 1 ? 6 : 4)} / Заблокировано ${formatNumber(balance.locked, balance.locked < 1 ? 6 : 4)}`,
    c4: "Баланс подтверждён через signed account-read path.",
    tone: "good",
  }));
}

function buildMarketsRows(snapshot: RuntimeSnapshot) {
  return snapshot.markets.map((market) => {
    const spreadAbs = Math.max(0, market.ask_price - market.bid_price);
    const spreadPct = market.ask_price > 0 ? (spreadAbs / market.ask_price) * 100 : 0;
    const isPrimary = market.symbol === snapshot.primary_symbol;

    return {
      symbol: market.symbol,
      baseAsset: market.base_asset,
      quoteAsset: market.quote_asset,
      lastPrice: market.last_price,
      bidPrice: market.bid_price,
      askPrice: market.ask_price,
      priceChangePercent: market.price_change_percent,
      quoteVolume: market.quote_volume,
      status: market.status,
      updatedAt: market.updated_at,
      spreadAbs,
      spreadPct,
      isTrading: market.status === "TRADING",
      isLiquid: market.quote_volume >= 1000000,
      isWatch: false,
      isPrimary,
    };
  });
}

function buildQuoteOptions(snapshot: RuntimeSnapshot) {
  const quotes = new Set<string>(["ALL"]);
  snapshot.markets.forEach((market) => {
    if (market.quote_asset) {
      quotes.add(market.quote_asset);
    }
  });
  return Array.from(quotes);
}

function pickMarketsLastUpdated(snapshot: RuntimeSnapshot): string {
  const last = snapshot.markets[0]?.updated_at;
  if (last) {
    return `Последнее обновление: ${last}`;
  }
  if (snapshot.time_sync?.server_time_iso) {
    return `Последнее обновление: ${snapshot.time_sync.server_time_iso}`;
  }
  return "Последнее обновление: n/a";
}

function diagnosticsTone(healthStatus: IntelligenceDiagnosticsSurface["healthStatus"]): Tone {
  if (healthStatus === "green") {
    return "good";
  }
  if (healthStatus === "yellow") {
    return "warn";
  }
  if (healthStatus === "red") {
    return "danger";
  }
  return "warn";
}

function diagnosticsStatusLabel(healthStatus: IntelligenceDiagnosticsSurface["healthStatus"]): string {
  if (healthStatus === "green") {
    return "НОРМА";
  }
  if (healthStatus === "yellow") {
    return "ВНИМАНИЕ";
  }
  if (healthStatus === "red") {
    return "БЛОК";
  }
  return "НЕТ ДАННЫХ";
}

function buildIntelligenceDiagnosticsSurface(
  snapshot: RuntimeSnapshot,
  fallback: ShellSurfaces,
): IntelligenceDiagnosticsSurface {
  const payload = snapshot.intelligence_diagnostics;
  const diagnostics = payload?.diagnostics;
  if (!payload || !diagnostics) {
    return {
      ...fallback.systemStatusRail.intelligenceDiagnostics,
      statusLabel: "НЕТ ДАННЫХ",
      healthStatus: "unavailable",
      statusTone: "warn",
      sourceLabel: "ИСТОЧНИК: СЕРВЕРНЫЙ СНИМОК БЕЗ ДИАГНОСТИКИ",
      detail: "Серверный снимок ещё не отдал диагностику; интерфейс показывает честное состояние недоступности без пути действия.",
    };
  }

  const healthStatus = diagnostics.health_status;
  return {
    title: "Диагностика сигналов",
    statusLabel: diagnosticsStatusLabel(healthStatus),
    healthStatus,
    statusTone: diagnosticsTone(healthStatus),
    totalItems: diagnostics.total_items,
    sectionCounts: diagnostics.section_counts,
    visibleCount: diagnostics.visible_count,
    suppressedCount: diagnostics.suppressed_count,
    blockedCount: diagnostics.blocked_count,
    auditRecordTotal: diagnostics.audit_record_total,
    explanationFactTotal: diagnostics.explanation_fact_total,
    topBlockers: diagnostics.top_blockers,
    topWarnings: diagnostics.top_warnings,
    sourceLabel: "ИСТОЧНИК: СЕРВЕРНАЯ ДИАГНОСТИКА",
    detail: "Сводка здоровья из серверной диагностики очереди внимания без рекомендаций, отправки заявок или командного пути интерфейса.",
  };
}

function rankedStatusLabel(status: string, totalItems: number): string {
  if (status === "ranked_read_model_ready" && totalItems === 0) {
    return "ПУСТО";
  }
  if (status === "ranked_read_model_ready") {
    return "ГОТОВО";
  }
  if (status === "blocked") {
    return "БЛОК";
  }
  return "НЕТ ДАННЫХ";
}

function rankedStatusTone(status: string, totalItems: number): Tone {
  if (status === "ranked_read_model_ready" && totalItems > 0) {
    return "good";
  }
  if (status === "blocked") {
    return "danger";
  }
  return "warn";
}

function rankedSectionLabel(section: string): string {
  const labels: Record<string, string> = {
    priority: "Приоритет",
    review: "Обзор",
    watch: "Наблюдение",
    suppressed: "Подавлен",
    blocked: "Блок",
  };
  return labels[String(section)] ?? "Наблюдение";
}

function rankedBucketLabel(bucket: string): string {
  const labels: Record<string, string> = {
    priority: "приоритет",
    review: "обзор",
    watch: "наблюдение",
    ignore: "игнор",
  };
  return labels[bucket] ?? bucket;
}

function rankedStateLabel(state: string): string {
  const labels: Record<string, string> = {
    candidate_visible: "видимый кандидат",
    candidate_suppressed: "подавлен",
    candidate_blocked: "заблокирован",
    signal_rejected: "сигнал отклонён",
    incomplete: "неполный след",
    priority_candidate: "приоритетный кандидат",
    review_candidate: "кандидат на обзор",
    watch_candidate: "кандидат на наблюдение",
    suppressed: "подавлен",
    blocked: "заблокирован",
  };
  return labels[state] ?? state;
}

function rankedItemTone(section: string): Tone {
  if (section === "priority") {
    return "good";
  }
  if (section === "suppressed") {
    return "warn";
  }
  if (section === "blocked") {
    return "danger";
  }
  return "neutral";
}

function buildRankedOpportunitiesSurface(
  snapshot: RuntimeSnapshot,
  fallback: ShellSurfaces,
): RankedOpportunitiesSurface {
  const payload = snapshot.ranked_opportunities;
  const readModel = payload?.read_model;
  if (!payload || !readModel) {
    return {
      ...fallback.systemStatusRail.rankedOpportunities,
      statusLabel: "ПУСТО",
      statusTone: "neutral",
      totalItems: 0,
      sectionCounts: {
        priority: 0,
        review: 0,
        watch: 0,
        suppressed: 0,
        blocked: 0,
      },
      items: [],
      sourceLabel: "ИСТОЧНИК: СЕРВЕРНЫЙ СНИМОК БЕЗ ОЧЕРЕДИ ВНИМАНИЯ",
      authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
      detail: "Серверная очередь внимания ещё не гидратирована; интерфейс показывает безопасный пустой fallback без рекомендации, заявки или командного пути интерфейса.",
    };
  }

  const rawItems = Array.isArray(readModel.items) ? readModel.items : [];

  const items: RankedOpportunityItemSurface[] = rawItems.slice(0, 5).map((item) => ({
    itemId: item.item_id,
    sectionLabel: rankedSectionLabel(item.section),
    symbol: item.symbol,
    scoreLabel: item.score.toFixed(2),
    bucketLabel: rankedBucketLabel(item.rank_bucket),
    stateLabel: rankedStateLabel(item.final_state),
    reasonLabel: item.primary_reason_code,
    detail: `${item.venue} · ${item.timeframe} · аудит ${item.audit_record_count} / объяснение ${item.explanation_fact_count}`,
    tone: rankedItemTone(item.section),
  }));

  const totalItems = rawItems.length;

  const sectionCounts: RankedOpportunitiesSurface["sectionCounts"] =
    readModel.section_counts ??
    rawItems.reduce<RankedOpportunitiesSurface["sectionCounts"]>(
      (acc, item) => {
        if (item.section === "priority") acc.priority += 1;
        else if (item.section === "review") acc.review += 1;
        else if (item.section === "watch") acc.watch += 1;
        else if (item.section === "suppressed") acc.suppressed += 1;
        else if (item.section === "blocked") acc.blocked += 1;
        return acc;
      },
      {
        priority: 0,
        review: 0,
        watch: 0,
        suppressed: 0,
        blocked: 0,
      },
    );

  return {
    title: "Очередь внимания",
    statusLabel: rankedStatusLabel(payload.status, totalItems),
    statusTone: rankedStatusTone(payload.status, totalItems),
    totalItems,
    sectionCounts,
    items,
    sourceLabel: "ИСТОЧНИК: СЕРВЕРНАЯ ОЧЕРЕДЬ ВНИМАНИЯ",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail:
      totalItems > 0
        ? "Очередь внимания показывает кандидатов из серверной модели без рекомендации, заявки или командного пути интерфейса."
        : "Серверная очередь внимания готова, но источники сигналов ещё не сформировали кандидатов внимания.",
  };
}

function signalSourceStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    ready: "ГОТОВО",
    partial: "ЧАСТИЧНО ГОТОВО",
    degraded: "ВНИМАНИЕ",
    blocked: "БЛОК",
  };
  return labels[status] ?? "НЕТ ДАННЫХ";
}

function signalSourceStatusTone(status: string): Tone {
  if (status === "ready") {
    return "good";
  }
  if (status === "blocked") {
    return "danger";
  }
  if (status === "partial" || status === "degraded") {
    return "warn";
  }
  return "warn";
}

function signalSourceItemStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    ready: "ГОТОВ",
    waiting: "ОЖИДАНИЕ",
    blocked: "БЛОК",
    research_only: "ИССЛЕДОВАНИЕ",
  };
  return labels[status] ?? "НЕТ ДАННЫХ";
}

function signalSourceItemTone(status: string): Tone {
  if (status === "ready") {
    return "good";
  }
  if (status === "blocked") {
    return "danger";
  }
  if (status === "waiting") {
    return "warn";
  }
  return "neutral";
}

function buildSignalSourceReadinessSurface(
  snapshot: RuntimeSnapshot,
  fallback: ShellSurfaces,
): SignalSourceReadinessSurface {
  const payload = snapshot.signal_source_readiness;
  const readModel = payload?.read_model;
  if (!payload || !readModel) {
    return {
      ...fallback.systemStatusRail.signalSourceReadiness,
      statusLabel: "ВНИМАНИЕ",
      statusTone: "warn",
      totalSources: 0,
      readyCount: 0,
      waitingCount: 0,
      blockedCount: 0,
      researchOnlyCount: 0,
      items: [],
      sourceLabel: "ИСТОЧНИК: СЕРВЕРНЫЙ СНИМОК БЕЗ ГОТОВНОСТИ ИСТОЧНИКОВ",
      authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
      detail: "Серверный снимок ещё не отдал readiness по источникам сигналов; интерфейс показывает безопасный fallback без recommendation и execution authority.",
    };
  }

  const items: SignalSourceReadinessItemSurface[] = readModel.items.slice(0, 5).map((item, index) => ({
    itemId: `${item.source_kind}-${index}`,
    label: item.label,
    statusLabel: signalSourceItemStatusLabel(item.readiness_status),
    reasonLabel: item.primary_reason,
    detail: item.detail,
    tone: signalSourceItemTone(item.readiness_status),
  }));

  const compactItems = items
    .slice(0, 3)
    .map((item) => `${item.label}: ${item.statusLabel}`)
    .join(" • ");

  return {
    title: "Готовность источников сигналов",
    statusLabel: signalSourceStatusLabel(payload.status),
    statusTone: signalSourceStatusTone(payload.status),
    totalSources: readModel.total_sources,
    readyCount: readModel.ready_count,
    waitingCount: readModel.waiting_count,
    blockedCount: readModel.blocked_count,
    researchOnlyCount: readModel.research_only_count,
    items,
    sourceLabel: "ИСТОЧНИК: СЕРВЕРНАЯ ГОТОВНОСТЬ ИСТОЧНИКОВ",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: compactItems ? `${readModel.next_action} · ${compactItems}` : readModel.next_action,
  };
}

function marketContextStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    ready: "ГОТОВО",
    degraded: "ВНИМАНИЕ",
    blocked: "БЛОК",
  };
  return labels[status] ?? "НЕТ ДАННЫХ";
}

function marketContextStatusTone(status: string): Tone {
  if (status === "ready") {
    return "good";
  }
  if (status === "blocked") {
    return "danger";
  }
  return "warn";
}

function marketContextRegimeLabel(regime: string): string {
  const labels: Record<string, string> = {
    IMPULSE_UP: "ИМПУЛЬС ВВЕРХ",
    IMPULSE_DOWN: "ИМПУЛЬС ВНИЗ",
    TREND_UP: "ТРЕНД ВВЕРХ",
    TREND_DOWN: "ТРЕНД ВНИЗ",
    RANGE: "ФЛЭТ / ДИАПАЗОН",
  };
  return labels[regime] ?? (regime || "НЕТ ДАННЫХ");
}

function marketContextBandLabel(value: string): string {
  const labels: Record<string, string> = {
    high: "высокая",
    medium: "средняя",
    low: "низкая",
  };
  return labels[value] ?? (value || "НЕТ ДАННЫХ");
}

function buildMarketContextSurface(
  snapshot: RuntimeSnapshot,
  fallback: ShellSurfaces,
): MarketContextSurface {
  const payload = snapshot.market_context;
  const readModel = payload?.read_model;
  const context = readModel?.context;
  if (!payload || !readModel || !context) {
    return {
      ...fallback.systemStatusRail.marketContext,
      statusLabel: "НЕТ ДАННЫХ",
      statusTone: "warn",
      sourceLabel: "ИСТОЧНИК: СЕРВЕРНЫЙ СНИМОК БЕЗ КОНТЕКСТА РЫНКА",
      detail: "Серверный снимок ещё не отдал market context layer; интерфейс показывает честное состояние недоступности без signal runtime.",
    };
  }

  return {
    title: "Контекст рынка",
    statusLabel: marketContextStatusLabel(payload.status),
    statusTone: marketContextStatusTone(payload.status),
    regimeLabel: marketContextRegimeLabel(context.regime),
    liquidityLabel: marketContextBandLabel(context.liquidity_band),
    volatilityLabel: marketContextBandLabel(context.volatility_band),
    spreadLabel: context.spread_bps === null ? "нет данных" : `${context.spread_bps.toFixed(2)} bps`,
    changeLabel: `${context.price_change_percent.toFixed(2)} %`,
    volumeLabel: `${formatNumber(context.quote_volume)} USDT`,
    scoreLabel: context.context_score.toFixed(2),
    sourceLabel: "ИСТОЧНИК: СЕРВЕРНЫЙ КОНТЕКСТ РЫНКА",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: context.summary,
  };
}

function observationStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    skeleton_only: "КАРКАС",
    foundation_ready: "ФУНДАМЕНТ",
    waiting: "ОЖИДАНИЕ",
    waiting_for_market_truth: "ЖДЁТ РЫНОК",
    intake_ready: "INTAKE ГОТОВ",
    intake_degraded: "INTAKE ВНИМАНИЕ",
    intake_accepted: "ПРИНЯТО",
    intake_rejected: "БЛОК",
    blocked: "БЛОК",
  };
  return labels[status] ?? "НЕТ ДАННЫХ";
}

function observationStatusTone(status: string): Tone {
  if (status === "foundation_ready" || status === "intake_ready" || status === "intake_accepted") {
    return "good";
  }
  if (status === "intake_rejected" || status === "blocked") {
    return "danger";
  }
  return "warn";
}

function buildSignalObservationRuntimeFoundationSurface(): SignalObservationRuntimeSurface {
  return {
    title: "Наблюдения сигналов",
    statusLabel: "КАРКАС",
    statusTone: "warn",
    totalClasses: 4,
    items: [
      {
        itemId: "market_observation-foundation",
        label: "Рыночные наблюдения",
        statusLabel: "ФУНДАМЕНТ",
        reasonLabel: "MARKET_CONTEXT_FOUNDATION_READY",
        detail: "Market context и readiness foundation уже существуют; observation runtime остаётся read-only skeleton.",
        tone: "good",
      },
      {
        itemId: "strategy_observation-foundation",
        label: "Стратегические наблюдения",
        statusLabel: "ОЖИДАНИЕ",
        reasonLabel: "STRATEGY_SIGNAL_RUNTIME_NOT_CONFIGURED",
        detail: "Strategy-derived observations ждут отдельный runtime patch без recommendation и execution authority.",
        tone: "warn",
      },
      {
        itemId: "indicator_observation-foundation",
        label: "Индикаторные наблюдения",
        statusLabel: "ОЖИДАНИЕ",
        reasonLabel: "INDICATOR_SIGNAL_RUNTIME_NOT_CONFIGURED",
        detail: "Indicator-derived observations ждут отдельный runtime patch без scanner worker.",
        tone: "warn",
      },
      {
        itemId: "external_observation-foundation",
        label: "Внешние наблюдения",
        statusLabel: "КАРКАС",
        reasonLabel: "EXTERNAL_INTELLIGENCE_SKELETON_ONLY",
        detail: "Внешний observation layer закреплён как skeleton-only foundation без live wallet/profile ingestion.",
        tone: "warn",
      },
    ],
    sourceLabel: "ИСТОЧНИК: FOUNDATION / SIGNAL OBSERVATION RUNTIME",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: "Если отдельный server surface ещё не гидратился, экран показывает canonical foundation card без scanner worker, signal ingestion runtime и командного пути интерфейса.",
  };
}

function buildRecommendationContractFoundationSurface(): RecommendationContractSurface {
  return {
    title: "Контракт recommendation context",
    statusLabel: "НЕТ СЕРВЕРНЫХ ДАННЫХ",
    statusTone: "warn",
    contextKindLabel: "EXPLAIN ONLY",
    allowedInputsLabel: "ожидает сервер",
    forbiddenOutputsLabel: "order / action / command",
    rulesLabel: "0 правил",
    sourceLabel: "ИСТОЧНИК: FOUNDATION / RECOMMENDATION CONTRACT",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: "Recommendation contract ждёт server surface и не создаёт recommendation, action preview, order submit или execution authority.",
  };
}

function buildAssistedTradingFoundationSurfaceFallback(): AssistedTradingFoundationSurface {
  return {
    title: "Контракт assisted trading",
    statusLabel: "НЕТ СЕРВЕРНЫХ ДАННЫХ",
    statusTone: "warn",
    stageLabel: "0.5.x",
    modeLabel: "CONTRACT ONLY",
    stateMachineLabel: "0 состояний",
    forbiddenOutputsLabel: "submit / command / authority",
    rulesLabel: "0 правил",
    sourceLabel: "ИСТОЧНИК: FOUNDATION / ASSISTED TRADING",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: "Assisted trading foundation ждёт server surface и не открывает confirm/cancel, execution intent или order submit.",
  };
}

function buildExternalIntelligenceContourFoundationSurface(): ExternalIntelligenceContourSurface {
  return {
    title: "Внешний контур",
    statusLabel: "КАРКАС",
    statusTone: "warn",
    totalSources: 4,
    items: [
      {
        itemId: "polymarket_profile_flow-foundation",
        label: "Polymarket / profile flow",
        statusLabel: "КАРКАС",
        roleLabel: "prediction / event-flow context",
        detail: "Источник закреплён как future external-intelligence input без live ingestion runtime и execution authority.",
        tone: "warn",
      },
      {
        itemId: "hyperliquid_user_flow-foundation",
        label: "Hyperliquid / user flow",
        statusLabel: "КАРКАС",
        roleLabel: "user-flow context",
        detail: "Источник закреплён как future external-intelligence input без live ingestion runtime и execution authority.",
        tone: "warn",
      },
      {
        itemId: "birdeye_wallet_layer-foundation",
        label: "Birdeye / wallet layer",
        statusLabel: "КАРКАС",
        roleLabel: "wallet enrichment layer",
        detail: "Источник закреплён как future external-intelligence input без live ingestion runtime и execution authority.",
        tone: "warn",
      },
      {
        itemId: "etherscan_multichain_explorer-foundation",
        label: "Etherscan / multichain explorer",
        statusLabel: "КАРКАС",
        roleLabel: "multichain evidence layer",
        detail: "Источник закреплён как future external-intelligence input без live ingestion runtime и execution authority.",
        tone: "warn",
      },
    ],
    sourceLabel: "ИСТОЧНИК: FOUNDATION / ВНЕШНИЙ КОНТУР",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: "Если отдельный server surface ещё не гидратился, экран показывает canonical foundation card: hypothesis-only contour без recommendation, action preview и execution authority.",
  };
}

function buildVenueRegistryFoundationSurface(): VenueRegistrySurface {
  return {
    title: "Реестр venue",
    statusLabel: "ФУНДАМЕНТ",
    statusTone: "warn",
    totalVenues: 7,
    items: [
      {
        itemId: "binance-foundation",
        label: "Binance",
        statusLabel: "СЕЙЧАС",
        marketTypesLabel: "spot",
        detail: "Первый реальный execution path остаётся Binance Spot-first.",
        tone: "good",
      },
      {
        itemId: "bybit-foundation",
        label: "Bybit",
        statusLabel: "ПОЗЖЕ",
        marketTypesLabel: "spot / perpetual / options",
        detail: "Future venue foundation only: execution adapter ещё не подключён.",
        tone: "warn",
      },
      {
        itemId: "okx-foundation",
        label: "OKX",
        statusLabel: "ПОЗЖЕ",
        marketTypesLabel: "spot / perpetual / futures_delivery",
        detail: "Future venue foundation only: execution adapter ещё не подключён.",
        tone: "warn",
      },
      {
        itemId: "kraken-foundation",
        label: "Kraken",
        statusLabel: "ПОЗЖЕ",
        marketTypesLabel: "spot / futures_delivery",
        detail: "Future venue foundation only: execution adapter ещё не подключён.",
        tone: "warn",
      },
      {
        itemId: "coinbase_advanced-foundation",
        label: "Coinbase Advanced",
        statusLabel: "ПОЗЖЕ",
        marketTypesLabel: "spot",
        detail: "Future venue foundation only: execution adapter ещё не подключён.",
        tone: "warn",
      },
      {
        itemId: "hyperliquid-foundation",
        label: "Hyperliquid",
        statusLabel: "ПОЗЖЕ",
        marketTypesLabel: "spot / perpetual",
        detail: "Extended venue: пока используется как research/user-flow foundation.",
        tone: "warn",
      },
    ],
    sourceLabel: "ИСТОЧНИК: FOUNDATION / РЕЕСТР VENUE",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: "Если отдельный server surface ещё не гидратился, экран показывает canonical venue foundation card без multi-exchange execution authority.",
  };
}

function buildSignalObservationRuntimeSurface(
  snapshot: RuntimeSnapshot,
  fallback: ShellSurfaces,
): SignalObservationRuntimeSurface {
  const payload = snapshot.signal_observation_runtime;
  const readModel = payload?.read_model;
  if (!payload || !readModel) {
    return buildSignalObservationRuntimeFoundationSurface();
  }

  const intake = readModel.current_intake;
  const signal = intake?.signal;
  const features = signal?.features ?? {};
  const price = typeof features.last_price === "number" ? ` · цена ${formatNumber(features.last_price, 4)}` : "";
  const spread = typeof features.spread_bps === "number" ? ` · спред ${formatNumber(features.spread_bps, 2)} б.п.` : "";
  const intakeDetail = signal
    ? `${signal.symbol} · ${intake.accepted ? "ПРИНЯТО" : "БЛОК"} · ${signal.timeframe}${price}${spread}`
    : readModel.next_action;

  return {
    title: "Наблюдения сигналов",
    statusLabel: observationStatusLabel(payload.status),
    statusTone: observationStatusTone(payload.status),
    totalClasses: readModel.total_classes,
    items: readModel.items.slice(0, 4).map((item, index) => ({
      itemId: `${item.observation_class}-${index}`,
      label: item.label,
      statusLabel: observationStatusLabel(item.status),
      reasonLabel: item.primary_reason,
      detail: item.detail,
      tone: observationStatusTone(item.status),
    })),
    sourceLabel: "ИСТОЧНИК: SIGNAL INTAKE / СЕРВЕР",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: `${intakeDetail} · принято ${readModel.accepted_count} / блок ${readModel.rejected_count}`,
  };
}

function recommendationContractStatusLabel(status: string): string {
  if (status === "contract_ready") {
    return "КОНТРАКТ ГОТОВ";
  }
  if (status === "blocked") {
    return "БЛОК";
  }
  return "НЕТ ДАННЫХ";
}

function recommendationContractStatusTone(status: string): Tone {
  if (status === "contract_ready") {
    return "good";
  }
  if (status === "blocked") {
    return "danger";
  }
  return "warn";
}

function buildRecommendationContractSurface(
  snapshot: RuntimeSnapshot,
  fallback: ShellSurfaces,
): RecommendationContractSurface {
  const payload = snapshot.recommendation_contracts;
  const readModel = payload?.read_model;
  if (!payload || !readModel) {
    return fallback.systemStatusRail.recommendationContract ?? buildRecommendationContractFoundationSurface();
  }

  return {
    title: "Контракт recommendation context",
    statusLabel: recommendationContractStatusLabel(payload.status),
    statusTone: recommendationContractStatusTone(payload.status),
    contextKindLabel: readModel.context_kind,
    allowedInputsLabel: `${readModel.allowed_inputs.length} источников`,
    forbiddenOutputsLabel: `${readModel.forbidden_outputs.length} запретов`,
    rulesLabel: `${readModel.rules.length} правил`,
    sourceLabel: "ИСТОЧНИК: СЕРВЕРНЫЙ RECOMMENDATION CONTRACT",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: `${readModel.primary_reason} · recommendation context не является приказом, action preview или order submit.`,
  };
}

function assistedTradingStatusLabel(status: string): string {
  if (status === "foundation_ready") {
    return "FOUNDATION ГОТОВ";
  }
  if (status === "blocked") {
    return "БЛОК";
  }
  return "НЕТ ДАННЫХ";
}

function assistedTradingStatusTone(status: string): Tone {
  if (status === "foundation_ready") {
    return "good";
  }
  if (status === "blocked") {
    return "danger";
  }
  return "warn";
}

function buildAssistedTradingFoundationSurface(
  snapshot: RuntimeSnapshot,
  fallback: ShellSurfaces,
): AssistedTradingFoundationSurface {
  const payload = snapshot.assisted_trading_foundation;
  const readModel = payload?.read_model;
  if (!payload || !readModel) {
    return fallback.systemStatusRail.assistedTradingFoundation ?? buildAssistedTradingFoundationSurfaceFallback();
  }

  return {
    title: "Контракт assisted trading",
    statusLabel: assistedTradingStatusLabel(payload.status),
    statusTone: assistedTradingStatusTone(payload.status),
    stageLabel: readModel.stage,
    modeLabel: readModel.mode,
    stateMachineLabel: `${readModel.state_machine.length} состояний`,
    forbiddenOutputsLabel: `${readModel.forbidden_outputs.length} запретов`,
    rulesLabel: `${readModel.rules.length} правил`,
    sourceLabel: "ИСТОЧНИК: СЕРВЕРНЫЙ ASSISTED CONTRACT",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: `${readModel.primary_reason} · confirm/cancel/submit недоступны в v0.5.0.`,
  };
}

function buildExternalIntelligenceContourSurface(
  snapshot: RuntimeSnapshot,
  fallback: ShellSurfaces,
): ExternalIntelligenceContourSurface {
  const payload = snapshot.external_intelligence_contour;
  const readModel = payload?.read_model;
  if (!payload || !readModel) {
    return buildExternalIntelligenceContourFoundationSurface();
  }

  return {
    title: "Внешний контур",
    statusLabel: observationStatusLabel(payload.status),
    statusTone: observationStatusTone(payload.status),
    totalSources: readModel.total_sources,
    items: readModel.descriptors.slice(0, 4).map((item, index) => ({
      itemId: `${item.source_id}-${index}`,
      label: item.label,
      statusLabel: observationStatusLabel(item.readiness_status),
      roleLabel: item.role,
      detail: item.detail,
      tone: observationStatusTone(item.readiness_status),
    })),
    sourceLabel: "ИСТОЧНИК: СЕРВЕРНЫЙ ВНЕШНИЙ КОНТУР",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: `${readModel.next_action} · ${readModel.portability_policy}`,
  };
}

function venueRegistryStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    foundation_only: "ФУНДАМЕНТ",
  };
  return labels[status] ?? "НЕТ ДАННЫХ";
}

function buildVenueRegistrySurface(
  snapshot: RuntimeSnapshot,
  fallback: ShellSurfaces,
): VenueRegistrySurface {
  const payload = snapshot.venue_registry;
  const readModel = payload?.read_model;
  if (!payload || !readModel) {
    return buildVenueRegistryFoundationSurface();
  }

  return {
    title: "Реестр venue",
    statusLabel: venueRegistryStatusLabel(payload.status),
    statusTone: "warn",
    totalVenues: readModel.total_venues,
    items: readModel.items.slice(0, 6).map((item, index) => ({
      itemId: `${item.venue_id}-${index}`,
      label: item.display_name,
      statusLabel: item.readiness === "operational_now" ? "СЕЙЧАС" : "ПОЗЖЕ",
      marketTypesLabel: item.market_types.join(" / "),
      detail: item.notes,
      tone: item.readiness === "operational_now" ? "good" : "warn",
    })),
    sourceLabel: "ИСТОЧНИК: СЕРВЕРНЫЙ РЕЕСТР VENUE",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail: readModel.next_action,
  };
}

function buildUnavailableRows(title: string, detail: string, tone: PanelRow["tone"] = "warn"): PanelRow[] {
  return [
    {
      c1: title,
      c2: "НЕДОСТУПНО",
      c3: "—",
      c4: detail,
      tone,
    },
  ];
}

function journalEventSourceLabel(source: string): string {
  const labels: Record<string, string> = {
    "platform.runtime.read_model": "серверная модель состояния",
    "platform.runtime.market_stream_skeleton": "каркас рыночного потока",
    "platform.runtime.market_snapshot_merge_policy": "правило снимка рынка",
    "platform.runtime.market_stream_transport_plan": "план транспорта рыночного потока",
    "platform.runtime.market_stream_runtime_boundary": "граница запуска рыночного потока",
    "platform.runtime.market_stream_snapshot_candidate": "кандидат снимка рыночного потока",
    "platform.runtime.user_data_stream_readiness": "готовность пользовательского потока",
    "platform.runtime.user_data_stream_runtime_skeleton": "каркас пользовательского потока",
    "platform.runtime.intelligence_diagnostics_surface": "серверная диагностика сигналов",
    "platform.runtime.intelligence_surfaces.diagnostics": "серверная диагностика сигналов",
    "platform.runtime.intelligence_surfaces.signal_source_readiness": "готовность источников сигналов",
    "platform.runtime.intelligence_surfaces.market_context": "контекст рынка",
    "platform.runtime.intelligence_surfaces.signal_observation_runtime": "каркас наблюдений сигналов",
    "platform.runtime.intelligence_surfaces.external_intelligence_contour": "внешний контур",
    "platform.runtime.intelligence_surfaces.venue_registry": "реестр venue",
  };

  return labels[source] ?? "серверный источник";
}

function buildJournalRowsFromEvents(
  events: RuntimeJournalEvent[] | undefined,
  kinds?: RuntimeJournalEvent["kind"][],
): PanelRow[] {
  const allowedKinds = kinds ? new Set(kinds) : null;
  return (events ?? [])
    .filter((event) => (allowedKinds ? allowedKinds.has(event.kind) : true))
    .map((event) => ({
      c1: event.timestamp || "снимок",
      c2: event.title,
      c3: event.status,
      c4: `${event.detail} · источник: ${journalEventSourceLabel(event.source)}`,
      tone: event.tone ?? "neutral",
    }));
}

function buildRuntimeJournalRows(snapshot: RuntimeSnapshot): PanelRow[] {
  const eventRows = buildJournalRowsFromEvents(snapshot.journal_events);
  if (eventRows.length > 0) {
    return eventRows;
  }

  const rows: PanelRow[] = [];

  rows.push({
    c1: snapshot.health.checked_at || "n/a",
    c2: "Связь",
    c3: snapshot.health.ping_ok ? "НОРМА" : "ПРОБЛЕМА",
    c4: snapshot.health.ping_ok
      ? `Пинг ${formatNumber(snapshot.health.ping_latency_ms ?? 0)} мс`
      : snapshot.primary_reason ?? "Пинг не подтверждён",
    tone: snapshot.health.ping_ok ? "good" : "warn",
  });

  rows.push({
    c1: snapshot.time_sync.synced_at || "n/a",
    c2: "Синхронизация времени",
    c3: snapshot.time_sync.time_sync_ok ? "НОРМА" : "ПРОБЛЕМА",
    c4: snapshot.time_sync.time_sync_ok
      ? `Смещение ${formatNumber(snapshot.time_sync.clock_offset_ms ?? 0)} мс / порог ${formatNumber(snapshot.time_sync.max_allowed_offset_ms ?? 0)} мс`
      : `${snapshot.time_sync.primary_reason ?? "Синхронизация времени не подтверждена"} · ${snapshot.time_sync.repair_hint ?? "Проверьте время ОС"}`,
    tone: snapshot.time_sync.time_sync_ok ? "good" : "warn",
  });

  rows.push({
    c1: snapshot.operator_request?.state_version ?? "runtime",
    c2: "Запрос оператора",
    c3: snapshot.operator_request?.review_status ?? "НЕТ ДАННЫХ",
    c4: snapshot.operator_request?.primary_reason ?? "Поверхность запроса не подключена",
    tone: snapshot.operator_request ? "good" : "warn",
  });

  rows.push({
    c1: snapshot.manual_confirm?.stage ?? "gate_only",
    c2: "Ручное подтверждение",
    c3: snapshot.manual_confirm?.required ? "ТРЕБУЕТСЯ" : "НЕ ТРЕБУЕТСЯ",
    c4: snapshot.manual_confirm?.primary_reason ?? "Поверхность подтверждения не подключена",
    tone: snapshot.manual_confirm?.ready ? "good" : "warn",
  });

  return rows;
}

function buildRuntimeStrategyEventRows(snapshot: RuntimeSnapshot): PanelRow[] {
  const rows = buildJournalRowsFromEvents(snapshot.journal_events, ["operator", "strategy", "runtime", "market"]);
  return rows.length > 0
    ? rows
    : buildUnavailableRows("События стратегии не подключены", "Нужен реальный event/runtime source вместо demo-строк.");
}

function buildRuntimeTradeRows(snapshot: RuntimeSnapshot): PanelRow[] {
  const rows = buildJournalRowsFromEvents(snapshot.journal_events, ["trade", "execution"]);
  return rows.length > 0
    ? rows
    : buildUnavailableRows("Сделки не подключены", "Текущий read-only runtime path не отдаёт trade history.");
}

function buildStrategyWorkspaceSurface(snapshot: RuntimeSnapshot, fallback: ShellSurfaces) {
  const operatorRequest = buildOperatorRequestSurface(snapshot, fallback);
  const actionFlow = buildOperatorActionFlowSurface(snapshot, fallback);
  const manualConfirm = buildManualConfirmSurface(snapshot, fallback);
  const usdt = findBalance(snapshot, "USDT");
  const bnb = findBalance(snapshot, "BNB");

  const readinessValue = snapshot.market_data_ok
    ? snapshot.account_read_ok
      ? "ТОЛЬКО ЧТЕНИЕ"
      : "РЫНОК ДОСТУПЕН"
    : "ДЕГРАДАЦИЯ";

  const summary = snapshot.account_read_ok
    ? "Стратегический контур собран от реального Binance runtime: shell читает account-read, market data, request и confirm surfaces без hidden execution authority."
    : "Стратегический контур частично собран от реального runtime, но account-read path ещё не подтверждён; UI обязан показывать честное degraded/unavailable состояние вместо demo-нормы.";

  const explainBullets = [
    `Основной символ: ${snapshot.primary_symbol}`,
    snapshot.account_read_ok
      ? "Баланс и состояние подключения читаются из реального signed backend path."
      : "Account-read path ещё не подтверждён; часть surfaces остаётся в degraded/unavailable состоянии.",
    snapshot.operator_request
      ? `Запрос оператора: ${snapshot.operator_request.review_status === "AWAITING_OPERATOR_REVIEW" ? "ОЖИДАЕТ ПРОВЕРКИ ОПЕРАТОРОМ" : snapshot.operator_request.review_status.replaceAll("_", " ")}`
      : "Запрос оператора ещё не подключён к runtime.",
    snapshot.manual_confirm
      ? `Ручное подтверждение: ${snapshot.manual_confirm.stage}`
      : "Ручное подтверждение ещё не подключено к runtime.",
  ];

  const nextSteps = snapshot.account_read_ok
    ? [
        "Проверить баланс, статус запроса оператора и поверхность ручного подтверждения.",
        "Если данные для экрана отсутствуют, показывать degraded/unavailable состояние вместо demo-нормы.",
      ]
    : [
        "Сначала подтвердить account-read path и синхронизацию времени.",
        "До появления runtime truth не подменять экран выдуманной operational картиной.",
      ];

  return {
    ...fallback.strategyWorkspace,
    title: "Стратегия / Workspace",
    heading: fallback.strategyWorkspace.heading,
    summary,
    readinessFacts: [
      { label: "Готовность", value: readinessValue, tone: snapshot.market_data_ok ? "good" : "warn" },
      { label: "Политика", value: "ALLOW", tone: "good" },
      { label: "Контур исполнения", value: "Binance Spot", tone: "good" },
      {
        label: "BNB баланс",
        value: bnb ? `BNB ${formatNumber(bnb.total, 4)}` : "ДАННЫЕ НЕДОСТУПНЫ",
        tone: bnb ? "good" : "warn",
      },
    ],
    lifecycleFacts: [
      { label: "Жизненный цикл", value: snapshot.manual_confirm?.intent_state ?? "NONE", tone: "neutral" },
      { label: "Режим", value: snapshot.operator_request?.mode ?? "bounded_auto", tone: "warn" },
      { label: "USDT", value: usdt ? `USDT ${formatNumber(usdt.total)}` : "ДАННЫЕ НЕДОСТУПНЫ", tone: usdt ? "good" : "warn" },
      {
        label: "Арминг",
        value: snapshot.operator_request?.operator_armed ? "ВКЛЮЧЕН" : "НЕ ВКЛЮЧЕН",
        tone: snapshot.operator_request?.operator_armed ? "good" : "warn",
      },
      {
        label: "Освобождение",
        value: snapshot.manual_confirm?.operator_release_requested ? "ЗАПРОШЕНО" : "НЕ ЗАПРОШЕНО",
        tone: snapshot.manual_confirm?.operator_release_requested ? "warn" : "good",
      },
    ],
    explainBullets,
    nextSteps,
    operatorRequest,
    actionFlow,
    manualConfirm,
  };
}

function buildOperatorRequestSurface(snapshot: RuntimeSnapshot, fallback: ShellSurfaces) {
  const operatorRequest = snapshot.operator_request;
  if (!operatorRequest) {
    return {
      title: "Запрос оператора",
      reviewStatusLabel: "НЕТ RUNTIME",
      requestSummary: "Runtime request surface ещё не подключена",
      routeLabel: "НЕДОСТУПНО",
      primaryReason: snapshot.primary_reason ?? "OPERATOR_REQUEST_RUNTIME_UNAVAILABLE",
      facts: [
        { label: "Действие", value: "НЕТ ДАННЫХ", tone: "warn" },
        { label: "Символ", value: snapshot.primary_symbol, tone: "neutral" },
        { label: "Стратегия", value: "НЕТ ДАННЫХ", tone: "warn" },
        { label: "Количество", value: "—", tone: "warn" },
        { label: "Запрошено кем", value: "НЕТ ДАННЫХ", tone: "warn" },
        { label: "Намерение", value: "NONE", tone: "neutral" },
        { label: "Арминг оператора", value: "НЕ ВКЛЮЧЕН", tone: "warn" },
        { label: "Версия состояния", value: "runtime-unavailable", tone: "warn" },
      ],
      blockers: [
        "Поверхность запроса ещё не подключена к runtime.",
        "UI остаётся read-only и не подменяет отсутствующую business truth.",
      ],
      nextSteps: [
        "Поднять backend runtime path для operator request surface.",
        "До появления runtime truth не возвращаться к demo-норме.",
      ],
    };
  }

  const blockers =
    operatorRequest.blockers.length > 0
      ? operatorRequest.blockers
      : [operatorRequest.primary_reason ?? "NO_BLOCKERS"];

  const nextSteps = operatorRequest.next_action
    ? [
        operatorRequest.next_action,
        "UI остаётся read-only: поверхность запроса не отправляет ордер на биржу.",
      ]
    : [
        "Проверить payload запроса, блокеры и readiness diagnostics.",
        "UI остаётся read-only: поверхность запроса не отправляет ордер на биржу.",
      ];

  const routeLabel = operatorRequest.submit_enabled
    ? "ЗАПРОС → ПРОВЕРКА → ОТПРАВКА"
    : "ЗАПРОС → ТОЛЬКО ПРОВЕРКА";

  const requestSummary = `${operatorRequest.action.toUpperCase()} ${operatorRequest.symbol} · количество ${formatNumber(operatorRequest.requested_qty, 4)} · ${operatorRequest.mode}`;

  return {
    title: "Запрос оператора",
    reviewStatusLabel:
      operatorRequest.review_status === "AWAITING_OPERATOR_REVIEW"
        ? "ОЖИДАЕТ ПРОВЕРКИ ОПЕРАТОРОМ"
        : operatorRequest.review_status.replaceAll("_", " "),
    requestSummary,
    routeLabel,
    primaryReason: operatorRequest.primary_reason ?? "NONE",
    facts: [
      { label: "Действие", value: operatorRequest.action.toUpperCase(), tone: "warn" },
      { label: "Символ", value: operatorRequest.symbol, tone: "good" },
      { label: "Стратегия", value: operatorRequest.strategy_id, tone: "good" },
      { label: "Количество", value: formatNumber(operatorRequest.requested_qty, 4), tone: "neutral" },
      { label: "Запрошено кем", value: operatorRequest.requested_by, tone: "neutral" },
      { label: "Намерение", value: operatorRequest.intent_state, tone: "neutral" },
      {
        label: "Арминг оператора",
        value: operatorRequest.operator_armed ? "ВКЛЮЧЕН" : "НЕ ВКЛЮЧЕН",
        tone: operatorRequest.operator_armed ? "good" : "warn",
      },
      { label: "Версия состояния", value: operatorRequest.state_version, tone: "neutral" },
    ],
    blockers,
    nextSteps,
  };
}

function buildOperatorActionFlowSurface(snapshot: RuntimeSnapshot, fallback: ShellSurfaces) {
  const actionFlow = snapshot.operator_action_flow;
  if (!actionFlow) {
    return {
      title: "Путь действия оператора",
      stageLabel: "НЕТ RUNTIME",
      routeLabel: "ОБЪЯСНЕНИЕ → ПРЕВЬЮ ЗАПРОСА → ПРЕВЬЮ ПОДТВЕРЖДЕНИЯ",
      nextAllowedActionLabel: "Поднять runtime truth",
      primaryReason: snapshot.primary_reason ?? "OPERATOR_ACTION_FLOW_RUNTIME_UNAVAILABLE",
      facts: [
        { label: "Текущая стадия", value: "runtime_unavailable", tone: "warn" },
        { label: "Статус проверки", value: "НЕТ ДАННЫХ", tone: "warn" },
        { label: "Стадия подтверждения", value: "gate_only", tone: "warn" },
        { label: "Намерение", value: "NONE", tone: "neutral" },
        { label: "Арминг оператора", value: "НЕ ВКЛЮЧЕН", tone: "warn" },
        { label: "Освобождение", value: "НЕ ЗАПРОШЕНО", tone: "good" },
        { label: "Ручное удержание", value: "НЕТ", tone: "good" },
        { label: "Отправка", value: "ВЫКЛЮЧЕНА", tone: "good" },
      ],
      blockers: [
        "Поверхность пути действия ещё не подключена к runtime.",
        "UI не открывает hidden confirm/cancel authority и не отправляет ордер на биржу.",
      ],
      nextSteps: [
        "Поднять backend runtime path для operator action flow preview surface.",
        "До появления runtime truth не возвращаться к demo-норме.",
      ],
    };
  }

  const blockers =
    actionFlow.blockers.length > 0
      ? actionFlow.blockers
      : [actionFlow.primary_reason ?? "NO_BLOCKERS"];

  const nextSteps =
    actionFlow.next_steps.length > 0
      ? actionFlow.next_steps
      : [
          "Проверить объяснение, блокировки и surfaces запроса/подтверждения.",
          "UI остаётся read-only: путь действия не открывает exchange submit.",
        ];

  return {
    title: "Путь действия оператора",
    stageLabel: actionFlow.stage_label,
    routeLabel: actionFlow.route_label,
    nextAllowedActionLabel: actionFlow.next_allowed_action_label,
    primaryReason: actionFlow.primary_reason ?? "NONE",
    facts: [
      { label: "Текущая стадия", value: actionFlow.stage, tone: "warn" },
      { label: "Статус проверки", value: actionFlow.review_status, tone: "warn" },
      { label: "Стадия подтверждения", value: actionFlow.confirm_stage, tone: "warn" },
      { label: "Намерение", value: actionFlow.intent_state, tone: "neutral" },
      {
        label: "Арминг оператора",
        value: actionFlow.operator_armed ? "ВКЛЮЧЕН" : "НЕ ВКЛЮЧЕН",
        tone: actionFlow.operator_armed ? "good" : "warn",
      },
      {
        label: "Освобождение",
        value: actionFlow.operator_release_requested ? "ЗАПРОШЕНО" : "НЕ ЗАПРОШЕНО",
        tone: actionFlow.operator_release_requested ? "warn" : "good",
      },
      {
        label: "Ручное удержание",
        value: actionFlow.operator_manual_hold ? "ВКЛЮЧЕНО" : "ВЫКЛЮЧЕНО",
        tone: actionFlow.operator_manual_hold ? "warn" : "good",
      },
      {
        label: "Отправка",
        value: actionFlow.submit_enabled ? "ВКЛЮЧЕНА" : "ВЫКЛЮЧЕНА",
        tone: actionFlow.submit_enabled ? "danger" : "good",
      },
    ],
    blockers,
    nextSteps,
  };
}

function buildManualConfirmSurface(snapshot: RuntimeSnapshot, fallback: ShellSurfaces) {
  const manualConfirm = snapshot.manual_confirm;
  if (!manualConfirm) {
    return {
      title: "Ручное подтверждение",
      stageLabel: "НЕТ RUNTIME",
      readinessLabel: "Поверхность ручного подтверждения ещё не подключена к runtime.",
      requiredLabel: "НЕТ ДАННЫХ",
      submitLabel: "ВЫКЛЮЧЕНА",
      primaryReason: snapshot.primary_reason ?? "MANUAL_CONFIRM_RUNTIME_UNAVAILABLE",
      facts: [
        { label: "Стадия", value: "runtime_unavailable", tone: "warn" },
        { label: "Намерение", value: "NONE", tone: "neutral" },
        { label: "Арминг оператора", value: "НЕ ВКЛЮЧЕН", tone: "warn" },
        { label: "Отправка", value: "ВЫКЛЮЧЕНА", tone: "warn" },
      ],
      blockers: [
        "Поверхность ручного подтверждения ещё не подключена к runtime.",
        "UI не открывает exchange submit без canonical backend truth.",
      ],
      nextSteps: [
        "Поднять backend runtime path для manual confirm surface.",
        "До появления runtime truth показывать honest unavailable state.",
      ],
    };
  }

  const stageTone =
    manualConfirm.ready ? "good" : manualConfirm.required ? "warn" : "neutral";

  const stageLabel = manualConfirm.ready
    ? "ГОТОВ"
    : manualConfirm.required
      ? "ЗАБЛОКИРОВАН"
      : "ТОЛЬКО GATE";

  const readinessLabel = manualConfirm.ready
    ? "Контур ручного подтверждения готов, но отправка на биржу по-прежнему выключена."
    : manualConfirm.required
      ? "Ручное подтверждение требуется, но path ещё не готов."
      : "Текущий gate path пока не требует ручного подтверждения.";

  const blockers =
    manualConfirm.blockers.length > 0
      ? manualConfirm.blockers
      : [manualConfirm.primary_reason ?? "NO_BLOCKERS"];

  const nextSteps = manualConfirm.next_action
    ? [
        manualConfirm.next_action,
        "UI остаётся read-only: поверхность подтверждения не открывает exchange submit.",
      ]
    : [
        "Проверить арминг оператора, release state и readiness path.",
        "UI остаётся read-only: поверхность подтверждения не открывает exchange submit.",
      ];

  return {
    title: "Ручное подтверждение",
    stageLabel,
    readinessLabel,
    requiredLabel: manualConfirm.required ? "ТРЕБУЕТСЯ" : "НЕ ТРЕБУЕТСЯ",
    submitLabel: manualConfirm.submit_enabled ? "ВКЛЮЧЕНА" : "ВЫКЛЮЧЕНА",
    primaryReason: manualConfirm.primary_reason ?? "NONE",
    facts: [
      { label: "Стадия", value: manualConfirm.stage, tone: stageTone },
      { label: "Намерение", value: manualConfirm.intent_state, tone: "neutral" },
      {
        label: "Арминг оператора",
        value: manualConfirm.operator_armed ? "ВКЛЮЧЕН" : "НЕ ВКЛЮЧЕН",
        tone: manualConfirm.operator_armed ? "good" : "warn",
      },
      {
        label: "Отправка",
        value: manualConfirm.submit_enabled ? "ВКЛЮЧЕНА" : "ВЫКЛЮЧЕНА",
        tone: manualConfirm.submit_enabled ? "danger" : "warn",
      },
    ],
    blockers,
    nextSteps,
  };
}

export function buildRuntimeShellSurfaces(snapshot: RuntimeSnapshot): ShellSurfaces {
  const fallback = SHELL_SURFACES;
  const cockpitProjections = snapshot.cockpit_projections ?? fallback.cockpitProjections;
  const intelligenceDiagnostics = buildIntelligenceDiagnosticsSurface(snapshot, fallback);
  const rankedOpportunities = buildRankedOpportunitiesSurface(snapshot, fallback);
  const signalSourceReadiness = buildSignalSourceReadinessSurface(snapshot, fallback);
  const marketContext = buildMarketContextSurface(snapshot, fallback);
  const signalObservationRuntime = buildSignalObservationRuntimeSurface(snapshot, fallback);
  const recommendationContract = buildRecommendationContractSurface(snapshot, fallback);
  const assistedTradingFoundation = buildAssistedTradingFoundationSurface(snapshot, fallback);
  const externalIntelligenceContour = buildExternalIntelligenceContourSurface(snapshot, fallback);
  const venueRegistry = buildVenueRegistrySurface(snapshot, fallback);
  const primaryTicker = pickPrimaryTicker(snapshot);
  const usdt = findBalance(snapshot, "USDT");
  const bnb = findBalance(snapshot, "BNB");

  if (!snapshot.enabled || !primaryTicker) {
    const offlineReason = snapshot.primary_reason ?? "BINANCE_READ_ONLY_RUNTIME_DISABLED";
    const offlineError = snapshot.error ?? "Live runtime ещё не активирован.";

    return {
      ...fallback,
      topStrip: {
        metrics: [
          { label: "Режим", value: "ОГРАНИЧЕННЫЙ АВТО", tone: "warn" },
          { label: "Биржа", value: "Binance Spot" },
          { label: "Капитал", value: "ДАННЫЕ НЕДОСТУПНЫ", tone: "warn" },
          { label: "BNB", value: "ДАННЫЕ НЕДОСТУПНЫ", tone: "warn" },
          { label: "Стратегия", value: "Rocket + 2 Anchors" },
          { label: "Арминг", value: "НЕ ВКЛЮЧЕН", tone: "warn" },
          { label: "Связь", value: "ДАННЫЕ НЕДОСТУПНЫ", tone: "warn" },
        ],
      },
      operatorMarketState: {
        primarySymbol: fallback.marketsWorkspace.selectedSymbol,
        selectedSymbol: fallback.marketsWorkspace.selectedSymbol,
        watchSymbols: [],
        openSymbols: fallback.marketsWorkspace.selectedSymbol ? [fallback.marketsWorkspace.selectedSymbol] : [],
        source: "runtime_default",
      },
      marketsWorkspace: {
        ...fallback.marketsWorkspace,
        runtimeStatus: "offline",
        runtimeSourceLabel: "ИСТОЧНИК: OFFLINE / PAYLOAD НЕДОСТУПЕН",
        lastUpdatedLabel: "Последнее обновление: n/a",
        rows: [],
        selectedSymbol: null,
        degradedTitle: "Рынки недоступны",
        degradedDetail: offlineError,
      },
      positionsTable: {
        ...fallback.positionsTable,
        rows: buildUnavailableRows("Позиции не подтверждены", "Сначала нужно поднять реальный runtime path."),
      },
      systemStatusRail: {
        ...fallback.systemStatusRail,
        statusSummary: {
          title: "Статус контура",
          value: "ДАННЫЕ НЕДОСТУПНЫ",
          tone: "warn",
        },
        statusLines: [
          { label: "Политика", value: "ALLOW", tone: "good" },
          { label: "Риск", value: "ALLOW", tone: "good" },
          { label: "Готовность", value: "DEGRADED", tone: "warn" },
          { label: "SAFE MODE", value: "OFF", tone: "neutral" },
          { label: "Арминг", value: "НЕ ВКЛЮЧЕН", tone: "warn" },
          { label: "Связь", value: "ДАННЫЕ НЕДОСТУПНЫ", tone: "warn" },
          { label: "BNB", value: "ДАННЫЕ НЕДОСТУПНЫ", tone: "warn" },
          { label: "Капитал", value: "ДАННЫЕ НЕДОСТУПНЫ", tone: "warn" },
        ],
        explainSummary: {
          primaryReason: offlineReason,
          bullets: [
            "Shell не должен показывать боевую demo-норму вместо runtime truth.",
            offlineError,
            "Account-read path и balances пока не подтверждены.",
            "Следующий шаг: поднять read-only runtime и дождаться реальных surfaces.",
          ],
        },
        explainFacts: [
          { label: "Активная стратегия", value: "Rocket + 2 Anchors", tone: "good" },
          { label: "Контур исполнения", value: "Binance Spot", tone: "good" },
          { label: "BNB баланс", value: "ДАННЫЕ НЕДОСТУПНЫ", tone: "warn" },
          { label: "Арминг", value: "НЕ ВКЛЮЧЕН", tone: "warn" },
          { label: "Освобождение", value: "НЕ ЗАПРОШЕНО", tone: "good" },
        ],
        observabilityPanels: [
          {
            title: "Внимание оператора",
            items: [
              { label: "Главный блокер", value: "Арминг оператора не выполнен", tone: "warn" },
              { label: "Runtime", value: offlineReason, tone: "warn" },
              { label: "API", value: snapshot.error ? "НЕДОСТУПЕН" : "ВЫКЛЮЧЕН", tone: "warn" },
            ],
          },
          {
            title: "Свежесть / деградация",
            items: [
              { label: "Runtime truth", value: "НЕДОСТУПНА", tone: "warn" },
              { label: "Demo-норма", value: "ЗАПРЕЩЕНА", tone: "warn" },
            ],
          },
        ],
        operatorActionHint: {
          title: "Следующее действие",
          value:
            snapshot.operator_action_flow?.next_allowed_action_label ??
            "Поднять read-only runtime и дождаться реальных backend surfaces.",
          detail: snapshot.operator_action_flow
            ? `${snapshot.operator_action_flow.route_label}. UI остаётся read-only: path не открывает confirm/cancel или exchange submit.`
            : "UI остаётся read-only: при отсутствии runtime truth экран должен показывать unavailable/degraded state.",
          tone: "warn",
        },
        intelligenceDiagnostics,
        rankedOpportunities,
        signalSourceReadiness,
        marketContext,
        signalObservationRuntime,
        recommendationContract,
        assistedTradingFoundation,
        externalIntelligenceContour,
        venueRegistry,
        journal: {
          ...fallback.systemStatusRail.journal,
          rows: buildRuntimeJournalRows(snapshot),
        },
      },
      tradesTable: {
        ...fallback.tradesTable,
        rows: buildRuntimeTradeRows(snapshot),
      },
      strategyEventsTable: {
        ...fallback.strategyEventsTable,
        rows: buildRuntimeStrategyEventRows(snapshot),
      },
      strategyWorkspace: buildStrategyWorkspaceSurface(snapshot, fallback),
      cockpitProjections,
    };
  }

  const connValue = snapshot.market_data_ok
    ? snapshot.account_read_ok
      ? "LIVE READ-ONLY"
      : "MARKET LIVE"
    : "DEGRADED";
  const marketsRows = buildMarketsRows(snapshot);
  const selectedMarketSymbol =
    marketsRows.find((row) => row.isPrimary)?.symbol ?? marketsRows[0]?.symbol ?? null;

  return {
    ...fallback,
    topStrip: {
      metrics: [
        { label: "Режим", value: "ОГРАНИЧЕННЫЙ АВТО", tone: "warn" },
        { label: "Биржа", value: "Binance Spot" },
        {
          label: "Капитал",
          value: usdt ? `USDT ${formatNumber(usdt.total)}` : "ACCOUNT READ OFF",
          tone: usdt ? "good" : "warn",
        },
        {
          label: "BNB",
          value: bnb ? `BNB ${formatNumber(bnb.total, 4)}` : "ACCOUNT READ OFF",
          tone: bnb ? "good" : "warn",
        },
        { label: "Стратегия", value: "Rocket + 2 Anchors" },
        {
          label: "Арминг",
          value: snapshot.operator_request?.operator_armed ? "ВКЛЮЧЕН" : "НЕ ВКЛЮЧЕН",
          tone: snapshot.operator_request?.operator_armed ? "good" : "warn",
        },
        { label: "Связь", value: connValue, tone: snapshot.market_data_ok ? "good" : "warn" },
      ],
    },
    sidebar: {
      ...fallback.sidebar,
    },
    operatorMarketState: {
      primarySymbol: snapshot.primary_symbol ?? null,
      selectedSymbol: snapshot.primary_symbol ?? null,
      watchSymbols: [],
      openSymbols: snapshot.primary_symbol ? [snapshot.primary_symbol] : [],
      source: "runtime_default",
    },
    marketWorkspace: {
      ...fallback.marketWorkspace,
      symbolLine: `${primaryTicker.symbol} · 1m · Binance Spot`,
      marketSummary: [
        ["Последняя цена", formatNumber(primaryTicker.last_price)],
        ["Bid / Ask", `${formatNumber(primaryTicker.bid_price)} / ${formatNumber(primaryTicker.ask_price)}`],
        ["24ч объём", `${formatNumber(primaryTicker.quote_volume)} USDT`],
        ["Изм. 24ч", `${formatNumber(primaryTicker.price_change_percent)}%`],
      ],
    },
    marketsWorkspace: {
      ...fallback.marketsWorkspace,
      runtimeStatus: snapshot.market_data_ok ? "ready" : "degraded",
      runtimeSourceLabel: snapshot.market_data_ok
        ? "ИСТОЧНИК: LIVE BINANCE READ-ONLY RUNTIME"
        : "ИСТОЧНИК: DEGRADED BINANCE RUNTIME",
      lastUpdatedLabel: pickMarketsLastUpdated(snapshot),
      rows: marketsRows,
      selectedSymbol: selectedMarketSymbol,
      quoteOptions: buildQuoteOptions(snapshot),
      degradedTitle: "Рынки работают в degraded-режиме",
      degradedDetail:
        snapshot.primary_reason ?? "Binance runtime не подтвердил полный market browser payload.",
    },
    positionsTable: {
      ...fallback.positionsTable,
      rows: buildPositionsRows(snapshot),
    },
    systemStatusRail: {
      ...fallback.systemStatusRail,
      statusSummary: {
        title: "Статус контура",
        value: snapshot.market_data_ok ? (snapshot.account_read_ok ? "ТОЛЬКО ЧТЕНИЕ" : "РЫНОК ДОСТУПЕН") : "ДЕГРАДАЦИЯ",
        tone: snapshot.market_data_ok ? "good" : "warn",
      },
      statusLines: [
        { label: "Политика", value: "РАЗРЕШЕНО", tone: "good" },
        { label: "Риск", value: "РАЗРЕШЕНО", tone: "good" },
        { label: "Готовность", value: snapshot.account_read_ok ? "ГОТОВ" : "ЧАСТИЧНО", tone: snapshot.account_read_ok ? "good" : "warn" },
        { label: "БЕЗОПАСНЫЙ РЕЖИМ", value: "ВЫКЛЮЧЕН", tone: "neutral" },
        {
          label: "Арминг",
          value: snapshot.operator_request?.operator_armed ? "ВКЛЮЧЕН" : "НЕ ВКЛЮЧЕН",
          tone: snapshot.operator_request?.operator_armed ? "good" : "warn",
        },
        {
          label: "Связь",
          value: snapshot.health.ping_ok ? `OK / ${formatNumber(snapshot.health.ping_latency_ms ?? 0)} ms` : "ДАННЫЕ НЕДОСТУПНЫ",
          tone: snapshot.health.ping_ok ? "good" : "warn",
        },
        {
          label: "Синхронизация времени",
          value: snapshot.time_sync.time_sync_ok
            ? `${formatNumber(snapshot.time_sync.clock_offset_ms ?? 0)} ms / порог ${formatNumber(snapshot.time_sync.max_allowed_offset_ms ?? 0)} ms`
            : `ОШИБКА / ${formatNumber(snapshot.time_sync.clock_offset_ms ?? 0)} ms > ${formatNumber(snapshot.time_sync.max_allowed_offset_ms ?? 0)} ms`,
          tone: snapshot.time_sync.time_sync_ok ? "good" : "warn",
        },
        { label: "USDT", value: usdt ? `USDT ${formatNumber(usdt.total)}` : "ЧТЕНИЕ АККАУНТА ВЫКЛЮЧЕНО", tone: usdt ? "good" : "warn" },
        { label: "BNB", value: bnb ? `BNB ${formatNumber(bnb.total, 4)}` : "ЧТЕНИЕ АККАУНТА ВЫКЛЮЧЕНО", tone: bnb ? "good" : "warn" },
      ],
      explainSummary: {
        primaryReason: snapshot.primary_reason ?? "BINANCE_READ_ONLY_RUNTIME_OK",
        bullets: [
          `Основной символ: ${primaryTicker.symbol}`,
          snapshot.account_read_ok ? "Баланс читается из реального signed backend path." : "Чтение аккаунта не подтверждено.",
          snapshot.time_sync.time_sync_ok
            ? `Синхронизация времени: OK · ${formatNumber(snapshot.time_sync.clock_offset_ms ?? 0)} ms`
            : `Синхронизация времени: ОШИБКА · ${snapshot.time_sync.repair_hint ?? "запустите repair-команду времени ОС"}`,
          snapshot.bnb_reserve.enabled
            ? `BNB reserve: ${snapshot.bnb_reserve.current_qty < snapshot.bnb_reserve.min_qty ? "НИЗКИЙ" : "OK"}`
            : "Контроль BNB reserve пока выключен.",
        ],
      },
      explainFacts: [
        { label: "Активная стратегия", value: "Rocket + 2 Anchors", tone: "good" },
        { label: "Контур исполнения", value: "Binance Spot", tone: "good" },
        { label: "Тип аккаунта", value: snapshot.account_type ?? "N/A", tone: "neutral" },
        { label: "Торговля разрешена", value: snapshot.can_trade === null ? "N/A" : snapshot.can_trade ? "ДА" : "НЕТ", tone: snapshot.can_trade ? "good" : "warn" },
        {
          label: "Арминг",
          value: snapshot.operator_request?.operator_armed ? "ВКЛЮЧЕН" : "НЕ ВКЛЮЧЕН",
          tone: snapshot.operator_request?.operator_armed ? "good" : "warn",
        },
      ],
      observabilityPanels: [
        {
          title: "Внимание оператора",
          items: [
            { label: "Главный блокер", value: snapshot.primary_reason ?? "Нет", tone: snapshot.primary_reason ? "warn" : "good" },
            { label: "Рыночные данные", value: snapshot.market_data_ok ? "ПОДТВЕРЖДЕНЫ" : "НЕДОСТУПНЫ", tone: snapshot.market_data_ok ? "good" : "warn" },
            { label: "Чтение аккаунта", value: snapshot.account_read_ok ? "ПОДТВЕРЖДЕНО" : "ВЫКЛЮЧЕНО", tone: snapshot.account_read_ok ? "good" : "warn" },
            {
              label: "BNB reserve",
              value: snapshot.bnb_reserve.enabled ? (snapshot.bnb_reserve.reserve_needed ? "НИЗКИЙ" : "OK") : "ВЫКЛЮЧЕН",
              tone: snapshot.bnb_reserve.enabled ? (snapshot.bnb_reserve.reserve_needed ? "warn" : "good") : "neutral",
            },
          ],
        },
        {
          title: "Свежесть / деградация",
          items: [
            { label: "Runtime truth", value: "REAL BACKEND", tone: "good" },
            { label: "Demo-норма", value: "ОТКЛЮЧЕНА", tone: "good" },
          ],
        },
      ],
      operatorActionHint: {
        title: "Следующее действие",
        value:
          snapshot.operator_action_flow?.next_allowed_action_label ??
          (snapshot.account_read_ok
            ? "Проверить баланс и перейти к армингу оператора."
            : "Подтвердить чтение аккаунта и синхронизацию времени."),
        detail: snapshot.operator_action_flow
          ? `${snapshot.operator_action_flow.route_label}. UI остаётся read-only: все данные для экрана должны приходить через backend Binance runtime API.`
          : "UI остаётся read-only: все данные для экрана должны приходить через backend Binance runtime API.",
        tone:
          snapshot.operator_action_flow?.stage === "confirm_preview_ready"
            ? "good"
            : snapshot.account_read_ok
              ? "good"
              : "warn",
      },
      intelligenceDiagnostics,
      rankedOpportunities,
      signalSourceReadiness,
      marketContext,
      signalObservationRuntime,
      recommendationContract,
      assistedTradingFoundation,
      externalIntelligenceContour,
      venueRegistry,
      journal: {
        ...fallback.systemStatusRail.journal,
        rows: buildRuntimeJournalRows(snapshot),
      },
    },
    tradesTable: {
      ...fallback.tradesTable,
      rows: buildRuntimeTradeRows(snapshot),
    },
    strategyEventsTable: {
      ...fallback.strategyEventsTable,
      rows: buildRuntimeStrategyEventRows(snapshot),
    },
    strategyWorkspace: buildStrategyWorkspaceSurface(snapshot, fallback),
    cockpitProjections,
  };
}