import type { SystemStatusRailSurface } from "../contracts/shell";
import { TERMINAL_THEME } from "../contracts/theme";
import { cardStyle, explainBoxStyle, sectionTitleStyle, statusSurfaceStyle, toneColor } from "../shared/ui-primitives";

function StatusLine({
  label,
  value,
  tone,
}: {
  label: string;
  value: string;
  tone?: "neutral" | "good" | "warn" | "danger";
}) {
  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: "1fr auto",
        gap: 5,
        alignItems: "center",
        padding: "5px 6px",
        borderRadius: 8,
        border: `1px solid ${TERMINAL_THEME.shellBorder}`,
        background: TERMINAL_THEME.shellPanelBackground,
        boxShadow: "inset 0 0 14px rgba(37,92,255,0.04)",
      }}
    >
      <div style={{ fontSize: 9, color: "#9ca5b6" }}>{label}</div>
      <div style={{ fontSize: 9, fontWeight: 700, color: toneColor(tone) }}>{value}</div>
    </div>
  );
}

function SurfaceFact({
  label,
  value,
  tone,
}: {
  label: string;
  value: string;
  tone?: "neutral" | "good" | "warn" | "danger";
}) {
  return (
    <div
      style={{
        display: "grid",
        gap: 2,
        padding: "5px 6px",
        borderRadius: 8,
        border: `1px solid ${TERMINAL_THEME.shellBorder}`,
        background: TERMINAL_THEME.shellPanelBackground,
        boxShadow: "inset 0 0 14px rgba(37,92,255,0.04)",
      }}
    >
      <div style={{ fontSize: 8, color: "#8d96a7", textTransform: "uppercase" }}>{label}</div>
      <div style={{ fontSize: 9, fontWeight: 700, color: toneColor(tone) }}>{value}</div>
    </div>
  );
}

function ObservabilityPanel({
  title,
  items,
}: {
  title: string;
  items: Array<{ label: string; value: string; tone?: "neutral" | "good" | "warn" | "danger" }>;
}) {
  return (
    <div
      style={{
        display: "grid",
        gap: 5,
        padding: "6px 7px",
        borderRadius: 8,
        border: `1px solid ${TERMINAL_THEME.shellBorder}`,
        background: TERMINAL_THEME.shellPanelBackground,
        boxShadow: "inset 0 0 14px rgba(37,92,255,0.04)",
      }}
    >
      <div style={{ fontSize: 8, color: "#8d96a7", textTransform: "uppercase" }}>{title}</div>
      {items.map((item) => (
        <div
          key={`${title}-${item.label}`}
          style={{
            display: "grid",
            gridTemplateColumns: "1fr auto",
            gap: 5,
            alignItems: "center",
          }}
        >
          <div style={{ fontSize: 9, color: "#9ca5b6" }}>{item.label}</div>
          <div style={{ fontSize: 9, fontWeight: 700, color: toneColor(item.tone) }}>{item.value}</div>
        </div>
      ))}
    </div>
  );
}

export function SystemStatusRail({ surface, compactMarket = false }: {
  surface: SystemStatusRailSurface;
  compactMarket?: boolean;
}) {
  // Contract marker: { surface }
  return (
    <aside
      style={{
        display: "grid",
        gridTemplateRows: compactMarket ? "auto auto" : "auto auto 1fr",
        gap: 4,
        minWidth: 0,
      }}
    >
      <section style={{ ...cardStyle(), padding: 5, display: "grid", gap: 4 }}>
        <p style={sectionTitleStyle()}>Состояние системы</p>

        <div
          style={{
            padding: "5px 6px",
            ...statusSurfaceStyle(surface.statusSummary.tone ?? "good"),
          }}
        >
          <div style={{ fontSize: 8, color: toneColor(surface.statusSummary.tone), textTransform: "uppercase" }}>
            {surface.statusSummary.title}
          </div>
          <div style={{ fontSize: 11, fontWeight: 800, marginTop: 2, color: toneColor(surface.statusSummary.tone) }}>
            {surface.statusSummary.value}
          </div>
        </div>

        {surface.statusLines.map((line) => (
          <StatusLine
            key={line.label}
            label={line.label}
            value={line.value}
            tone={line.tone}
          />
        ))}
      </section>

      <section style={{ ...cardStyle(), padding: 5, display: "grid", gap: 4 }}>
        <p style={sectionTitleStyle()}>Почему вход разрешён / запрещён</p>

        <div style={{ ...explainBoxStyle("transparent", "transparent", "none"), ...statusSurfaceStyle("good") }}>
          <div style={{ fontSize: 9, textTransform: "uppercase", color: TERMINAL_THEME.toneGood }}>
            Главная причина
          </div>
          <div style={{ fontSize: 11, fontWeight: 700, marginTop: 3 }}>
            {surface.explainSummary.primaryReason}
          </div>
        </div>

        {!compactMarket ? (
          <div style={{ ...explainBoxStyle("transparent", "transparent", "none"), ...statusSurfaceStyle("warn") }}>
            <div style={{ fontSize: 9, textTransform: "uppercase", color: TERMINAL_THEME.toneWarn }}>
              Сводка explain
            </div>
            <ul style={{ margin: "6px 0 0", paddingLeft: 14, color: "#d6d9df", fontSize: 10 }}>
              {surface.explainSummary.bullets.map((bullet) => (
                <li key={bullet}>{bullet}</li>
              ))}
            </ul>
          </div>
        ) : null}

        <div style={{ display: "grid", gap: 5 }}>
          <div style={{ fontSize: 9, textTransform: "uppercase", color: "#8d96a7" }}>
            Ключевые факты
          </div>
          {(compactMarket ? surface.explainFacts.slice(0, 2) : surface.explainFacts).map((fact) => (
            <SurfaceFact
              key={fact.label}
              label={fact.label}
              value={fact.value}
              tone={fact.tone}
            />
          ))}
        </div>

        {!compactMarket ? (
          <>
            <div style={{ display: "grid", gap: 5 }}>
              {surface.observabilityPanels.map((panel) => (
                <ObservabilityPanel
                  key={panel.title}
                  title={panel.title}
                  items={panel.items}
                />
              ))}
            </div>

            <div
              style={{
                padding: "6px 7px",
                borderRadius: 8,
                border: "1px solid #5a3a08",
                background: "linear-gradient(180deg, rgba(46,27,5,1) 0%, rgba(27,17,7,1) 100%)",
                boxShadow: "0 0 12px rgba(240,189,76,0.08)",
              }}
            >
              <div style={{ fontSize: 8, color: "#ffd26b", textTransform: "uppercase" }}>
                {surface.operatorActionHint.title}
              </div>
              <div style={{ fontSize: 10, fontWeight: 700, marginTop: 3, color: toneColor(surface.operatorActionHint.tone) }}>
                {surface.operatorActionHint.value}
              </div>
              <div style={{ fontSize: 9, color: "#d6d9df", marginTop: 4, lineHeight: 1.2 }}>
                {surface.operatorActionHint.detail}
              </div>
            </div>
          </>
        ) : (
          <div
            style={{
              padding: "6px 7px",
              borderRadius: 8,
              border: "1px solid #5a3a08",
              background: "linear-gradient(180deg, rgba(46,27,5,1) 0%, rgba(27,17,7,1) 100%)",
              boxShadow: "0 0 12px rgba(240,189,76,0.08)",
            }}
          >
            <div style={{ fontSize: 8, color: "#ffd26b", textTransform: "uppercase" }}>
              {surface.operatorActionHint.title}
            </div>
            <div style={{ fontSize: 10, fontWeight: 700, marginTop: 3, color: toneColor(surface.operatorActionHint.tone) }}>
              {surface.operatorActionHint.value}
            </div>
          </div>
        )}
      </section>

      {!compactMarket ? (
        <section
          style={{
            ...cardStyle(),
            padding: 6,
            display: "grid",
            gap: 5,
          }}
        >
          <p style={sectionTitleStyle()}>Журнал</p>
          <div
            style={{
              padding: "6px 7px",
              borderRadius: 8,
              border: "1px solid #1d2a43",
              background: "#0c1320",
              fontSize: 9,
              color: "#9ca5b6",
              lineHeight: 1.25,
            }}
          >
            Подробный журнал перенесён во вкладки рабочего пространства, чтобы cockpit помещался на экран без уменьшения масштаба.
          </div>
        </section>
      ) : null}
    </aside>
  );
}