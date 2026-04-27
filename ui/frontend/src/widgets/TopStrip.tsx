import type { TopStripSurface } from "../contracts/shell";
import { buttonStyle, cardStyle, toneColor } from "../shared/ui-primitives";
import { TERMINAL_THEME } from "../contracts/theme";

export function TopStrip({ surface }: { surface: TopStripSurface }) {
  return (
    <header
      style={{
        ...cardStyle(),
        padding: "5px 8px",
        display: "grid",
        gridTemplateColumns: "170px minmax(0, 1fr) auto",
        gap: 8,
        alignItems: "center",
        minHeight: 56,
      }}
    >
      <div
        style={{
          display: "grid",
          gap: 1,
          alignContent: "center",
          minHeight: 40,
          minWidth: 0,
        }}
      >
        <div
          style={{
            fontSize: 15,
            fontWeight: 800,
            letterSpacing: 0.25,
            backgroundImage: TERMINAL_THEME.brandTextGradient,
            WebkitBackgroundClip: "text",
            backgroundClip: "text",
            color: "transparent",
            lineHeight: 1,
          }}
        >
          MONTRIX
        </div>
        <div style={{ fontSize: 8, color: TERMINAL_THEME.shellMutedText, lineHeight: 1.1 }}>
          Русскоязычный Binance-first trading terminal
        </div>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(7, minmax(72px, 1fr))",
          gap: 4,
          minWidth: 0,
          alignItems: "stretch",
        }}
      >
        {surface.metrics.map((item) => (
          <div
            key={item.label}
            style={{
              background: TERMINAL_THEME.shellChromeBackground,
              border: `1px solid ${TERMINAL_THEME.shellBorder}`,
              borderRadius: 8,
              padding: "4px 6px",
              display: "grid",
              gap: 1,
              minHeight: 34,
              alignContent: "center",
              boxShadow: "inset 0 0 14px rgba(38,87,200,0.08)",
              minWidth: 0,
            }}
          >
            <div
              style={{
                fontSize: 7,
                color: TERMINAL_THEME.shellMutedText,
                textTransform: "uppercase",
                whiteSpace: "nowrap",
                overflow: "hidden",
                textOverflow: "ellipsis",
                lineHeight: 1,
              }}
            >
              {item.label}
            </div>
            <div
              style={{
                fontSize: 9,
                fontWeight: 700,
                color: toneColor(item.tone),
                lineHeight: "11px",
                minHeight: 11,
                whiteSpace: "nowrap",
                overflow: "hidden",
                textOverflow: "ellipsis",
              }}
            >
              {item.value}
            </div>
          </div>
        ))}
      </div>

      <div
        style={{
          display: "flex",
          gap: 6,
          alignItems: "center",
          justifyContent: "flex-end",
          flexWrap: "nowrap",
          minWidth: "max-content",
        }}
      >
        <button style={buttonStyle("secondary")}>SAFE MODE</button>
        <button style={buttonStyle("secondary")}>СТОП</button>
        <button style={buttonStyle("primary")}>ЗАПУСК</button>
      </div>
    </header>
  );
}