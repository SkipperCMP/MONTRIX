import type { SidebarSurface } from "../contracts/shell";
import { cardStyle, sectionTitleStyle } from "../shared/ui-primitives";
import { TERMINAL_THEME } from "../contracts/theme";

export function SidebarNav({
  surface,
  activeKey,
  onSelect,
}: {
  surface: SidebarSurface;
  activeKey: string;
  onSelect: (key: string) => void;
}) {
  return (
    <aside
      style={{
        ...cardStyle(),
        padding: 6,
        display: "grid",
        gridTemplateRows: "auto auto",
        alignContent: "start",
        alignSelf: "start",
        height: "fit-content",
        gap: 6,
        minWidth: 0,
      }}
    >
      <div>
        <p style={sectionTitleStyle()}>Навигация</p>
        <div style={{ display: "grid", gap: 5, marginTop: 6 }}>
          {surface.items.map((item) => {
            const isActive = item.key === activeKey;

            return (
              <button
                key={item.key}
                onClick={() => onSelect(item.key)}
                style={{
                  textAlign: "left",
                  padding: "7px 9px",
                  borderRadius: 8,
                  border: `1px solid ${TERMINAL_THEME.shellBorder}`,
                  background: isActive
                    ? TERMINAL_THEME.shellControlActiveBackground
                    : TERMINAL_THEME.shellControlBackground,
                  color: isActive ? "#ffffff" : "#d6d9df",
                  boxShadow: isActive ? TERMINAL_THEME.glowBlue : TERMINAL_THEME.glowSoft,
                  fontSize: 11,
                  fontWeight: 600,
                  cursor: "pointer",
                }}
              >
                {item.label}
              </button>
            );
          })}
        </div>
      </div>

      <div
        style={{
          padding: TERMINAL_THEME.compactPanelPadding,
          borderRadius: TERMINAL_THEME.radiusControl,
          border: `1px solid ${TERMINAL_THEME.statusBorders.warn}`,
          background: TERMINAL_THEME.statusBackgrounds.warn,
          boxShadow: TERMINAL_THEME.statusGlows.warn,
          fontSize: TERMINAL_THEME.typeHelper,
          color: TERMINAL_THEME.toneWarn,
          lineHeight: 1.2,
        }}
      >
        Навигационная панель. Рыночный browser вынесен во вкладку «Рынки».
        Shell остаётся read-only и не содержит торговой authority.
      </div>
    </aside>
  );
}