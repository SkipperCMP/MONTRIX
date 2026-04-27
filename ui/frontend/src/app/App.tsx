import { useCallback, useEffect, useMemo, useState } from "react";
import { OPERATOR_COCKPIT_LAYOUT } from "../contracts/layout";
import type { MarketRowSurface, OperatorMarketStateSurface } from "../contracts/shell";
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

function uniqueSymbols(symbols: string[]): string[] {
  return Array.from(new Set(symbols.filter(Boolean)));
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

function loadStoredOperatorMarketState(
  bootstrapState: OperatorMarketStateSurface,
): OperatorMarketStateSurface {
  const storedWatchSymbols = readStoredWatchSymbols();
  const storedPrimarySymbol = readStoredPrimarySymbol();

  if (!storedWatchSymbols.length && !storedPrimarySymbol) {
    return bootstrapState;
  }

  return {
    primarySymbol: storedPrimarySymbol ?? bootstrapState.primarySymbol,
    selectedSymbol: storedPrimarySymbol ?? bootstrapState.selectedSymbol ?? bootstrapState.primarySymbol,
    watchSymbols: storedWatchSymbols,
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

  if (localState.source !== "local_operator_state") {
    return {
      primarySymbol: runtimePrimarySymbol,
      selectedSymbol: runtimeFocusedSymbol,
      watchSymbols: [],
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

  return {
    primarySymbol: localPrimarySymbol,
    selectedSymbol: localSelectedSymbol,
    watchSymbols: normalizeWatchSymbols(localState.watchSymbols, availableSymbols),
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
  const [activeNavKey, setActiveNavKey] = useState(viewModel.sidebar.items[0]?.key ?? "market");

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
      if (current.selectedSymbol === symbol && current.source === "local_operator_state") {
        return current;
      }
      return {
        ...current,
        selectedSymbol: symbol,
        source: "local_operator_state",
      };
    });
    setActiveNavKey("market");
  }, []);

  const handleSetPrimarySymbol = useCallback((symbol: string) => {
    setLocalOperatorMarketState((current) => {
      if (
        current.primarySymbol === symbol &&
        current.selectedSymbol === symbol &&
        current.source === "local_operator_state"
      ) {
        return current;
      }
      return {
        ...current,
        primarySymbol: symbol,
        selectedSymbol: symbol,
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
              onOpenMarket={handleOpenMarket}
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