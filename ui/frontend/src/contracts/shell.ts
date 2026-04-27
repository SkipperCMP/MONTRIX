export type Tone = "neutral" | "good" | "warn" | "danger";

export type TopMetric = {
  label: string;
  value: string;
  tone?: Tone;
};

export type NavItem = {
  key: string;
  label: string;
};

export type PanelRow = {
  c1: string;
  c2: string;
  c3?: string;
  c4?: string;
  tone?: Tone;
};

export type TableColumn = {
  title: string;
  width?: string;
};

export type TopStripSurface = {
  metrics: TopMetric[];
};

export type SidebarSurface = {
  items: NavItem[];
};

export type OperatorMarketStateSurface = {
  primarySymbol: string | null;
  selectedSymbol: string | null;
  watchSymbols: string[];
  openSymbols: string[];
  source: "runtime_default" | "local_operator_state";
};

export type MarketRowSurface = {
  symbol: string;
  baseAsset: string;
  quoteAsset: string;
  lastPrice: number;
  bidPrice: number;
  askPrice: number;
  priceChangePercent: number;
  quoteVolume: number;
  status: string;
  updatedAt: string;
  spreadAbs: number;
  spreadPct: number;
  isTrading: boolean;
  isLiquid: boolean;
  isWatch: boolean;
  isPrimary: boolean;
};

export type MarketsWorkspaceSurface = {
  title: string;
  subtitle: string;
  runtimeStatus: "ready" | "offline" | "degraded";
  runtimeSourceLabel: string;
  lastUpdatedLabel: string;
  rows: MarketRowSurface[];
  selectedSymbol: string | null;
  searchPlaceholder: string;
  quoteOptions: string[];
  sortOptions: Array<{ key: string; label: string }>;
  emptyStateTitle: string;
  emptyStateDetail: string;
  degradedTitle: string;
  degradedDetail: string;
};

export type MarketCandleSurface = {
  openTimeMs: number;
  closeTimeMs: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  isClosed: boolean;
};

export type MarketWorkspaceSurface = {
  title: string;
  symbolLine: string;
  selectedSymbol: string | null;
  timeframes: string[];
  activeTimeframe: string;
  candles: MarketCandleSurface[];
  candlesStatus: "ready" | "loading" | "degraded" | "empty" | "disabled";
  candlesDetail: string;
  candleSourceLabel: string;
  marketSummary: Array<[string, string]>;
};

export type StrategyWorkspaceFactSurface = {
  label: string;
  value: string;
  tone?: Tone;
};

export type ManualConfirmPresentationSurface = {
  title: string;
  stageLabel: string;
  readinessLabel: string;
  requiredLabel: string;
  submitLabel: string;
  primaryReason: string;
  facts: StrategyWorkspaceFactSurface[];
  blockers: string[];
  nextSteps: string[];
};

export type OperatorRequestPresentationSurface = {
  title: string;
  reviewStatusLabel: string;
  requestSummary: string;
  routeLabel: string;
  primaryReason: string;
  facts: StrategyWorkspaceFactSurface[];
  blockers: string[];
  nextSteps: string[];
};

export type OperatorActionFlowSurface = {
  title: string;
  stageLabel: string;
  routeLabel: string;
  nextAllowedActionLabel: string;
  primaryReason: string;
  facts: StrategyWorkspaceFactSurface[];
  blockers: string[];
  nextSteps: string[];
};

export type StrategyWorkspaceSurface = {
  title: string;
  heading: string;
  summary: string;
  readinessFacts: StrategyWorkspaceFactSurface[];
  lifecycleFacts: StrategyWorkspaceFactSurface[];
  explainBullets: string[];
  nextSteps: string[];
  operatorRequest: OperatorRequestPresentationSurface;
  actionFlow: OperatorActionFlowSurface;
  manualConfirm: ManualConfirmPresentationSurface;
};

export type StatusLineSurface = {
  label: string;
  value: string;
  tone?: Tone;
};

export type StatusSummarySurface = {
  title: string;
  value: string;
  tone?: Tone;
};

export type ExplainFactSurface = {
  label: string;
  value: string;
  tone?: Tone;
};

export type ExplainSummarySurface = {
  primaryReason: string;
  bullets: string[];
};

export type ObservabilityPanelItemSurface = {
  label: string;
  value: string;
  tone?: Tone;
};

export type ObservabilityPanelSurface = {
  title: string;
  items: ObservabilityPanelItemSurface[];
};

export type OperatorActionHintSurface = {
  title: string;
  value: string;
  detail: string;
  tone?: Tone;
};

export type DiagnosticReasonSurface = {
  code: string;
  count: number;
  kind: "blocker" | "warning";
};

export type IntelligenceDiagnosticsSurface = {
  title: string;
  statusLabel: string;
  healthStatus: "green" | "yellow" | "red" | "unavailable";
  statusTone?: Tone;
  totalItems: number;
  sectionCounts: Record<"priority" | "review" | "watch" | "suppressed" | "blocked", number>;
  visibleCount: number;
  suppressedCount: number;
  blockedCount: number;
  auditRecordTotal: number;
  explanationFactTotal: number;
  topBlockers: DiagnosticReasonSurface[];
  topWarnings: DiagnosticReasonSurface[];
  sourceLabel: string;
  detail: string;
};

export type RankedOpportunityItemSurface = {
  itemId: string;
  sectionLabel: string;
  symbol: string;
  scoreLabel: string;
  bucketLabel: string;
  stateLabel: string;
  reasonLabel: string;
  detail: string;
  tone?: Tone;
};

export type RankedOpportunitiesSurface = {
  title: string;
  statusLabel: string;
  statusTone?: Tone;
  totalItems: number;
  sectionCounts: Record<"priority" | "review" | "watch" | "suppressed" | "blocked", number>;
  items: RankedOpportunityItemSurface[];
  sourceLabel: string;
  authorityLabel: string;
  detail: string;
};

export type SignalSourceReadinessItemSurface = {
  itemId: string;
  label: string;
  statusLabel: string;
  reasonLabel: string;
  detail: string;
  tone?: Tone;
};

export type SignalSourceReadinessSurface = {
  title: string;
  statusLabel: string;
  statusTone?: Tone;
  totalSources: number;
  readyCount: number;
  waitingCount: number;
  blockedCount: number;
  researchOnlyCount: number;
  items: SignalSourceReadinessItemSurface[];
  sourceLabel: string;
  authorityLabel: string;
  detail: string;
};

export type MarketContextSurface = {
  title: string;
  statusLabel: string;
  statusTone?: Tone;
  regimeLabel: string;
  liquidityLabel: string;
  volatilityLabel: string;
  spreadLabel: string;
  changeLabel: string;
  volumeLabel: string;
  scoreLabel: string;
  sourceLabel: string;
  authorityLabel: string;
  detail: string;
};

export type SignalObservationRuntimeItemSurface = {
  itemId: string;
  label: string;
  statusLabel: string;
  reasonLabel: string;
  detail: string;
  tone?: Tone;
};

export type SignalObservationRuntimeSurface = {
  title: string;
  statusLabel: string;
  statusTone?: Tone;
  totalClasses: number;
  items: SignalObservationRuntimeItemSurface[];
  sourceLabel: string;
  authorityLabel: string;
  detail: string;
};

export type RecommendationContractSurface = {
  title: string;
  statusLabel: string;
  statusTone?: Tone;
  contextKindLabel: string;
  allowedInputsLabel: string;
  forbiddenOutputsLabel: string;
  rulesLabel: string;
  sourceLabel: string;
  authorityLabel: string;
  detail: string;
};

export type AssistedTradingFoundationSurface = {
  title: string;
  statusLabel: string;
  statusTone?: Tone;
  stageLabel: string;
  modeLabel: string;
  stateMachineLabel: string;
  forbiddenOutputsLabel: string;
  rulesLabel: string;
  sourceLabel: string;
  authorityLabel: string;
  detail: string;
};

export type MarketChartObservationSurface = {
  title: string;
  statusLabel: string;
  statusTone?: Tone;
  symbol: string;
  timeframe: string;
  candleCount: number;
  lastCloseLabel: string;
  rangeLabel: string;
  volumeLabel: string;
  freshnessLabel: string;
  sourceLabel: string;
  authorityLabel: string;
  detail: string;
  blockers: string[];
  warnings: string[];
};

export type ExternalIntelligenceSourceSurface = {
  itemId: string;
  label: string;
  statusLabel: string;
  roleLabel: string;
  detail: string;
  tone?: Tone;
};

export type ExternalIntelligenceContourSurface = {
  title: string;
  statusLabel: string;
  statusTone?: Tone;
  totalSources: number;
  items: ExternalIntelligenceSourceSurface[];
  sourceLabel: string;
  authorityLabel: string;
  detail: string;
};

export type VenueRegistryItemSurface = {
  itemId: string;
  label: string;
  statusLabel: string;
  marketTypesLabel: string;
  detail: string;
  tone?: Tone;
};

export type VenueRegistrySurface = {
  title: string;
  statusLabel: string;
  statusTone?: Tone;
  totalVenues: number;
  items: VenueRegistryItemSurface[];
  sourceLabel: string;
  authorityLabel: string;
  detail: string;
};

export type CockpitProjectionCardSurface = {
  label: string;
  value: string;
  tone?: Tone;
};

export type CockpitProjectionSectionSurface = {
  title: string;
  statusLabel: string;
  primaryReason: string;
  cards: CockpitProjectionCardSurface[];
  bullets: string[];
};

export type CockpitProjectionsSurface = {
  operator: CockpitProjectionSectionSurface;
  portfolio: CockpitProjectionSectionSurface;
  journal: CockpitProjectionSectionSurface;
  market: CockpitProjectionSectionSurface;
};

export type JournalSurface = {
  columns: TableColumn[];
  rows: PanelRow[];
  variant?: "default" | "compactRail";
};

export type SystemStatusRailSurface = {
  statusSummary: StatusSummarySurface;
  statusLines: StatusLineSurface[];
  explainSummary: ExplainSummarySurface;
  explainFacts: ExplainFactSurface[];
  observabilityPanels: ObservabilityPanelSurface[];
  operatorActionHint: OperatorActionHintSurface;
  intelligenceDiagnostics: IntelligenceDiagnosticsSurface;
  rankedOpportunities: RankedOpportunitiesSurface;
  signalSourceReadiness: SignalSourceReadinessSurface;
  marketContext: MarketContextSurface;
  signalObservationRuntime: SignalObservationRuntimeSurface;
  recommendationContract: RecommendationContractSurface;
  assistedTradingFoundation: AssistedTradingFoundationSurface;
  externalIntelligenceContour: ExternalIntelligenceContourSurface;
  venueRegistry: VenueRegistrySurface;
  journal: JournalSurface;
};

export type ShellSurfaces = {
  topStrip: TopStripSurface;
  sidebar: SidebarSurface;
  operatorMarketState: OperatorMarketStateSurface;
  marketWorkspace: MarketWorkspaceSurface;
  marketsWorkspace: MarketsWorkspaceSurface;
  strategyWorkspace: StrategyWorkspaceSurface;
  systemStatusRail: SystemStatusRailSurface;
  cockpitProjections: CockpitProjectionsSurface;
  positionsTable: {
    columns: TableColumn[];
    rows: PanelRow[];
  };
  tradesTable: {
    columns: TableColumn[];
    rows: PanelRow[];
  };
  strategyEventsTable: {
    columns: TableColumn[];
    rows: PanelRow[];
  };
};