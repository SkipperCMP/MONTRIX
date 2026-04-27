import type { MarketWorkspaceSurface } from "../contracts/shell";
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

export function MarketWorkspace({ surface, compactMarket = false }: {
  surface: MarketWorkspaceSurface;
  compactMarket?: boolean;
}) {
  // Contract marker: { surface }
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
          heading={surface.symbolLine}
          lead="Активный инструмент приходит через каноническое рыночное состояние оператора и остаётся частью общего терминального каркаса, а не отдельного рыночного приложения."
          note="Ритм экрана совпадает с «Кокпитом» и «Портфелем»: компактная шапка, единая полоса сводки и одно семейство экранных заметок."
        />

        <div style={{ display: "flex", gap: 5 }}>
          {surface.timeframes.map((tf) => {
            const isActive = tf === surface.activeTimeframe;
            return (
              <button
                key={tf}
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

          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              bottom: 0,
              top: 0,
              display: "grid",
              gridTemplateColumns: "repeat(42, 1fr)",
              alignItems: "end",
              gap: 2,
              padding: compactMarket ? "8px 10px 8px" : "8px 10px 8px",
            }}
          >
            {Array.from({ length: 42 }).map((_, index) => {
              const base = 24 + ((index * 13) % 34);
              const wobble = index % 5 === 0 ? 10 : index % 3 === 0 ? -4 : 0;
              const height = Math.max(18, base + wobble);
              const green = index % 4 !== 0;
              return (
                <div
                  key={index}
                  style={{
                    height: `${height}%`,
                    borderRadius: 2,
                    background: green ? "#4ed27c" : "#ec6f89",
                    opacity: 0.95,
                    boxShadow: green
                      ? "0 0 8px rgba(78,210,124,0.14)"
                      : "0 0 8px rgba(236,111,137,0.14)",
                  }}
                />
              );
            })}
          </div>
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4, minmax(0, 1fr))",
            gap: 6,
          }}
        >
          {surface.marketSummary.map(([label, value]) => (
            <WorkspaceMetricCard
              key={label}
              label={label}
              value={value}
              tone="neutral"
            />
          ))}
        </div>
      </div>

      <WorkspaceNoteBlock
        eyebrow="Рынок / Контекст экрана"
        tone="neutral"
        text="Подробные таблицы позиций и сделок убраны из вкладки «Рынок», чтобы графический рабочий экран помещался в браузерный viewport при масштабе 100%. Детали остаются во вкладках «Портфель» и «Журнал»."
      />
    </section>
  );
}