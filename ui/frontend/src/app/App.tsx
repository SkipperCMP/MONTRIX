import { useCallback, useEffect, useMemo, useState } from "react";
import { OPERATOR_COCKPIT_LAYOUT } from "../contracts/layout";
import type { MarketCandleSurface, MarketChartObservationSurface, MarketRowSurface, OperatorMarketStateSurface, Tone } from "../contracts/shell";
import { TERMINAL_THEME } from "../contracts/theme";
import { buildShellViewModel } from "../shared/build-shell-view-model";
import { buildBootstrapShellSurfaces, buildRuntimeShellSurfaces } from "../shared/runtime-shell-data";
import { TopStrip } from "../widgets/TopStrip";
import { SidebarNav } from "../widgets/SidebarNav";
import { SystemStatusRail } from "../widgets/SystemStatusRail";
import {
  WorkspacePageView,
  pageUsesRightRail,
  pageUsesSplitMainRows,
} from "../workspaces/WorkspacePageView";

const WATCHLIST_STORAGE_KEY = "montrix.markets.watchlist.v1";
const PRIMARY_SYMBOL_STORAGE_KEY = "montrix.markets.primary-symbol.v1";
const OPEN_SYMBOLS_STORAGE_KEY = "montrix.markets.open-symbols.v1";

function areSymbolListsEqual(left: string[], right: string[]): boolean {
  return left.length === right.length && left.every((symbol, index) => symbol === right[index]);
}

function readStoredWatchSymbols(): string[] {
  try {
    const raw = window.localStorage.getItem(WATCHLIST_STORAGE_KEY);
    if (!raw) {
      return [];
    }
    const parsed = JSON.parse(raw) as string[];
    return Array.isArray(parsed) ? parsed.filter((symbol): symbol is string => typeof symbol === "string") : [];
  } catch {
    return [];
  }
}

function readStoredPrimarySymbol(): string | null {
  try {
    const raw = window.localStorage.getItem(PRIMARY_SYMBOL_STORAGE_KEY);
    return raw && raw.trim() ? raw : null;
  } catch {
    return null;
  }
}

function readStoredOpenSymbols(): string[] {
  try {
    const raw = window.localStorage.getItem(OPEN_SYMBOLS_STORAGE_KEY);
    if (!raw) {
      return [];
    }
    const parsed = JSON.parse(raw) as string[];
    return Array.isArray(parsed) ? parsed.filter((symbol): symbol is string => typeof symbol === "string") : [];
  } catch {
    return [];
  }
}

function uniqueSymbols(symbols: Array<string | null | undefined>): string[] {
  return Array.from(new Set(symbols.filter((symbol): symbol is string => Boolean(symbol))));
}

function pickAvailableSymbol(
  candidates: Array<string | null | undefined>,
  availableSymbols: string[],
): string | null {
  const available = new Set(availableSymbols);
  for (const candidate of candidates) {
    if (!candidate) {
      continue;
    }
    if (!available.size || available.has(candidate)) {
      return candidate;
    }
  }
  return null;
}

function normalizeWatchSymbols(symbols: string[], availableSymbols: string[]): string[] {
  const unique = uniqueSymbols(symbols);
  if (!availableSymbols.length) {
    return unique;
  }
  const available = new Set(availableSymbols);
  return unique.filter((symbol) => available.has(symbol));
}

function normalizeOpenSymbols(symbols: string[], availableSymbols: string[]): string[] {
  const unique = uniqueSymbols(symbols).slice(0, 8);
  if (!availableSymbols.length) {
    return unique;
  }
  const available = new Set(availableSymbols);
  return unique.filter((symbol) => available.has(symbol));
}

function addOpenSymbol(symbols: string[], symbol: string): string[] {
  return uniqueSymbols([symbol, ...symbols]).slice(0, 8);
}

type MarketChartStatus = "ready" | "loading" | "degraded" | "empty" | "disabled";

function formatChartValue(value: number): string {
  return new Intl.NumberFormat("ru-RU", {
    minimumFractionDigits: value < 10 ? 4 : 2,
    maximumFractionDigits: value < 10 ? 4 : 2,
  }).format(value);
}

function chartObservationStatusLabel(status: MarketChartStatus): string {
  const labels: Record<MarketChartStatus, string> = {
    ready: "ГРАФИК ГОТОВ",
    loading: "ЗАГРУЗКА",
    degraded: "ГРАФИК DEGRADED",
    empty: "НЕТ СВЕЧЕЙ",
    disabled: "ГРАФИК ВЫКЛЮЧЕН",
  };
  return labels[status];
}

function chartObservationTone(status: MarketChartStatus): Tone {
  if (status === "ready") {
    return "good";
  }
  if (status === "loading") {
    return "neutral";
  }
  return "warn";
}

function buildInitialMarketChartObservation({
  symbol,
  timeframe,
  candles,
  status,
  detail,
}: {
  symbol: string;
  timeframe: string;
  candles: MarketCandleSurface[];
  status: MarketChartStatus;
  detail: string;
}): MarketChartObservationSurface {
  const lastCandle = candles[candles.length - 1];

  return {
    title: "График / Наблюдение рынка",
    statusLabel: chartObservationStatusLabel(status),
    statusTone: chartObservationTone(status),
    symbol,
    timeframe,
    candleCount: candles.length,
    lastCloseLabel: lastCandle ? formatChartValue(lastCandle.close) : "—",
    rangeLabel: lastCandle ? `${formatChartValue(lastCandle.low)} / ${formatChartValue(lastCandle.high)}` : "—",
    volumeLabel: lastCandle ? formatChartValue(lastCandle.volume) : "—",
    freshnessLabel: "ожидает загрузку графика",
    sourceLabel: "ИСТОЧНИК: MARKET WORKSPACE / BACKEND UIKLINES",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail,
    blockers: status === "ready" ? [] : ["MARKET_CHART_OBSERVATION_WAITING_FOR_CANDLES"],
    warnings: ["OBSERVATION_ONLY_NO_RECOMMENDATION"],
  };
}

function loadStoredOperatorMarketState(
  bootstrapState: OperatorMarketStateSurface,
): OperatorMarketStateSurface {
  const storedWatchSymbols = readStoredWatchSymbols();
  const storedPrimarySymbol = readStoredPrimarySymbol();
  const storedOpenSymbols = readStoredOpenSymbols();

  if (!storedWatchSymbols.length && !storedPrimarySymbol && !storedOpenSymbols.length) {
    return bootstrapState;
  }

  const selectedSymbol = storedPrimarySymbol ?? bootstrapState.selectedSymbol ?? bootstrapState.primarySymbol;
  const openSymbols = storedOpenSymbols.length
    ? storedOpenSymbols
    : uniqueSymbols([selectedSymbol, bootstrapState.primarySymbol, ...bootstrapState.openSymbols]);

  return {
    primarySymbol: storedPrimarySymbol ?? bootstrapState.primarySymbol,
    selectedSymbol,
    watchSymbols: storedWatchSymbols,
    openSymbols,
    source: "local_operator_state",
  };
}

function buildCanonicalOperatorMarketState(
  runtimeState: OperatorMarketStateSurface,
  localState: OperatorMarketStateSurface,
  marketRows: MarketRowSurface[],
  runtimeSelectedSymbol: string | null,
): OperatorMarketStateSurface {
  const availableSymbols = marketRows.map((row) => row.symbol);
  const runtimePrimarySymbol = pickAvailableSymbol(
    [runtimeState.primarySymbol, runtimeState.selectedSymbol, runtimeSelectedSymbol, availableSymbols[0]],
    availableSymbols,
  );
  const runtimeFocusedSymbol = pickAvailableSymbol(
    [runtimeState.selectedSymbol, runtimePrimarySymbol, runtimeSelectedSymbol, availableSymbols[0]],
    availableSymbols,
  );

  const runtimeOpenSymbols = normalizeOpenSymbols(
    [runtimeFocusedSymbol, runtimePrimarySymbol, ...runtimeState.openSymbols],
    availableSymbols,
  );

  if (localState.source !== "local_operator_state") {
    return {
      primarySymbol: runtimePrimarySymbol,
      selectedSymbol: runtimeFocusedSymbol,
      watchSymbols: [],
      openSymbols: runtimeOpenSymbols,
      source: "runtime_default",
    };
  }

  const localPrimarySymbol = pickAvailableSymbol(
    [localState.primarySymbol, localState.selectedSymbol, runtimePrimarySymbol, runtimeFocusedSymbol, availableSymbols[0]],
    availableSymbols,
  );
  const localSelectedSymbol = pickAvailableSymbol(
    [localState.selectedSymbol, localPrimarySymbol, runtimeFocusedSymbol, runtimePrimarySymbol, availableSymbols[0]],
    availableSymbols,
  );

  const localOpenSymbols = normalizeOpenSymbols(localState.openSymbols, availableSymbols);

  return {
    primarySymbol: localPrimarySymbol,
    selectedSymbol: localSelectedSymbol,
    watchSymbols: normalizeWatchSymbols(localState.watchSymbols, availableSymbols),
    openSymbols: localOpenSymbols.length
      ? localOpenSymbols
      : normalizeOpenSymbols([localSelectedSymbol, localPrimarySymbol, ...runtimeOpenSymbols], availableSymbols),
    source: "local_operator_state",
  };
}

export default function App() {
  const bootstrapSurfaces = useMemo(() => buildBootstrapShellSurfaces(), []);
  const [surfaces, setSurfaces] = useState(bootstrapSurfaces);
  const [localOperatorMarketState, setLocalOperatorMarketState] = useState(() =>
    loadStoredOperatorMarketState(bootstrapSurfaces.operatorMarketState),
  );

  const operatorMarketState = useMemo(
    () =>
      buildCanonicalOperatorMarketState(
        surfaces.operatorMarketState,
        localOperatorMarketState,
        surfaces.marketsWorkspace.rows,
        surfaces.marketsWorkspace.selectedSymbol,
      ),
    [surfaces, localOperatorMarketState],
  );
  const focusedMarketSymbol =
    operatorMarketState.selectedSymbol ?? operatorMarketState.primarySymbol ?? null;

  const viewModel = useMemo(
    () =>
      buildShellViewModel(
        {
          ...surfaces,
          operatorMarketState,
        },
        focusedMarketSymbol,
      ),
    [surfaces, operatorMarketState, focusedMarketSymbol],
  );
  const [marketChartObservation, setMarketChartObservation] = useState(() =>
    buildInitialMarketChartObservation({
      symbol: viewModel.marketWorkspace.selectedSymbol ?? focusedMarketSymbol ?? "BTCUSDT",
      timeframe: viewModel.marketWorkspace.activeTimeframe,
      candles: viewModel.marketWorkspace.candles,
      status: viewModel.marketWorkspace.candlesStatus,
      detail: "Market chart observation ожидает первую загрузку Binance REST UIKlines из вкладки Рынок.",
    }),
  );
  const [activeNavKey, setActiveNavKey] = useState(viewModel.sidebar.items[0]?.key ?? "market");

  useEffect(() => {
    setMarketChartObservation((current) => {
      const nextSymbol = viewModel.marketWorkspace.selectedSymbol ?? focusedMarketSymbol ?? current.symbol;
      if (current.symbol === nextSymbol && current.timeframe === viewModel.marketWorkspace.activeTimeframe) {
        return current;
      }
      return buildInitialMarketChartObservation({
        symbol: nextSymbol,
        timeframe: viewModel.marketWorkspace.activeTimeframe,
        candles: viewModel.marketWorkspace.candles,
        status: viewModel.marketWorkspace.candlesStatus,
        detail: "Market chart observation переключён на новый active symbol и ждёт загрузку графика.",
      });
    });
  }, [focusedMarketSymbol, viewModel.marketWorkspace]);

  useEffect(() => {
    let cancelled = false;

    async function loadRuntime() {
      try {
        const response = await fetch("/api/runtime/binance-read-only");
        const payload = await response.json();
        if (!cancelled) {
          setSurfaces(buildRuntimeShellSurfaces(payload));
        }
      } catch {
        return;
      }
    }

    loadRuntime();
    const timer = window.setInterval(loadRuntime, 5000);

    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, []);

  useEffect(() => {
    if (operatorMarketState.source !== "local_operator_state") {
      return;
    }

    try {
      window.localStorage.setItem(WATCHLIST_STORAGE_KEY, JSON.stringify(operatorMarketState.watchSymbols));
      window.localStorage.setItem(OPEN_SYMBOLS_STORAGE_KEY, JSON.stringify(operatorMarketState.openSymbols));
      if (operatorMarketState.primarySymbol) {
        window.localStorage.setItem(PRIMARY_SYMBOL_STORAGE_KEY, operatorMarketState.primarySymbol);
      }
    } catch {
      return;
    }
  }, [operatorMarketState]);

  const showRightRail = pageUsesRightRail(activeNavKey);
  const useSplitMainRows = pageUsesSplitMainRows(activeNavKey);

  const handleOpenMarket = useCallback((symbol: string) => {
    setLocalOperatorMarketState((current) => {
      const openSymbols = addOpenSymbol(current.openSymbols, symbol);
      if (
        current.selectedSymbol === symbol &&
        current.source === "local_operator_state" &&
        areSymbolListsEqual(current.openSymbols, openSymbols)
      ) {
        return current;
      }
      return {
        ...current,
        selectedSymbol: symbol,
        openSymbols,
        source: "local_operator_state",
      };
    });
    setActiveNavKey("market");
  }, []);

  const handleSetPrimarySymbol = useCallback((symbol: string) => {
    setLocalOperatorMarketState((current) => {
      const openSymbols = addOpenSymbol(current.openSymbols, symbol);
      if (
        current.primarySymbol === symbol &&
        current.selectedSymbol === symbol &&
        current.source === "local_operator_state" &&
        areSymbolListsEqual(current.openSymbols, openSymbols)
      ) {
        return current;
      }
      return {
        ...current,
        primarySymbol: symbol,
        selectedSymbol: symbol,
        openSymbols,
        source: "local_operator_state",
      };
    });
  }, []);

  const handleSetSelectedSymbol = useCallback((symbol: string) => {
    setLocalOperatorMarketState((current) => {
      if (current.selectedSymbol === symbol && current.source === "local_operator_state") {
        return current;
      }
      return {
        ...current,
        selectedSymbol: symbol,
        source: "local_operator_state",
      };
    });
  }, []);

  const handleSetWatchSymbols = useCallback((symbols: string[]) => {
    setLocalOperatorMarketState((current) => {
      if (
        current.source === "local_operator_state" &&
        areSymbolListsEqual(current.watchSymbols, symbols)
      ) {
        return current;
      }
      return {
        ...current,
        watchSymbols: symbols,
        source: "local_operator_state",
      };
    });
  }, []);

  return (
    <div
      data-shell-viewport-lock="true"
      style={{
        minHeight: OPERATOR_COCKPIT_LAYOUT.appViewportHeight,
        height: OPERATOR_COCKPIT_LAYOUT.appViewportHeight,
        overflowX: OPERATOR_COCKPIT_LAYOUT.appViewportOverflowX,
        overflowY: OPERATOR_COCKPIT_LAYOUT.appViewportOverflowY,
        background: TERMINAL_THEME.shellBackground,
        color: TERMINAL_THEME.shellText,
        fontFamily: TERMINAL_THEME.fontFamily,
      }}
    >
      <div
        style={{
          maxWidth: OPERATOR_COCKPIT_LAYOUT.appMaxWidth,
          minHeight: "100%",
          height: "100%",
          margin: "0 auto",
          padding: OPERATOR_COCKPIT_LAYOUT.appPadding,
          display: "grid",
          gap: OPERATOR_COCKPIT_LAYOUT.appGap,
          overflow: "hidden",
        }}
      >
        <TopStrip surface={viewModel.topStrip} />

        <div
          style={{
            display: "grid",
            gridTemplateColumns: showRightRail
              ? OPERATOR_COCKPIT_LAYOUT.shellColumns
              : OPERATOR_COCKPIT_LAYOUT.pageShellColumns,
            alignItems: "start",
            gap: OPERATOR_COCKPIT_LAYOUT.appGap,
            minHeight: OPERATOR_COCKPIT_LAYOUT.shellMinHeight,
          }}
        >
          <SidebarNav
            surface={viewModel.sidebar}
            activeKey={activeNavKey}
            onSelect={setActiveNavKey}
          />

          <main
            data-shell-main-viewport="true"
            style={{
              display: "grid",
              gridTemplateRows: useSplitMainRows ? OPERATOR_COCKPIT_LAYOUT.mainRows : "1fr",
              gap: OPERATOR_COCKPIT_LAYOUT.appGap,
              minWidth: 0,
              minHeight: 0,
              overflow: "hidden",
            }}
          >
            <WorkspacePageView
              activePage={activeNavKey}
              viewModel={viewModel}
              marketChartObservation={marketChartObservation}
              onOpenMarket={handleOpenMarket}
              onChartObservationChange={setMarketChartObservation}
              onSetPrimarySymbol={handleSetPrimarySymbol}
              onSetSelectedSymbol={handleSetSelectedSymbol}
              onSetWatchSymbols={handleSetWatchSymbols}
            />
          </main>

          {showRightRail ? (
            <SystemStatusRail
              surface={viewModel.systemStatusRail}
              compactMarket={activeNavKey === "market"}
            />
          ) : null}
        </div>
      </div>
    </div>
  );
}