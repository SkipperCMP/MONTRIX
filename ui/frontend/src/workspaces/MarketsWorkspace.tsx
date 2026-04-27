import { useEffect, useMemo, useRef, useState } from "react";

const marketsScrollbarStyle = `
  .markets-table-scroll::-webkit-scrollbar {
    width: 10px;
  }

  .markets-table-scroll::-webkit-scrollbar-track {
    background: #0c1320;
    border-left: 1px solid #152036;
  }

  .markets-table-scroll::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #22314d 0%, #182338 100%);
    border: 1px solid #2b3b59;
    border-radius: 999px;
  }

  .markets-table-scroll::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(180deg, #2b3d61 0%, #20304c 100%);
  }
`;
import type { MarketRowSurface, MarketsWorkspaceSurface } from "../contracts/shell";
import {
  cardStyle,
  sectionTitleStyle,
  WorkspaceHeaderBlock,
  WorkspaceMetricCard,
  WorkspaceNoteBlock,
  WorkspaceSignalBox,
  WorkspaceValueRow,
} from "../shared/ui-primitives";
import { OPERATOR_COCKPIT_LAYOUT } from "../contracts/layout";
import { TERMINAL_THEME, UNIFIED_WORKSPACE_PAGE_SHELL } from "../contracts/theme";

type FilterDraft = {
  search: string;
  quoteAsset: string;
  onlyTrading: boolean;
  onlyWatchlist: boolean;
  sortKey: string;
  minVolume: string;
  maxSpreadPct: string;
  changeMin: string;
  changeMax: string;
  onlyLiquid: boolean;
};

type SavedFilterRecord = {
  id: string;
  name: string;
  draft: FilterDraft;
};

const SAVED_FILTERS_STORAGE_KEY = "montrix.markets.saved-filters.v1";

function formatNumber(value: number, digits = 2): string {
  return new Intl.NumberFormat("ru-RU", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(value);
}

function formatPercent(value: number): string {
  const sign = value > 0 ? "+" : "";
  return `${sign}${formatNumber(value, 2)}%`;
}

function formatVolume(value: number): string {
  if (value >= 1_000_000_000) {
    return `${formatNumber(value / 1_000_000_000, 2)}B`;
  }
  if (value >= 1_000_000) {
    return `${formatNumber(value / 1_000_000, 2)}M`;
  }
  if (value >= 1_000) {
    return `${formatNumber(value / 1_000, 2)}K`;
  }
  return formatNumber(value, 2);
}

function parseOptionalNumber(value: string): number | null {
  const normalized = value.trim().replace(",", ".");
  if (!normalized) {
    return null;
  }
  const parsed = Number(normalized);
  return Number.isFinite(parsed) ? parsed : null;
}

function areSymbolListsEqual(left: string[], right: string[]): boolean {
  return left.length === right.length && left.every((symbol, index) => symbol === right[index]);
}

function sortRows(rows: MarketRowSurface[], sortKey: string): MarketRowSurface[] {
  const copy = [...rows];

  if (sortKey === "spread_pct_asc") {
    return copy.sort((a, b) => a.spreadPct - b.spreadPct);
  }
  if (sortKey === "price_change_desc") {
    return copy.sort((a, b) => b.priceChangePercent - a.priceChangePercent);
  }
  if (sortKey === "symbol_asc") {
    return copy.sort((a, b) => a.symbol.localeCompare(b.symbol));
  }
  return copy.sort((a, b) => b.quoteVolume - a.quoteVolume);
}

function buildPresetDraft(presetKey: string, currentSortKey: string): FilterDraft {
  if (presetKey === "liquid") {
    return {
      search: "",
      quoteAsset: "USDT",
      onlyTrading: true,
      onlyWatchlist: false,
      sortKey: "quote_volume_desc",
      minVolume: "1000000",
      maxSpreadPct: "",
      changeMin: "",
      changeMax: "",
      onlyLiquid: true,
    };
  }

  if (presetKey === "narrow") {
    return {
      search: "",
      quoteAsset: "USDT",
      onlyTrading: true,
      onlyWatchlist: false,
      sortKey: "spread_pct_asc",
      minVolume: "1000000",
      maxSpreadPct: "0.10",
      changeMin: "",
      changeMax: "",
      onlyLiquid: false,
    };
  }

  if (presetKey === "scalping") {
    return {
      search: "",
      quoteAsset: "USDT",
      onlyTrading: true,
      onlyWatchlist: false,
      sortKey: "quote_volume_desc",
      minVolume: "10000000",
      maxSpreadPct: "0.20",
      changeMin: "-5",
      changeMax: "5",
      onlyLiquid: true,
    };
  }

  if (presetKey === "watchlist") {
    return {
      search: "",
      quoteAsset: "ALL",
      onlyTrading: true,
      onlyWatchlist: true,
      sortKey: "symbol_asc",
      minVolume: "",
      maxSpreadPct: "",
      changeMin: "",
      changeMax: "",
      onlyLiquid: false,
    };
  }

  return {
    search: "",
    quoteAsset: "ALL",
    onlyTrading: true,
    onlyWatchlist: false,
    sortKey: currentSortKey,
    minVolume: "",
    maxSpreadPct: "",
    changeMin: "",
    changeMax: "",
    onlyLiquid: false,
  };
}

export function MarketsWorkspace({
  surface,
  operatorMarketState,
  onOpenMarket,
  onSetPrimarySymbol,
  onSetSelectedSymbol,
  onSetWatchSymbols,
}: {
  surface: MarketsWorkspaceSurface;
  operatorMarketState: {
    primarySymbol: string | null;
    selectedSymbol: string | null;
    watchSymbols: string[];
    openSymbols: string[];
    source: "runtime_default" | "local_operator_state";
  };
  onOpenMarket?: (symbol: string) => void;
  onSetPrimarySymbol?: (symbol: string) => void;
  onSetSelectedSymbol?: (symbol: string) => void;
  onSetWatchSymbols?: (symbols: string[]) => void;
}) {
  const [search, setSearch] = useState("");
  const [quoteAsset, setQuoteAsset] = useState("ALL");
  const [onlyTrading, setOnlyTrading] = useState(true);
  const [onlyWatchlist, setOnlyWatchlist] = useState(false);
  const [sortKey, setSortKey] = useState(surface.sortOptions[0]?.key ?? "quote_volume_desc");
  const [minVolume, setMinVolume] = useState("");
  const [maxSpreadPct, setMaxSpreadPct] = useState("");
  const [changeMin, setChangeMin] = useState("");
  const [changeMax, setChangeMax] = useState("");
  const [onlyLiquid, setOnlyLiquid] = useState(false);
  const [presetKey, setPresetKey] = useState("manual");
  const [savedFilters, setSavedFilters] = useState<SavedFilterRecord[]>([]);
  const [selectedSavedFilterId, setSelectedSavedFilterId] = useState("");
  const [savedFilterName, setSavedFilterName] = useState("");
  const watchlist = operatorMarketState.watchSymbols;
  const primarySymbol = operatorMarketState.primarySymbol;
  const selectedSymbol = operatorMarketState.selectedSymbol;
  const rowRefs = useRef<Record<string, HTMLDivElement | null>>({});
  const tableScrollRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem(SAVED_FILTERS_STORAGE_KEY);
      if (!raw) {
        return;
      }
      const parsed = JSON.parse(raw) as SavedFilterRecord[];
      if (Array.isArray(parsed)) {
        setSavedFilters(parsed);
      }
    } catch {
      return;
    }
  }, []);

  useEffect(() => {
    try {
      window.localStorage.setItem(SAVED_FILTERS_STORAGE_KEY, JSON.stringify(savedFilters));
    } catch {
      return;
    }
  }, [savedFilters]);

  function captureCurrentDraft(): FilterDraft {
    return {
      search,
      quoteAsset,
      onlyTrading,
      onlyWatchlist,
      sortKey,
      minVolume,
      maxSpreadPct,
      changeMin,
      changeMax,
      onlyLiquid,
    };
  }

  function applyDraft(draft: FilterDraft) {
    setSearch(draft.search);
    setQuoteAsset(draft.quoteAsset);
    setOnlyTrading(draft.onlyTrading);
    setOnlyWatchlist(draft.onlyWatchlist);
    setSortKey(draft.sortKey);
    setMinVolume(draft.minVolume);
    setMaxSpreadPct(draft.maxSpreadPct);
    setChangeMin(draft.changeMin);
    setChangeMax(draft.changeMax);
    setOnlyLiquid(draft.onlyLiquid);
  }

  function resetFilters() {
    applyDraft({
      search: "",
      quoteAsset: "ALL",
      onlyTrading: true,
      onlyWatchlist: false,
      sortKey: surface.sortOptions[0]?.key ?? "quote_volume_desc",
      minVolume: "",
      maxSpreadPct: "",
      changeMin: "",
      changeMax: "",
      onlyLiquid: false,
    });
    setPresetKey("manual");
    setSelectedSavedFilterId("");
    setSavedFilterName("");
  }

  function applyPreset(nextPresetKey: string) {
    setPresetKey(nextPresetKey);
    setSelectedSavedFilterId("");
    setSavedFilterName("");
    applyDraft(buildPresetDraft(nextPresetKey, surface.sortOptions[0]?.key ?? "quote_volume_desc"));
  }

  function saveCurrentFilter() {
    const normalizedName = savedFilterName.trim();
    if (!normalizedName) {
      return;
    }

    const nextRecord: SavedFilterRecord = {
      id: `saved-${Date.now().toString(36)}`,
      name: normalizedName,
      draft: captureCurrentDraft(),
    };

    setSavedFilters((current) => [...current, nextRecord]);
    setSelectedSavedFilterId(nextRecord.id);
    setPresetKey("manual");
  }

  function updateCurrentFilter() {
    if (!selectedSavedFilterId) {
      return;
    }

    setSavedFilters((current) =>
      current.map((item) =>
        item.id === selectedSavedFilterId
          ? {
              ...item,
              name: savedFilterName.trim() || item.name,
              draft: captureCurrentDraft(),
            }
          : item,
      ),
    );
    setPresetKey("manual");
  }

  function deleteCurrentFilter() {
    if (!selectedSavedFilterId) {
      return;
    }

    setSavedFilters((current) => current.filter((item) => item.id !== selectedSavedFilterId));
    setSelectedSavedFilterId("");
    setSavedFilterName("");
    setPresetKey("manual");
  }

  function toggleWatch(symbol: string) {
    onSetWatchSymbols?.(
      watchlist.includes(symbol) ? watchlist.filter((item) => item !== symbol) : [...watchlist, symbol],
    );
  }

  function makePrimary(symbol: string) {
    onSetPrimarySymbol?.(symbol);
    onSetSelectedSymbol?.(symbol);
  }

  function scrollSymbolIntoTable(symbol: string, block: "nearest" | "center" = "nearest") {
    const container = tableScrollRef.current;
    const row = rowRefs.current[symbol];
    if (!container || !row) {
      return;
    }

    const rowTop = row.offsetTop;
    const rowBottom = rowTop + row.offsetHeight;
    const viewportTop = container.scrollTop;
    const viewportBottom = viewportTop + container.clientHeight;

    if (block === "center") {
      const centeredTop = Math.max(
        0,
        rowTop - (container.clientHeight - row.offsetHeight) / 2,
      );
      container.scrollTo({ top: centeredTop, behavior: "smooth" });
      return;
    }

    if (rowTop < viewportTop) {
      container.scrollTo({ top: rowTop, behavior: "smooth" });
      return;
    }

    if (rowBottom > viewportBottom) {
      container.scrollTo({
        top: rowBottom - container.clientHeight,
        behavior: "smooth",
      });
    }
  }

  const decoratedRows = useMemo(
    () =>
      surface.rows.map((row) => ({
        ...row,
        isWatch: watchlist.includes(row.symbol),
        isPrimary: row.symbol === (primarySymbol ?? surface.selectedSymbol),
      })),
    [surface.rows, watchlist, primarySymbol, surface.selectedSymbol],
  );

  const minVolumeValue = parseOptionalNumber(minVolume);
  const maxSpreadPctValue = parseOptionalNumber(maxSpreadPct);
  const changeMinValue = parseOptionalNumber(changeMin);
  const changeMaxValue = parseOptionalNumber(changeMax);

  const filteredRows = useMemo(() => {
    const normalizedSearch = search.trim().toUpperCase();

    const filtered = decoratedRows.filter((row) => {
      if (normalizedSearch && !row.symbol.includes(normalizedSearch)) {
        return false;
      }
      if (quoteAsset !== "ALL" && row.quoteAsset !== quoteAsset) {
        return false;
      }
      if (onlyTrading && !row.isTrading) {
        return false;
      }
      if (onlyWatchlist && !row.isWatch) {
        return false;
      }
      if (onlyLiquid && !row.isLiquid) {
        return false;
      }
      if (minVolumeValue !== null && row.quoteVolume < minVolumeValue) {
        return false;
      }
      if (maxSpreadPctValue !== null && row.spreadPct > maxSpreadPctValue) {
        return false;
      }
      if (changeMinValue !== null && row.priceChangePercent < changeMinValue) {
        return false;
      }
      if (changeMaxValue !== null && row.priceChangePercent > changeMaxValue) {
        return false;
      }
      return true;
    });

    return sortRows(filtered, sortKey);
  }, [
    decoratedRows,
    search,
    quoteAsset,
    onlyTrading,
    onlyWatchlist,
    onlyLiquid,
    sortKey,
    minVolumeValue,
    maxSpreadPctValue,
    changeMinValue,
    changeMaxValue,
  ]);

  useEffect(() => {
    if (!onSetSelectedSymbol) {
      return;
    }

    if (!filteredRows.length) {
      return;
    }

    if (!selectedSymbol || !filteredRows.some((row) => row.symbol === selectedSymbol)) {
      const fallbackSelectedSymbol = primarySymbol ?? surface.selectedSymbol ?? filteredRows[0]?.symbol ?? null;
      if (fallbackSelectedSymbol && fallbackSelectedSymbol !== selectedSymbol) {
        onSetSelectedSymbol(fallbackSelectedSymbol);
      }
    }
  }, [filteredRows, selectedSymbol, primarySymbol, surface.selectedSymbol, onSetSelectedSymbol]);

  const selectedRow =
    filteredRows.find((row) => row.symbol === selectedSymbol) ??
    decoratedRows.find((row) => row.symbol === selectedSymbol) ??
    decoratedRows.find((row) => row.isPrimary) ??
    filteredRows[0] ??
    null;

  const totalCount = decoratedRows.length;
  const visibleCount = filteredRows.length;
  const liquidCount = decoratedRows.filter((row) => row.isLiquid).length;
  const watchCount = decoratedRows.filter((row) => row.isWatch).length;

  const emptyStateTitle =
    onlyWatchlist && !filteredRows.length ? "Watchlist пока пуст" : surface.emptyStateTitle;
  const emptyStateDetail =
    onlyWatchlist && !filteredRows.length
      ? "Добавь рынки в watchlist из таблицы или карточки справа."
      : surface.emptyStateDetail;

  if (surface.runtimeStatus !== "ready" && !surface.rows.length) {
    return (
      <section
        style={{
          ...cardStyle(),
          padding: TERMINAL_THEME.panelPadding,
          display: "grid",
          gridTemplateRows: "auto minmax(0, 1fr)",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
          minHeight: 0,
          height: "100%",
        }}
      >
        <div style={{ display: "grid", gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap }}>
          <WorkspaceHeaderBlock
            eyebrow="Рынки / Браузер"
            heading="Read-only браузер рынков без скрытых торговых полномочий."
            lead={surface.runtimeSourceLabel}
            note="Последнее обновление: недоступно"
          />

          <div style={{ display: "grid", gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap }}>
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "minmax(160px, 1.5fr) 130px auto auto 150px 160px auto",
                gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
                alignItems: "center",
                minHeight: 34,
              }}
            >
              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0c1320",
                  color: "#6f7b8f",
                  padding: "0 10px",
                  display: "flex",
                  alignItems: "center",
                }}
              >
                Поиск по символу
              </div>

              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0c1320",
                  color: "#cfd5df",
                  padding: "0 10px",
                  display: "flex",
                  alignItems: "center",
                }}
              >
                Все котируемые
              </div>

              <label
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  fontSize: 12,
                  color: "#6f7b8f",
                }}
              >
                <input type="checkbox" checked disabled />
                Только торговые
              </label>

              <label
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  fontSize: 12,
                  color: "#6f7b8f",
                }}
              >
                <input type="checkbox" disabled />
                Только список наблюдения
              </label>

              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0c1320",
                  color: "#cfd5df",
                  padding: "0 10px",
                  display: "flex",
                  alignItems: "center",
                }}
              >
                Объём 24ч
              </div>

              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0c1320",
                  color: "#cfd5df",
                  padding: "0 10px",
                  display: "flex",
                  alignItems: "center",
                }}
              >
                Ручной режим
              </div>

              <div
                style={{
                  justifySelf: "end",
                  fontSize: 11,
                  color: "#ffc857",
                }}
              >
                ДАННЫЕ НЕДОСТУПНЫ
              </div>
            </div>

            <div
              style={{
                display: "grid",
                gridTemplateColumns: "200px minmax(180px, 1fr) auto auto auto auto",
                gap: 8,
                alignItems: "center",
                minHeight: 34,
              }}
            >
              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0c1320",
                  color: "#cfd5df",
                  padding: "0 10px",
                  display: "flex",
                  alignItems: "center",
                }}
              >
                Сохранённые фильтры
              </div>

              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0c1320",
                  color: "#6f7b8f",
                  padding: "0 10px",
                  display: "flex",
                  alignItems: "center",
                }}
              >
                Имя фильтра
              </div>

              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0f1727",
                  color: "#6f7b8f",
                  fontWeight: 600,
                  padding: "0 12px",
                  display: "flex",
                  alignItems: "center",
                }}
              >
                Сохранить фильтр
              </div>

              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0f1727",
                  color: "#6f7b8f",
                  fontWeight: 600,
                  padding: "0 12px",
                  display: "flex",
                  alignItems: "center",
                }}
              >
                Обновить
              </div>

              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #4d2430",
                  background: "#231019",
                  color: "#8e6670",
                  fontWeight: 600,
                  padding: "0 12px",
                  display: "flex",
                  alignItems: "center",
                }}
              >
                Удалить фильтр
              </div>

              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #5a3a08",
                  background: "#24170b",
                  color: "#9e7b30",
                  fontWeight: 700,
                  padding: "0 12px",
                  display: "flex",
                  alignItems: "center",
                }}
              >
                Сбросить
              </div>
            </div>
          </div>
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "215px minmax(0, 1fr) 280px",
            gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
            minHeight: 0,
            height: "100%",
          }}
        >
          <aside
            style={{
              borderRadius: 10,
              border: "1px solid #1d2a43",
              background: "#0c1320",
              padding: 6,
              display: "grid",
              gap: 6,
              alignContent: "start",
              minHeight: 0,
            }}
          >
            <p style={sectionTitleStyle()}>Скринер / Сводка</p>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
              <WorkspaceMetricCard label="Всего рынков" value="—" tone="neutral" />
              <WorkspaceMetricCard label="После фильтра" value="—" tone="neutral" />
              <WorkspaceMetricCard label="Ликвидные" value="—" tone="good" />
              <WorkspaceMetricCard label="В списке наблюдения" value="—" tone="warn" />
            </div>

            <WorkspaceMetricCard label="Котируемый актив" value="—" tone="neutral" />

            <div style={{ display: "grid", gap: 6 }}>
              <div
                style={{
                  height: 30,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#09111c",
                }}
              />
              <div
                style={{
                  height: 30,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#09111c",
                }}
              />
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
                <div
                  style={{
                    height: 30,
                    borderRadius: 8,
                    border: "1px solid #1d2a43",
                    background: "#09111c",
                  }}
                />
                <div
                  style={{
                    height: 30,
                    borderRadius: 8,
                    border: "1px solid #1d2a43",
                    background: "#09111c",
                  }}
                />
              </div>

              <label
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  minHeight: 30,
                  fontSize: 12,
                  color: "#6f7b8f",
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#09111c",
                  padding: "0 10px",
                }}
              >
                <input type="checkbox" disabled />
                Только ликвидные
              </label>
            </div>

            <WorkspaceSignalBox
              title="Источник таблицы"
              value="runtime-поток пока недоступен."
              detail="Геометрия браузерного каркаса удерживается заранее, чтобы живые данные не меняли раскладку вкладки `Рынки`."
              tone="warn"
            />
          </aside>

          <section
            style={{
              borderRadius: 10,
              border: "1px solid #1d2a43",
              background: "#0c1320",
              overflow: "hidden",
              minWidth: 0,
              minHeight: 0,
              height: "100%",
              display: "grid",
              gridTemplateRows: "auto minmax(0, 1fr)",
            }}
          >
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1.15fr 0.85fr 0.75fr 0.95fr 0.85fr 0.85fr 0.75fr 0.75fr 0.6fr",
                gap: 8,
                padding: "8px 10px",
                borderBottom: "1px solid #1d2a43",
                background: "#10192a",
                fontSize: 10,
                color: "#8d96a7",
                textTransform: "uppercase",
                letterSpacing: 0.4,
              }}
            >
              <div>Символ</div>
              <div>Цена</div>
              <div>24ч %</div>
              <div>24ч объём</div>
              <div>Bid</div>
              <div>Ask</div>
              <div>Spread</div>
              <div>Статус</div>
              <div>Watch</div>
            </div>

            <div
              style={{
                minHeight: 0,
                display: "grid",
                alignContent: "start",
                padding: 16,
                gap: 6,
              }}
            >
              <div style={{ fontSize: 14, fontWeight: 700 }}>{surface.degradedTitle}</div>
              <div style={{ fontSize: 12, color: "#a8b0be", lineHeight: 1.45 }}>
                Read-only браузер ожидает честные runtime-поверхности Binance. Пока backend ещё не
                отдал рыночные данные, вкладка удерживает ту же геометрию каркаса, что и в живом состоянии.
              </div>
            </div>
          </section>

          <aside
            style={{
              borderRadius: 10,
              border: "1px solid #1d2a43",
              background: "#0c1320",
              padding: 6,
              display: "grid",
              gap: 6,
              alignContent: "start",
              minHeight: 0,
            }}
          >
            <p style={sectionTitleStyle()}>Выбранный инструмент / Сводка</p>

            <div style={{ display: "grid", gap: 2 }}>
              <div style={{ fontSize: 16, fontWeight: 800, color: "#8d96a7" }}>—</div>
              <div style={{ fontSize: 11, color: "#6f7b8f" }}>данные инструмента недоступны</div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6, fontSize: 12, color: "#8d96a7" }}>
              <div>Последняя цена: <b>—</b></div>
              <div>Спред: <b>—</b></div>
              <div>Лучшая покупка / продажа: <b>—</b></div>
              <div>24ч объём: <b>—</b></div>
              <div>Статус: <b>—</b></div>
              <div>Обновлено: <b>—</b></div>
              <div>Список наблюдения: <b>—</b></div>
              <div>Основной инструмент: <b>—</b></div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0f1727",
                  color: "#6f7b8f",
                  fontWeight: 700,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                Добавить в список наблюдения
              </div>

              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0f1727",
                  color: "#6f7b8f",
                  fontWeight: 700,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                Основной инструмент
              </div>
            </div>

            <div style={{ display: "grid", gap: 6 }}>
              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#0f1727",
                  color: "#6f7b8f",
                  fontWeight: 600,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                Показать выбранный в таблице
              </div>

              <div
                style={{
                  height: 34,
                  borderRadius: 8,
                  border: "1px solid #2a4c89",
                  background: "#162746",
                  color: "#8fa9dc",
                  fontWeight: 700,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                Открыть в Рынок
              </div>
            </div>
          </aside>
        </div>
      </section>
    );
  }

  return (
    <section
      style={{
        ...cardStyle(),
        padding: TERMINAL_THEME.panelPadding,
        display: "grid",
        gridTemplateRows: "auto minmax(0, 1fr)",
        gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
        minWidth: 0,
        minHeight: 0,
        height: "100%",
      }}
    >
      <style>{marketsScrollbarStyle}</style>
      <div style={{ display: "grid", gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap }}>
        <WorkspaceHeaderBlock
          eyebrow={surface.title}
          heading={surface.subtitle}
          lead={surface.runtimeSourceLabel}
          note={`Последнее обновление: ${surface.lastUpdatedLabel.replace(/^Последнее обновление:\s*/u, "")}`}
        />

        <div style={{ display: "grid", gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap }}>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "minmax(160px, 1.5fr) 130px auto auto 150px 160px auto",
              gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
              alignItems: "center",
              minHeight: 34,
            }}
          >
            <input
              value={search}
              onChange={(event) => {
                setSearch(event.target.value);
                setPresetKey("manual");
                setSelectedSavedFilterId("");
              }}
              placeholder={surface.searchPlaceholder}
              style={{
                height: 34,
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#0c1320",
                color: "#e8edf5",
                padding: "0 10px",
                outline: "none",
              }}
            />

            <select
              value={quoteAsset}
              onChange={(event) => {
                setQuoteAsset(event.target.value);
                setPresetKey("manual");
                setSelectedSavedFilterId("");
              }}
              style={{
                height: 34,
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#0c1320",
                color: "#e8edf5",
                padding: "0 10px",
              }}
            >
              {surface.quoteOptions.map((option) => (
                <option key={option} value={option}>
                  {option === "ALL" ? "Все котируемые" : option}
                </option>
              ))}
            </select>

            <label
              style={{
                display: "flex",
                alignItems: "center",
                gap: 8,
                fontSize: 12,
                color: "#cfd5df",
              }}
            >
              <input
                type="checkbox"
                checked={onlyTrading}
                onChange={(event) => {
                  setOnlyTrading(event.target.checked);
                  setPresetKey("manual");
                  setSelectedSavedFilterId("");
                }}
              />
              Только торговые
            </label>

            <label
              style={{
                display: "flex",
                alignItems: "center",
                gap: 8,
                fontSize: 12,
                color: "#cfd5df",
              }}
            >
              <input
                type="checkbox"
                checked={onlyWatchlist}
                onChange={(event) => {
                  setOnlyWatchlist(event.target.checked);
                  setPresetKey("manual");
                  setSelectedSavedFilterId("");
                }}
              />
              Только список наблюдения
            </label>

            <select
              value={sortKey}
              onChange={(event) => {
                setSortKey(event.target.value);
                setPresetKey("manual");
                setSelectedSavedFilterId("");
              }}
              style={{
                height: 34,
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#0c1320",
                color: "#e8edf5",
                padding: "0 10px",
              }}
            >
              {surface.sortOptions.map((option) => (
                <option key={option.key} value={option.key}>
                  {option.label}
                </option>
              ))}
            </select>

            <select
              value={presetKey}
              onChange={(event) => applyPreset(event.target.value)}
              style={{
                height: 34,
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#0c1320",
                color: "#e8edf5",
                padding: "0 10px",
              }}
            >
              <option value="manual">Ручной режим</option>
              <option value="liquid">Ликвидные</option>
              <option value="narrow">Узкий спред</option>
              <option value="scalping">Скальпинг</option>
              <option value="watchlist">Список наблюдения</option>
            </select>

            <div
              style={{
                justifySelf: "end",
                fontSize: 11,
                color:
                  surface.runtimeStatus === "ready"
                    ? "#63f29c"
                    : surface.runtimeStatus === "offline"
                      ? "#ff728d"
                      : "#ffc857",
              }}
            >
              {surface.runtimeStatus === "ready"
                ? "ТОЛЬКО ЧТЕНИЕ"
                : surface.runtimeStatus === "offline"
                  ? "OFFLINE"
                  : "ДЕГРАДАЦИЯ"}
            </div>
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "200px minmax(180px, 1fr) auto auto auto auto",
              gap: 8,
              alignItems: "center",
              minHeight: 34,
            }}
          >
            <select
              value={selectedSavedFilterId}
              onChange={(event) => {
                const nextId = event.target.value;
                setSelectedSavedFilterId(nextId);

                const selected = savedFilters.find((item) => item.id === nextId);
                if (!selected) {
                  setSavedFilterName("");
                  return;
                }

                setSavedFilterName(selected.name);
                setPresetKey("manual");
                applyDraft(selected.draft);
              }}
              style={{
                height: 34,
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#0c1320",
                color: "#e8edf5",
                padding: "0 10px",
              }}
            >
              <option value="">Сохранённые фильтры</option>
              {savedFilters.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name}
                </option>
              ))}
            </select>

            <input
              value={savedFilterName}
              onChange={(event) => setSavedFilterName(event.target.value)}
              placeholder="Имя фильтра"
              style={{
                height: 34,
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#0c1320",
                color: "#e8edf5",
                padding: "0 10px",
                outline: "none",
              }}
            />

            <button
              onClick={saveCurrentFilter}
              style={{
                height: 34,
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#0f1727",
                color: "#ffffff",
                fontWeight: 600,
                cursor: "pointer",
                padding: "0 12px",
              }}
            >
              Сохранить фильтр
            </button>

            <button
              onClick={updateCurrentFilter}
              style={{
                height: 34,
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#0f1727",
                color: "#ffffff",
                fontWeight: 600,
                cursor: "pointer",
                padding: "0 12px",
              }}
            >
              Обновить
            </button>

            <button
              onClick={deleteCurrentFilter}
              style={{
                height: 34,
                borderRadius: 8,
                border: "1px solid #4d2430",
                background: "#231019",
                color: "#ffb7c4",
                fontWeight: 600,
                cursor: "pointer",
                padding: "0 12px",
              }}
            >
              Удалить фильтр
            </button>

            <button
              onClick={resetFilters}
              style={{
                height: 34,
                borderRadius: 8,
                border: "1px solid #5a3a08",
                background: "#24170b",
                color: "#ffc857",
                fontWeight: 700,
                cursor: "pointer",
                padding: "0 12px",
              }}
            >
              Сбросить
            </button>
          </div>
        </div>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "215px minmax(0, 1fr) 280px",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minHeight: 0,
          height: "100%",
          alignItems: "stretch",
        }}
      >
        <aside
          style={{
            borderRadius: TERMINAL_THEME.radiusPanel,
            border: `1px solid ${TERMINAL_THEME.shellBorder}`,
            background: TERMINAL_THEME.shellPanelBackground,
            padding: TERMINAL_THEME.compactPanelPadding,
            display: "grid",
            gap: TERMINAL_THEME.compactGap,
            alignContent: "start",
            minHeight: 0,
            overflow: "hidden",
          }}
        >
          <p style={sectionTitleStyle()}>Скринер / Сводка</p>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
            <WorkspaceMetricCard label="Всего рынков" value={String(totalCount)} tone="neutral" />
            <WorkspaceMetricCard label="После фильтра" value={String(visibleCount)} tone="neutral" />
            <WorkspaceMetricCard label="Ликвидные" value={String(liquidCount)} tone="good" />
            <WorkspaceMetricCard label="В списке наблюдения" value={String(watchCount)} tone="warn" />
          </div>

          <WorkspaceMetricCard
            label="Котируемый актив"
            value={quoteAsset === "ALL" ? "Все" : quoteAsset}
            tone="neutral"
          />

          <div style={{ display: "grid", gap: 6 }}>
            <input
              value={minVolume}
              onChange={(event) => {
                setMinVolume(event.target.value);
                setPresetKey("manual");
                setSelectedSavedFilterId("");
              }}
              placeholder="Мин. 24ч объём"
              style={{
                height: 30,
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#09111c",
                color: "#e8edf5",
                padding: "0 10px",
                outline: "none",
                minWidth: 0,
              }}
            />

            <input
              value={maxSpreadPct}
              onChange={(event) => {
                setMaxSpreadPct(event.target.value);
                setPresetKey("manual");
                setSelectedSavedFilterId("");
              }}
              placeholder="Макс. spread %"
              style={{
                height: 30,
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#09111c",
                color: "#e8edf5",
                padding: "0 10px",
                outline: "none",
                minWidth: 0,
              }}
            />

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
              <input
                value={changeMin}
                onChange={(event) => {
                  setChangeMin(event.target.value);
                  setPresetKey("manual");
                  setSelectedSavedFilterId("");
                }}
                placeholder="24ч % от"
                style={{
                  height: 30,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#09111c",
                  color: "#e8edf5",
                  padding: "0 10px",
                  outline: "none",
                  minWidth: 0,
                }}
              />

              <input
                value={changeMax}
                onChange={(event) => {
                  setChangeMax(event.target.value);
                  setPresetKey("manual");
                  setSelectedSavedFilterId("");
                }}
                placeholder="24ч % до"
                style={{
                  height: 30,
                  borderRadius: 8,
                  border: "1px solid #1d2a43",
                  background: "#09111c",
                  color: "#e8edf5",
                  padding: "0 10px",
                  outline: "none",
                  minWidth: 0,
                }}
              />
            </div>

            <label
              style={{
                display: "flex",
                alignItems: "center",
                gap: 8,
                minHeight: 30,
                fontSize: 12,
                color: "#cfd5df",
                borderRadius: 8,
                border: "1px solid #1d2a43",
                background: "#09111c",
                padding: "0 10px",
              }}
            >
              <input
                type="checkbox"
                checked={onlyLiquid}
                onChange={(event) => {
                  setOnlyLiquid(event.target.checked);
                  setPresetKey("manual");
                  setSelectedSavedFilterId("");
                }}
              />
              Только ликвидные
            </label>
          </div>

          <WorkspaceSignalBox
            title="Источник таблицы"
            value={surface.runtimeSourceLabel}
            detail={`Каноническое рыночное состояние оператора: ${operatorMarketState.source}. Основной инструмент, выбранный инструмент и список наблюдения работают как единое операторское состояние каркаса.`}
            tone="good"
          />

          <WorkspaceNoteBlock
            eyebrow="Рынки / Контекст экрана"
            tone="neutral"
            text="Вкладка «Рынки» сохраняет допустимый локальный вертикальный скролл только внутри большой таблицы, а viewport acceptance guard удерживает baseline 1535 × 735 без нормализации page-scroll как штатного режима shell."
          />
        </aside>

        <section
          data-markets-viewport-budget="true"
          style={{
            borderRadius: 10,
            border: "1px solid #1d2a43",
            background: "#0c1320",
            overflow: "hidden",
            minWidth: 0,
            minHeight: 0,
            height: `calc(${OPERATOR_COCKPIT_LAYOUT.appViewportHeight} - ${OPERATOR_COCKPIT_LAYOUT.marketsTableViewportOffset}px)`,
            maxHeight: `calc(${OPERATOR_COCKPIT_LAYOUT.appViewportHeight} - ${OPERATOR_COCKPIT_LAYOUT.marketsTableViewportOffset}px)`,
            alignSelf: "stretch",
            display: "grid",
            gridTemplateRows: "auto minmax(0, 1fr)",
          }}
        >
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1.15fr 0.85fr 0.75fr 0.95fr 0.85fr 0.85fr 0.75fr 0.75fr 0.6fr",
              gap: 8,
              padding: "8px 10px",
              borderBottom: "1px solid #1d2a43",
              background: "#10192a",
              fontSize: 10,
              color: "#8d96a7",
              textTransform: "uppercase",
              letterSpacing: 0.4,
              position: "sticky",
              top: 0,
              zIndex: 1,
            }}
          >
            <div>Символ</div>
            <div>Цена</div>
            <div>24ч %</div>
            <div>24ч объём</div>
            <div>Bid</div>
            <div>Ask</div>
            <div>Spread</div>
            <div>Статус</div>
            <div>Watch</div>
          </div>

          <div
            ref={tableScrollRef}
            className="markets-table-scroll"
            data-markets-table-scroll="true"
            style={{
              overflowY: "auto",
              overflowX: "hidden",
              minHeight: 0,
              height: "100%",
              scrollbarWidth: "thin",
              scrollbarColor: "#24324f #0c1320",
            }}
          >
            {!filteredRows.length ? (
              <div
                style={{
                  padding: 16,
                  display: "grid",
                  gap: 6,
                }}
              >
                <div style={{ fontSize: 14, fontWeight: 700 }}>{emptyStateTitle}</div>
                <div style={{ fontSize: 12, color: "#a8b0be" }}>{emptyStateDetail}</div>
              </div>
            ) : (
              filteredRows.map((row) => {
                const isSelected = row.symbol === selectedRow?.symbol;
                const changeTone =
                  row.priceChangePercent > 0
                    ? "#63f29c"
                    : row.priceChangePercent < 0
                      ? "#ff728d"
                      : "#d6d9df";

                return (
                  <div
                    key={row.symbol}
                    ref={(element) => {
                      rowRefs.current[row.symbol] = element;
                    }}
                    onClick={() => {
                      onSetSelectedSymbol?.(row.symbol);
                    }}
                    onDoubleClick={() => onOpenMarket?.(row.symbol)}
                    style={{
                      display: "grid",
                      gridTemplateColumns:
                        "1.15fr 0.85fr 0.75fr 0.95fr 0.85fr 0.85fr 0.75fr 0.75fr 0.6fr",
                      gap: 8,
                      padding: "8px 10px",
                      borderBottom: "1px solid #152036",
                      background: isSelected ? "#13203a" : "#0c1320",
                      color: "#e8edf5",
                      fontSize: 12,
                      cursor: "pointer",
                      alignItems: "center",
                    }}
                  >
                    <div>
                      <div style={{ fontWeight: 700 }}>
                        {row.symbol}{" "}
                        {row.isPrimary ? (
                          <span style={{ fontSize: 10, color: "#ffc857" }}>PRIMARY</span>
                        ) : null}
                      </div>
                      <div style={{ fontSize: 10, color: "#8d96a7" }}>
                        {row.baseAsset}/{row.quoteAsset}
                      </div>
                    </div>
                    <div>{formatNumber(row.lastPrice, row.lastPrice < 1 ? 4 : 2)}</div>
                    <div style={{ color: changeTone }}>{formatPercent(row.priceChangePercent)}</div>
                    <div>{formatVolume(row.quoteVolume)}</div>
                    <div>{formatNumber(row.bidPrice, row.bidPrice < 1 ? 4 : 2)}</div>
                    <div>{formatNumber(row.askPrice, row.askPrice < 1 ? 4 : 2)}</div>
                    <div>{formatPercent(row.spreadPct)}</div>
                    <div style={{ color: row.isTrading ? "#63f29c" : "#ffc857" }}>{row.status}</div>
                    <div>
                      <button
                        onClick={(event) => {
                          event.stopPropagation();
                          toggleWatch(row.symbol);
                        }}
                        style={{
                          minWidth: 48,
                          height: 26,
                          borderRadius: 7,
                          border: row.isWatch ? "1px solid #2b6b4b" : "1px solid #1d2a43",
                          background: row.isWatch ? "#123222" : "#0f1727",
                          color: row.isWatch ? "#63f29c" : "#cfd5df",
                          fontSize: 11,
                          fontWeight: 700,
                          cursor: "pointer",
                        }}
                      >
                        {row.isWatch ? "ВКЛ" : "ВЫКЛ"}
                      </button>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </section>

        <aside
          style={{
            borderRadius: TERMINAL_THEME.radiusPanel,
            border: `1px solid ${TERMINAL_THEME.shellBorder}`,
            background: TERMINAL_THEME.shellPanelBackground,
            padding: TERMINAL_THEME.compactPanelPadding,
            display: "grid",
            gap: TERMINAL_THEME.compactGap,
            alignContent: "start",
            minHeight: 0,
            overflow: "hidden",
          }}
        >
          <p style={sectionTitleStyle()}>Выбранный инструмент / Сводка</p>

          {selectedRow ? (
            <>
              <div style={{ display: "grid", gap: 1, minWidth: 0 }}>
                <div style={{ fontSize: 15, fontWeight: 800, minWidth: 0 }}>{selectedRow.symbol}</div>
                <div style={{ fontSize: 11, color: "#8d96a7", minWidth: 0 }}>
                  {selectedRow.baseAsset}/{selectedRow.quoteAsset}
                </div>
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "minmax(0, 1fr)", gap: 5, minWidth: 0 }}>
                <WorkspaceValueRow
                  label="Последняя цена"
                  value={formatNumber(selectedRow.lastPrice, selectedRow.lastPrice < 1 ? 4 : 2)}
                  tone="neutral"
                />
                <WorkspaceValueRow
                  label="Лучшая покупка / продажа"
                  value={`${formatNumber(selectedRow.bidPrice, selectedRow.bidPrice < 1 ? 4 : 2)} / ${formatNumber(selectedRow.askPrice, selectedRow.askPrice < 1 ? 4 : 2)}`}
                  tone="neutral"
                />
                <WorkspaceValueRow
                  label="Спред"
                  value={formatPercent(selectedRow.spreadPct)}
                  tone={selectedRow.spreadPct > 0.2 ? "warn" : "good"}
                />
                <WorkspaceValueRow
                  label="24ч объём"
                  value={formatVolume(selectedRow.quoteVolume)}
                  tone="neutral"
                />
                <WorkspaceValueRow
                  label="Статус"
                  value={selectedRow.status}
                  tone={selectedRow.isTrading ? "good" : "warn"}
                />
                <WorkspaceValueRow
                  label="Обновлено"
                  value={selectedRow.updatedAt}
                  tone="neutral"
                />
                <WorkspaceValueRow
                  label="Список наблюдения"
                  value={selectedRow.isWatch ? "ВКЛ" : "ВЫКЛ"}
                  tone={selectedRow.isWatch ? "good" : "neutral"}
                />
                <WorkspaceValueRow
                  label="Основной инструмент"
                  value={selectedRow.isPrimary ? "ДА" : "НЕТ"}
                  tone={selectedRow.isPrimary ? "warn" : "neutral"}
                />
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "minmax(0, 1fr)", gap: 5, minWidth: 0 }}>
                <button
                  onClick={() => toggleWatch(selectedRow.symbol)}
                  style={{
                    height: 32,
                    borderRadius: 8,
                    border: selectedRow.isWatch ? "1px solid #2b6b4b" : "1px solid #1d2a43",
                    background: selectedRow.isWatch ? "#123222" : "#0f1727",
                    color: selectedRow.isWatch ? "#63f29c" : "#ffffff",
                    fontWeight: 700,
                    fontSize: 12,
                    lineHeight: 1.1,
                    cursor: "pointer",
                    padding: "0 8px",
                  }}
                >
                  {selectedRow.isWatch ? "Убрать из списка" : "Добавить в список"}
                </button>

                <button
                  onClick={() => makePrimary(selectedRow.symbol)}
                  style={{
                    height: 32,
                    borderRadius: 8,
                    border: selectedRow.isPrimary ? "1px solid #5a3a08" : "1px solid #1d2a43",
                    background: selectedRow.isPrimary ? "#24170b" : "#0f1727",
                    color: selectedRow.isPrimary ? "#ffc857" : "#ffffff",
                    fontWeight: 700,
                    fontSize: 12,
                    lineHeight: 1.1,
                    cursor: "pointer",
                    padding: "0 8px",
                  }}
                >
                  {selectedRow.isPrimary ? "Основной инструмент" : "Сделать основным"}
                </button>

                <button
                  onClick={() => {
                    scrollSymbolIntoTable(selectedRow.symbol, "center");
                  }}
                  style={{
                    height: 32,
                    borderRadius: 8,
                    border: "1px solid #1d2a43",
                    background: "#0f1727",
                    color: "#ffffff",
                    fontWeight: 600,
                    fontSize: 12,
                    cursor: "pointer",
                    padding: "0 8px",
                  }}
                >
                  Показать выбранный в таблице
                </button>

                <button
                  onClick={() => onOpenMarket?.(selectedRow.symbol)}
                  style={{
                    height: 32,
                    borderRadius: 8,
                    border: "1px solid #2a4c89",
                    background:
                      "linear-gradient(180deg, rgba(46,86,164,1) 0%, rgba(31,64,126,1) 100%)",
                    color: "#ffffff",
                    fontWeight: 700,
                    fontSize: 12,
                    cursor: "pointer",
                    padding: "0 8px",
                  }}
                >
                  Открыть в Рынок
                </button>
              </div>
            </>
          ) : (
            <div style={{ fontSize: 12, color: "#a8b0be" }}>Инструмент не выбран.</div>
          )}
        </aside>
      </div>
    </section>
  );
}