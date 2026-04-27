import type { MarketRowSurface } from "../contracts/shell";
import type { ShellViewModel, ShellViewModelInput } from "../contracts/view-model";

function formatNumber(value: number, digits = 2): string {
  return new Intl.NumberFormat("ru-RU", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(value);
}

function pickFocusedMarket(
  input: ShellViewModelInput,
  focusedMarketSymbol?: string | null,
): MarketRowSurface | undefined {
  return (
    input.marketsWorkspace.rows.find((row) => row.symbol === focusedMarketSymbol) ??
    input.marketsWorkspace.rows.find((row) => row.isPrimary) ??
    input.marketsWorkspace.rows[0]
  );
}

export function buildShellViewModel(
  input: ShellViewModelInput,
  focusedMarketSymbol?: string | null,
): ShellViewModel {
  const focusedMarket = pickFocusedMarket(input, focusedMarketSymbol);

  return {
    topStrip: input.topStrip,
    sidebar: input.sidebar,
    operatorMarketState: input.operatorMarketState,
    marketWorkspace: focusedMarket
      ? {
          ...input.marketWorkspace,
          selectedSymbol: focusedMarket.symbol,
          symbolLine: `${focusedMarket.symbol} · ${input.marketWorkspace.activeTimeframe} · Binance Spot`,
          marketSummary: [
            ["Последняя цена", formatNumber(focusedMarket.lastPrice)],
            [
              "Bid / Ask",
              `${formatNumber(focusedMarket.bidPrice)} / ${formatNumber(focusedMarket.askPrice)}`,
            ],
            ["24ч объём", `${formatNumber(focusedMarket.quoteVolume)} USDT`],
            ["Изм. 24ч", `${formatNumber(focusedMarket.priceChangePercent)}%`],
          ],
        }
      : input.marketWorkspace,
    marketsWorkspace: {
      ...input.marketsWorkspace,
      selectedSymbol:
        input.operatorMarketState.selectedSymbol ??
        focusedMarket?.symbol ??
        input.marketsWorkspace.selectedSymbol,
    },
    strategyWorkspace: input.strategyWorkspace,
    systemStatusRail: input.systemStatusRail,
    cockpitProjections: input.cockpitProjections,
    positionsTable: {
      title: "Позиции",
      columns: input.positionsTable.columns,
      rows: input.positionsTable.rows,
    },
    tradesTable: {
      title: "Сделки / События",
      columns: input.tradesTable.columns,
      rows: input.tradesTable.rows,
    },
    strategyEventsTable: {
      title: "События стратегии",
      columns: input.strategyEventsTable.columns,
      rows: input.strategyEventsTable.rows,
    },
  };
}