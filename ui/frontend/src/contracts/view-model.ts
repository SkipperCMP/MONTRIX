import type {
  MarketWorkspaceSurface,
  MarketsWorkspaceSurface,
  OperatorMarketStateSurface,
  ShellSurfaces,
  SidebarSurface,
  StrategyWorkspaceSurface,
  SystemStatusRailSurface,
  CockpitProjectionsSurface,
  TableColumn,
  PanelRow,
  TopStripSurface,
} from "./shell";

export type ShellTableViewModel = {
  title: string;
  columns: TableColumn[];
  rows: PanelRow[];
  variant?: "default" | "compactRail";
};

export type ShellViewModel = {
  topStrip: TopStripSurface;
  sidebar: SidebarSurface;
  operatorMarketState: OperatorMarketStateSurface;
  marketWorkspace: MarketWorkspaceSurface;
  marketsWorkspace: MarketsWorkspaceSurface;
  strategyWorkspace: StrategyWorkspaceSurface;
  systemStatusRail: SystemStatusRailSurface;
  cockpitProjections: CockpitProjectionsSurface;
  positionsTable: ShellTableViewModel;
  tradesTable: ShellTableViewModel;
  strategyEventsTable: ShellTableViewModel;
};

export type ShellViewModelInput = ShellSurfaces;