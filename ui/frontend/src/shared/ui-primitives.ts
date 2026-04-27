import React from "react";
import type { PanelRow, Tone } from "../contracts/shell";
import { TERMINAL_THEME, UNIFIED_WORKSPACE_PAGE_SHELL } from "../contracts/theme";

export function toneColor(tone: Tone | PanelRow["tone"] | "info"): string {
  switch (tone) {
    case "good":
      return TERMINAL_THEME.toneGood;
    case "warn":
      return TERMINAL_THEME.toneWarn;
    case "danger":
      return TERMINAL_THEME.toneDanger;
    case "info":
      return TERMINAL_THEME.toneInfo;
    default:
      return TERMINAL_THEME.toneNeutral;
  }
}

export function sectionTitleStyle(): React.CSSProperties {
  return {
    fontSize: TERMINAL_THEME.typeSectionEyebrow,
    letterSpacing: 0.7,
    textTransform: "uppercase",
    color: TERMINAL_THEME.shellMutedText,
    margin: 0,
    lineHeight: 1,
  };
}

export function cardStyle(): React.CSSProperties {
  return {
    background: TERMINAL_THEME.shellCardBackground,
    border: `1px solid ${TERMINAL_THEME.shellBorder}`,
    borderRadius: TERMINAL_THEME.radiusPanel,
    boxShadow: TERMINAL_THEME.shellSurfaceShadow,
  };
}

export function statusSurfaceStyle(
  tone: "good" | "warn" | "danger" | "neutral" | "info",
): React.CSSProperties {
  return {
    borderRadius: 8,
    border: `1px solid ${TERMINAL_THEME.statusBorders[tone]}`,
    background: TERMINAL_THEME.statusBackgrounds[tone],
    boxShadow: TERMINAL_THEME.statusGlows[tone],
  };
}

export function tableHeaderCellStyle(width?: string): React.CSSProperties {
  return {
    textAlign: "left",
    fontSize: 9,
    fontWeight: 600,
    color: TERMINAL_THEME.shellMutedText,
    padding: "6px 7px",
    borderBottom: `1px solid ${TERMINAL_THEME.shellBorderStrong}`,
    width,
  };
}

export function tableCellStyle(tone?: PanelRow["tone"] | "info"): React.CSSProperties {
  return {
    padding: "6px 7px",
    borderBottom: `1px solid ${TERMINAL_THEME.shellTableBorder}`,
    fontSize: 10,
    color: toneColor(tone),
    whiteSpace: "nowrap",
    overflow: "hidden",
    textOverflow: "ellipsis",
  };
}

export function cellTextStyle(): React.CSSProperties {
  return {
    display: "block",
    overflow: "hidden",
    textOverflow: "ellipsis",
    whiteSpace: "nowrap",
  };
}

export function buttonStyle(kind: "primary" | "secondary"): React.CSSProperties {
  const isPrimary = kind === "primary";
  return {
    height: TERMINAL_THEME.compactControlHeight,
    padding: "0 10px",
    borderRadius: TERMINAL_THEME.radiusControl,
    border: `1px solid ${isPrimary ? "#3f79ff" : TERMINAL_THEME.shellBorderStrong}`,
    background: isPrimary
      ? "linear-gradient(180deg, rgba(62,118,255,1) 0%, rgba(41,88,216,1) 100%)"
      : TERMINAL_THEME.shellControlBackground,
    color: "#ffffff",
    fontSize: TERMINAL_THEME.typeFieldLabel,
    fontWeight: 700,
    letterSpacing: 0.2,
    cursor: "default",
    minWidth: 68,
    boxShadow: isPrimary ? TERMINAL_THEME.glowBlue : TERMINAL_THEME.glowSoft,
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    whiteSpace: "nowrap",
  };
}

export const timeframeButtonStyle: React.CSSProperties = {
  height: TERMINAL_THEME.compactControlHeight,
  padding: "0 8px",
  borderRadius: TERMINAL_THEME.radiusControl,
  border: `1px solid ${TERMINAL_THEME.shellBorderStrong}`,
  background: TERMINAL_THEME.shellControlBackground,
  color: TERMINAL_THEME.shellText,
  fontSize: TERMINAL_THEME.typeFieldLabel,
  fontWeight: 700,
  cursor: "default",
  boxShadow: TERMINAL_THEME.glowSoft,
  display: "inline-flex",
  alignItems: "center",
  justifyContent: "center",
  whiteSpace: "nowrap",
};

export const chartGridStyle: React.CSSProperties = {
  position: "absolute",
  inset: 0,
  backgroundImage:
    "linear-gradient(rgba(74,84,102,0.14) 1px, transparent 1px), linear-gradient(90deg, rgba(74,84,102,0.10) 1px, transparent 1px)",
  backgroundSize: "100% 20%, 8% 100%",
  pointerEvents: "none",
};

export function entryLineStyle(top: string, color: string): React.CSSProperties {
  return {
    position: "absolute",
    left: 0,
    right: 0,
    top,
    height: 1,
    background: color,
    boxShadow: `0 0 10px ${color}`,
    pointerEvents: "none",
  };
}

export function WorkspaceMetricCard({
  label,
  value,
  tone,
}: {
  label: string;
  value: string;
  tone?: "neutral" | "good" | "warn" | "danger";
}) {
  return React.createElement(
    "div",
    {
      style: {
        display: "grid",
        gridTemplateRows: "auto auto",
        gap: 1,
        padding: "2px 7px 1px",
        minHeight: UNIFIED_WORKSPACE_PAGE_SHELL.metricCardMinHeight,
        borderRadius: TERMINAL_THEME.radiusControl,
        border: `1px solid ${TERMINAL_THEME.shellBorder}`,
        background: TERMINAL_THEME.shellPanelBackground,
        boxShadow: "inset 0 0 14px rgba(37,92,255,0.04)",
        alignContent: "start",
        minWidth: 0,
      },
    },
    React.createElement(
      "div",
      {
        style: {
          fontSize: 8,
          color: TERMINAL_THEME.shellMutedText,
          textTransform: "uppercase",
          whiteSpace: "nowrap",
          overflow: "hidden",
          textOverflow: "ellipsis",
          lineHeight: 1,
        },
      },
      label,
    ),
    React.createElement(
      "div",
      {
        style: {
          fontSize: TERMINAL_THEME.typeFieldValue,
          fontWeight: 700,
          color: toneColor(tone),
          lineHeight: 1,
          minHeight: 0,
          whiteSpace: "nowrap",
          overflow: "hidden",
          textOverflow: "ellipsis",
        },
      },
      value,
    ),
  );
}

export function WorkspaceHeaderBlock({
  eyebrow,
  heading,
  lead,
  note,
}: {
  eyebrow: string;
  heading: string;
  lead: string;
  note?: string;
}) {
  return React.createElement(
    "div",
    {
      style: {
        display: "grid",
        gap: UNIFIED_WORKSPACE_PAGE_SHELL.workspaceHeaderGap,
        minWidth: 0,
      },
    },
    React.createElement("p", { style: sectionTitleStyle() }, eyebrow),
    React.createElement(
      "div",
      {
        style: {
          fontSize: TERMINAL_THEME.typePageHeading,
          fontWeight: 800,
          lineHeight: "15px",
          color: TERMINAL_THEME.shellText,
          minWidth: 0,
          whiteSpace: "nowrap",
          overflow: "hidden",
          textOverflow: "ellipsis",
        },
      },
      heading,
    ),
    React.createElement(
      "div",
      {
        style: {
          fontSize: TERMINAL_THEME.typePageSubtitle,
          color: "#aab4c6",
          lineHeight: 1.05,
          maxWidth: 1080,
          minWidth: 0,
          whiteSpace: "nowrap",
          overflow: "hidden",
          textOverflow: "ellipsis",
        },
      },
      lead,
    ),
    note
      ? React.createElement(
          "div",
          {
            style: {
              fontSize: TERMINAL_THEME.typeHelper,
              color: TERMINAL_THEME.shellMutedText,
              lineHeight: 1.05,
              minWidth: 0,
              whiteSpace: "nowrap",
              overflow: "hidden",
              textOverflow: "ellipsis",
            },
          },
          note,
        )
      : null,
  );
}

export function explainBoxStyle(
  background: string,
  border: string,
  shadow: string,
): React.CSSProperties {
  return {
    padding: "6px 7px",
    borderRadius: 8,
    border: `1px solid ${border}`,
    background,
    boxShadow: shadow,
  };
}

export function WorkspaceNoteBlock({
  eyebrow,
  text,
  tone = "neutral",
}: {
  eyebrow: string;
  text: string;
  tone?: "neutral" | "good" | "warn" | "danger";
}) {
  const semanticTone = tone === "neutral" ? "info" : tone;
  const palette = statusSurfaceStyle(semanticTone);

  return React.createElement(
    "div",
    {
      style: {
        padding: TERMINAL_THEME.compactPanelPadding,
        borderRadius: TERMINAL_THEME.radiusControl,
        minWidth: 0,
        ...palette,
      },
    },
    React.createElement(
      "div",
      {
        style: {
          fontSize: TERMINAL_THEME.typeSectionEyebrow,
          color: toneColor(semanticTone),
          textTransform: "uppercase",
          lineHeight: 1,
        },
      },
      eyebrow,
    ),
    React.createElement(
      "div",
      {
        style: {
          marginTop: 2,
          fontSize: TERMINAL_THEME.typeHelper,
          color: TERMINAL_THEME.toneNeutral,
          lineHeight: 1.2,
          minWidth: 0,
        },
      },
      text,
    ),
  );
}

export function WorkspaceBulletList({
  title,
  items,
  minHeight = 0,
}: {
  title: string;
  items: string[];
  minHeight?: number;
}) {
  return React.createElement(
    "div",
    { style: { display: "grid", gap: 1, minWidth: 0 } },
    React.createElement(
      "div",
      {
        style: {
          fontSize: 8,
          color: TERMINAL_THEME.shellMutedText,
          textTransform: "uppercase",
          lineHeight: 1,
        },
      },
      title,
    ),
    React.createElement(
      "ul",
      {
        style: {
          margin: 0,
          paddingLeft: 11,
          color: TERMINAL_THEME.toneNeutral,
          fontSize: 10,
          lineHeight: 1.05,
          minHeight,
        },
      },
      ...items.map((item) => React.createElement("li", { key: item }, item)),
    ),
  );
}

export function WorkspaceValueRow({
  label,
  value,
  tone,
}: {
  label: string;
  value: string;
  tone?: "neutral" | "good" | "warn" | "danger";
}) {
  return React.createElement(
    "div",
    {
      style: {
        display: "grid",
        gridTemplateColumns: "minmax(0, 1fr) auto",
        gap: 4,
        alignItems: "center",
        padding: "3px 7px 2px",
        borderRadius: TERMINAL_THEME.radiusControl,
        border: `1px solid ${TERMINAL_THEME.shellBorder}`,
        background: TERMINAL_THEME.shellPanelBackground,
        boxShadow: "inset 0 0 14px rgba(37,92,255,0.04)",
        minWidth: 0,
      },
    },
    React.createElement(
      "div",
      {
        style: {
          fontSize: TERMINAL_THEME.typeFieldLabel,
          color: "#9ca5b6",
          minWidth: 0,
          overflow: "hidden",
          textOverflow: "ellipsis",
          whiteSpace: "nowrap",
        },
      },
      label,
    ),
    React.createElement(
      "div",
      {
        style: {
          fontSize: TERMINAL_THEME.typeFieldValue,
          fontWeight: 700,
          color: toneColor(tone),
          minWidth: 0,
          overflow: "hidden",
          textOverflow: "ellipsis",
          whiteSpace: "nowrap",
        },
      },
      value,
    ),
  );
}

export function WorkspaceSignalBox({
  title,
  value,
  detail,
  tone = "good",
}: {
  title: string;
  value: string;
  detail?: string;
  tone?: "neutral" | "good" | "warn" | "danger";
}) {
  const semanticTone = tone === "neutral" ? "info" : tone;
  const palette = {
    titleColor: toneColor(semanticTone),
    surface: statusSurfaceStyle(semanticTone),
  };

  return React.createElement(
    "div",
    {
      style: {
        padding: TERMINAL_THEME.compactPanelPadding,
        borderRadius: TERMINAL_THEME.radiusControl,
        minWidth: 0,
        ...palette.surface,
      },
    },
    React.createElement(
      "div",
      {
        style: {
          fontSize: 8,
          color: palette.titleColor,
          textTransform: "uppercase",
          lineHeight: 1,
        },
      },
      title,
    ),
    React.createElement(
      "div",
      {
        style: {
          fontSize: TERMINAL_THEME.typeFieldValue,
          fontWeight: 700,
          marginTop: 3,
          color: toneColor(tone),
          minWidth: 0,
        },
      },
      value,
    ),
    detail
      ? React.createElement(
          "div",
          {
            style: {
              fontSize: TERMINAL_THEME.typeHelper,
              color: "#d6d9df",
              marginTop: 4,
              lineHeight: 1.3,
              minWidth: 0,
            },
          },
          detail,
        )
      : null,
  );
}