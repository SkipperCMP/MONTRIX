import type { ShellViewModel } from "../contracts/view-model";
import { OPERATOR_COCKPIT_LAYOUT } from "../contracts/layout";
import { CockpitWorkspace } from "./CockpitWorkspace";
import { ExplainWorkspace } from "./ExplainWorkspace";
import { JournalWorkspace } from "./JournalWorkspace";
import { MarketWorkspace } from "./MarketWorkspace";
import { MarketsWorkspace } from "./MarketsWorkspace";
import { PortfolioWorkspace } from "./PortfolioWorkspace";
import { StrategyWorkspace } from "./StrategyWorkspace";

export function pageUsesRightRail(activePage: string) {
  return activePage === "market";
}

export function pageUsesSplitMainRows(activePage: string) {
  return activePage === "strategy";
}

export function WorkspacePageView({
  activePage,
  viewModel,
  onOpenMarket,
  onSetPrimarySymbol,
  onSetSelectedSymbol,
  onSetWatchSymbols,
}: {
  activePage: string;
  viewModel: ShellViewModel;
  onOpenMarket?: (symbol: string) => void;
  onSetPrimarySymbol?: (symbol: string) => void;
  onSetSelectedSymbol?: (symbol: string) => void;
  onSetWatchSymbols?: (symbols: string[]) => void;
}) {
  if (activePage === "cockpit") {
    return (
      <CockpitWorkspace
        marketWorkspace={viewModel.marketWorkspace}
        systemStatusRail={viewModel.systemStatusRail}
        cockpitProjections={viewModel.cockpitProjections}
        positionsTable={viewModel.positionsTable}
      />
    );
  }

  if (activePage === "strategy") {
    const strategyEventsTable = viewModel.strategyEventsTable;
    void strategyEventsTable;

    return (
      <section style={{ display: "grid", gap: 0, minWidth: 0 }}>
        <StrategyWorkspace
          surface={viewModel.strategyWorkspace}
          systemStatusRail={viewModel.systemStatusRail}
        />
      </section>
    );
  }

  if (activePage === "portfolio") {
    return (
      <PortfolioWorkspace
        topStrip={viewModel.topStrip}
        systemStatusRail={viewModel.systemStatusRail}
        positionsTable={viewModel.positionsTable}
        tradesTable={viewModel.tradesTable}
      />
    );
  }

  if (activePage === "explain") {
    return <ExplainWorkspace surface={viewModel.systemStatusRail} />;
  }

  if (activePage === "journal") {
    return (
      <JournalWorkspace
        surface={viewModel.systemStatusRail}
        tradesTable={viewModel.tradesTable}
        strategyEventsTable={viewModel.strategyEventsTable}
      />
    );
  }

  if (activePage === "markets") {
    return (
      <MarketsWorkspace
        surface={viewModel.marketsWorkspace}
        operatorMarketState={viewModel.operatorMarketState}
        onOpenMarket={onOpenMarket}
        onSetPrimarySymbol={onSetPrimarySymbol}
        onSetSelectedSymbol={onSetSelectedSymbol}
        onSetWatchSymbols={onSetWatchSymbols}
      />
    );
  }

  return (
    <section style={{ display: "grid", gap: 0, minWidth: 0 }}>
      <MarketWorkspace surface={viewModel.marketWorkspace} compactMarket />
    </section>
  );
}