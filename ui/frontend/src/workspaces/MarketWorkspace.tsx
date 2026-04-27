import { useEffect, useMemo, useState } from "react";
import type { MarketCandleSurface, MarketChartObservationSurface, MarketWorkspaceSurface, Tone } from "../contracts/shell";
import {
  cardStyle,
  chartGridStyle,
  entryLineStyle,
  timeframeButtonStyle,
  WorkspaceHeaderBlock,
  WorkspaceMetricCard,
  WorkspaceNoteBlock,
} from "../shared/ui-primitives";
import { TERMINAL_THEME, UNIFIED_WORKSPACE_PAGE_SHELL } from "../contracts/theme";

type CandlePayload = {
  status: "ready" | "loading" | "degraded" | "empty" | "disabled";
  symbol: string;
  interval: string;
  updated_at: string;
  candles: Array<{
    open_time_ms: number;
    close_time_ms: number;
    open_price: number;
    high_price: number;
    low_price: number;
    close_price: number;
    volume: number;
    is_closed: boolean;
  }>;
  candle_count: number;
  blockers: string[];
  warnings: string[];
  authority: "none";
  execution_authority: "none";
  recommendation: null;
  action_preview: null;
  order_submit: null;
  ui_command_path: null;
};

function normalizeCandles(payload: CandlePayload): MarketCandleSurface[] {
  return payload.candles.map((candle) => ({
    openTimeMs: candle.open_time_ms,
    closeTimeMs: candle.close_time_ms,
    open: candle.open_price,
    high: candle.high_price,
    low: candle.low_price,
    close: candle.close_price,
    volume: candle.volume,
    isClosed: candle.is_closed,
  }));
}

function formatChartValue(value: number): string {
  return new Intl.NumberFormat("ru-RU", {
    minimumFractionDigits: value < 10 ? 4 : 2,
    maximumFractionDigits: value < 10 ? 4 : 2,
  }).format(value);
}

function candleTone(candle: MarketCandleSurface): "up" | "down" {
  return candle.close >= candle.open ? "up" : "down";
}

function chartObservationStatusLabel(status: CandlePayload["status"]): string {
  const labels: Record<CandlePayload["status"], string> = {
    ready: "ГРАФИК ГОТОВ",
    loading: "ЗАГРУЗКА",
    degraded: "ГРАФИК DEGRADED",
    empty: "НЕТ СВЕЧЕЙ",
    disabled: "ГРАФИК ВЫКЛЮЧЕН",
  };
  return labels[status];
}

function chartObservationStatusTone(status: CandlePayload["status"]): Tone {
  if (status === "ready") {
    return "good";
  }
  if (status === "loading") {
    return "neutral";
  }
  return "warn";
}

function buildMarketChartObservation({
  symbol,
  timeframe,
  status,
  candles,
  detail,
  updatedAt,
  blockers = [],
  warnings = [],
}: {
  symbol: string;
  timeframe: string;
  status: CandlePayload["status"];
  candles: MarketCandleSurface[];
  detail: string;
  updatedAt?: string;
  blockers?: string[];
  warnings?: string[];
}): MarketChartObservationSurface {
  const lastCandle = candles[candles.length - 1];

  return {
    title: "График / Наблюдение рынка",
    statusLabel: chartObservationStatusLabel(status),
    statusTone: chartObservationStatusTone(status),
    symbol,
    timeframe,
    candleCount: candles.length,
    lastCloseLabel: lastCandle ? formatChartValue(lastCandle.close) : "—",
    rangeLabel: lastCandle ? `${formatChartValue(lastCandle.low)} / ${formatChartValue(lastCandle.high)}` : "—",
    volumeLabel: lastCandle ? formatChartValue(lastCandle.volume) : "—",
    freshnessLabel: updatedAt ?? "нет времени обновления",
    sourceLabel: "ИСТОЧНИК: BINANCE REST UIKLINES / BACKEND",
    authorityLabel: "ТОЛЬКО ЧТЕНИЕ",
    detail,
    blockers,
    warnings,
  };
}

function buildCandleGeometry(candles: MarketCandleSurface[]) {
  const highs = candles.map((candle) => candle.high);
  const lows = candles.map((candle) => candle.low);
  const maxHigh = Math.max(...highs);
  const minLow = Math.min(...lows);
  const range = Math.max(maxHigh - minLow, 0.00000001);

  return candles.map((candle) => {
    const highTop = ((maxHigh - candle.high) / range) * 100;
    const lowTop = ((maxHigh - candle.low) / range) * 100;
    const openTop = ((maxHigh - candle.open) / range) * 100;
    const closeTop = ((maxHigh - candle.close) / range) * 100;
    const bodyTop = Math.min(openTop, closeTop);
    const bodyHeight = Math.max(Math.abs(openTop - closeTop), 1.8);
    const wickHeight = Math.max(lowTop - highTop, 2);

    return {
      candle,
      highTop,
      bodyTop,
      bodyHeight,
      wickHeight,
      tone: candleTone(candle),
    };
  });
}

export function MarketWorkspace({ surface, compactMarket = false, onChartObservationChange }: {
  surface: MarketWorkspaceSurface;
  compactMarket?: boolean;
  onChartObservationChange?: (observation: MarketChartObservationSurface) => void;
}) {
  // Contract marker: { surface }
  const selectedSymbol = surface.selectedSymbol ?? surface.symbolLine.split(" · ")[0] ?? "BTCUSDT";
  const [activeTimeframe, setActiveTimeframe] = useState(surface.activeTimeframe);
  const [candles, setCandles] = useState(surface.candles);
  const [candlesStatus, setCandlesStatus] = useState(surface.candlesStatus);
  const [candlesDetail, setCandlesDetail] = useState(surface.candlesDetail);

  useEffect(() => {
    setActiveTimeframe(surface.activeTimeframe);
    setCandles(surface.candles);
    setCandlesStatus(surface.candlesStatus);
    setCandlesDetail(surface.candlesDetail);
  }, [selectedSymbol, surface.activeTimeframe, surface.candles, surface.candlesDetail, surface.candlesStatus]);

  useEffect(() => {
    let cancelled = false;

    async function loadCandles() {
      setCandlesStatus("loading");
      try {
        const query = new URLSearchParams({
          symbol: selectedSymbol,
          interval: activeTimeframe,
          limit: "120",
        });
        const response = await fetch(`/api/runtime/binance-market-candles?${query.toString()}`);
        const payload = (await response.json()) as CandlePayload;
        if (cancelled) {
          return;
        }
        const nextCandles = normalizeCandles(payload);
        const nextDetail = payload.status === "ready"
          ? `REST UIKlines: ${payload.candle_count} свечей · ${payload.updated_at}`
          : payload.blockers[0] ?? "REST UIKlines не вернули готовые свечи.";

        setCandles(nextCandles);
        setCandlesStatus(payload.status);
        setCandlesDetail(nextDetail);
        onChartObservationChange?.(buildMarketChartObservation({
          symbol: selectedSymbol,
          timeframe: activeTimeframe,
          status: payload.status,
          candles: nextCandles,
          detail: nextDetail,
          updatedAt: payload.updated_at,
          blockers: payload.blockers,
          warnings: payload.warnings,
        }));
      } catch {
        if (cancelled) {
          return;
        }
        const nextStatus = surface.candlesStatus === "ready" ? "degraded" : surface.candlesStatus;
        const nextDetail = "Backend candles endpoint недоступен; показан последний read-only surface без торговой власти.";

        setCandles(surface.candles);
        setCandlesStatus(nextStatus);
        setCandlesDetail(nextDetail);
        onChartObservationChange?.(buildMarketChartObservation({
          symbol: selectedSymbol,
          timeframe: activeTimeframe,
          status: nextStatus,
          candles: surface.candles,
          detail: nextDetail,
          blockers: ["BACKEND_CANDLES_ENDPOINT_UNAVAILABLE"],
        }));
      }
    }

    loadCandles();

    return () => {
      cancelled = true;
    };
  }, [activeTimeframe, onChartObservationChange, selectedSymbol, surface.candles, surface.candlesStatus]);

  const visibleCandles = useMemo(() => candles.slice(-72), [candles]);
  const candleGeometry = useMemo(() => buildCandleGeometry(visibleCandles), [visibleCandles]);
  const lastCandle = visibleCandles[visibleCandles.length - 1];
  const symbolLine = `${selectedSymbol} · ${activeTimeframe} · Binance Spot`;
  return (
    <section
      style={{
        ...cardStyle(),
        padding: compactMarket ? TERMINAL_THEME.compactPanelPadding : TERMINAL_THEME.panelPadding,
        display: "grid",
        gridTemplateRows: "auto auto auto",
        gap: compactMarket ? TERMINAL_THEME.compactGap : UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
        minWidth: 0,
      }}
    >
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1fr auto",
          alignItems: "start",
          gap: 4,
          paddingTop: compactMarket ? 0 : 2,
        }}
      >
        <WorkspaceHeaderBlock
          eyebrow={surface.title}
          heading={symbolLine}
          lead="Активный инструмент приходит через каноническое рыночное состояние оператора: вкладка «Рынки» выбирает symbol, а график читает реальные Binance REST UIKlines через backend-only read path."
          note={`${surface.candleSourceLabel} · ${candlesDetail}`}
        />

        <div style={{ display: "flex", gap: 5 }}>
          {surface.timeframes.map((tf) => {
            const isActive = tf === activeTimeframe;
            return (
              <button
                key={tf}
                onClick={() => setActiveTimeframe(tf)}
                style={{
                  ...timeframeButtonStyle,
                  background: isActive
                    ? "linear-gradient(180deg, rgba(55,85,145,1) 0%, rgba(41,66,118,1) 100%)"
                    : "#0c1320",
                  color: isActive ? "#ffffff" : "#c4cad6",
                  boxShadow: isActive ? "0 0 14px rgba(81,135,255,0.24)" : "none",
                }}
              >
                {tf}
              </button>
            );
          })}
        </div>
      </div>

      <div
        style={{
          minHeight: 0,
          height: compactMarket ? 360 : 428,
          borderRadius: 10,
          border: "1px solid #1d2a43",
          background: "linear-gradient(180deg, rgba(9,15,25,1) 0%, rgba(6,10,18,1) 100%)",
          padding: compactMarket ? 4 : 5,
          display: "grid",
          gridTemplateRows: "1fr auto",
          gap: compactMarket ? 4 : 5,
          boxShadow: "inset 0 0 24px rgba(37,92,255,0.06)",
        }}
      >
        <div
          style={{
            position: "relative",
            overflow: "hidden",
            borderRadius: 8,
            border: "1px solid #1b2638",
            background: "linear-gradient(180deg, rgba(7,12,20,1) 0%, rgba(4,8,14,1) 100%)",
          }}
        >
          <div style={chartGridStyle} />
          <div style={entryLineStyle("34%", "#75dfff")} />
          <div style={entryLineStyle("22%", "#63f29c")} />
          <div style={entryLineStyle("49%", "#ff728d")} />

          {candleGeometry.length ? (
            <div
              style={{
                position: "absolute",
                left: 0,
                right: 0,
                bottom: 0,
                top: 0,
                display: "grid",
                gridTemplateColumns: `repeat(${candleGeometry.length}, minmax(2px, 1fr))`,
                alignItems: "stretch",
                gap: 2,
                padding: compactMarket ? "10px 10px 10px" : "10px 12px 10px",
              }}
            >
              {candleGeometry.map((item) => (
                <div
                  key={`${item.candle.openTimeMs}-${item.candle.closeTimeMs}`}
                  title={`O ${formatChartValue(item.candle.open)} / H ${formatChartValue(item.candle.high)} / L ${formatChartValue(item.candle.low)} / C ${formatChartValue(item.candle.close)} / V ${formatChartValue(item.candle.volume)}`}
                  style={{
                    position: "relative",
                    minWidth: 2,
                    height: "100%",
                  }}
                >
                  <div
                    style={{
                      position: "absolute",
                      left: "50%",
                      top: `${item.highTop}%`,
                      height: `${item.wickHeight}%`,
                      width: 1,
                      transform: "translateX(-50%)",
                      background: item.tone === "up" ? "#4ed27c" : "#ec6f89",
                      opacity: 0.72,
                    }}
                  />
                  <div
                    style={{
                      position: "absolute",
                      left: "16%",
                      right: "16%",
                      top: `${item.bodyTop}%`,
                      height: `${item.bodyHeight}%`,
                      minHeight: 2,
                      borderRadius: 2,
                      background: item.tone === "up" ? "#4ed27c" : "#ec6f89",
                      opacity: item.candle.isClosed ? 0.94 : 0.62,
                      boxShadow:
                        item.tone === "up"
                          ? "0 0 8px rgba(78,210,124,0.14)"
                          : "0 0 8px rgba(236,111,137,0.14)",
                    }}
                  />
                </div>
              ))}
            </div>
          ) : (
            <div
              style={{
                position: "absolute",
                inset: 0,
                display: "grid",
                placeItems: "center",
                color: "#9aa4b8",
                fontSize: 12,
                letterSpacing: "0.04em",
                textTransform: "uppercase",
              }}
            >
              {candlesStatus === "loading" ? "Загрузка свечей..." : "Свечи недоступны"}
            </div>
          )}
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4, minmax(0, 1fr))",
            gap: 6,
          }}
        >
          <WorkspaceMetricCard
            label="Свечи"
            value={candlesStatus === "ready" ? `${visibleCandles.length} · ${activeTimeframe}` : candlesStatus.toUpperCase()}
            tone={candlesStatus === "ready" ? "good" : candlesStatus === "loading" ? "neutral" : "warn"}
          />
          <WorkspaceMetricCard
            label="Последняя C"
            value={lastCandle ? formatChartValue(lastCandle.close) : "—"}
            tone="neutral"
          />
          <WorkspaceMetricCard
            label="Диапазон"
            value={lastCandle ? `${formatChartValue(lastCandle.low)} / ${formatChartValue(lastCandle.high)}` : "—"}
            tone="neutral"
          />
          <WorkspaceMetricCard
            label="Объём свечи"
            value={lastCandle ? formatChartValue(lastCandle.volume) : "—"}
            tone="neutral"
          />
        </div>
      </div>

      <WorkspaceNoteBlock
        eyebrow="Рынок / Контекст экрана"
        tone="neutral"
        text="Реальный график остаётся частью канонического рыночного состояния оператора: графический рабочий экран помещался в браузерный viewport и теперь читает только public Binance REST UIKlines через backend endpoint. UI не ходит в Binance напрямую, не открывает WebSocket, не показывает BUY/SELL и не получает execution authority."
      />
    </section>
  );
}