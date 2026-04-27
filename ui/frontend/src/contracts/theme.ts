export type TerminalStatusTone = "good" | "warn" | "danger" | "neutral" | "info";

export type TerminalThemeContract = {
  name: string;
  visualContractVersion: string;
  brandName: string;
  fontFamily: string;
  fontFamilyMono: string;
  shellBackground: string;
  shellChromeBackground: string;
  shellText: string;
  shellMutedText: string;
  shellBorder: string;
  shellBorderStrong: string;
  shellCardBackground: string;
  shellPanelBackground: string;
  shellControlBackground: string;
  shellControlActiveBackground: string;
  shellTableBackground: string;
  shellTableBorder: string;
  shellSurfaceShadow: string;
  brandTextGradient: string;
  glowBlue: string;
  glowGreen: string;
  glowWarn: string;
  glowDanger: string;
  glowSoft: string;
  toneGood: string;
  toneWarn: string;
  toneDanger: string;
  toneNeutral: string;
  toneInfo: string;
  typePageHeading: number;
  typePageSubtitle: number;
  typeSectionEyebrow: number;
  typeFieldLabel: number;
  typeFieldValue: number;
  typeHelper: number;
  panelPadding: string;
  compactPanelPadding: string;
  rowPadding: string;
  cardGap: number;
  compactGap: number;
  controlHeight: number;
  compactControlHeight: number;
  radiusPanel: number;
  radiusControl: number;
  statusBackgrounds: Record<TerminalStatusTone, string>;
  statusBorders: Record<TerminalStatusTone, string>;
  statusGlows: Record<TerminalStatusTone, string>;
};

export const TERMINAL_THEME: TerminalThemeContract = {
  name: "dark_neon_terminal_v1",
  visualContractVersion: "visual_normalization_v1",
  brandName: "MONTRIX",
  fontFamily:
    'Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
  fontFamilyMono:
    '"JetBrains Mono", "Cascadia Code", "SFMono-Regular", Consolas, monospace',
  shellBackground:
    "radial-gradient(circle at top, rgba(18,38,82,0.30) 0%, rgba(8,11,18,1) 28%, rgba(5,8,14,1) 100%)",
  shellChromeBackground: "rgba(9, 13, 22, 0.92)",
  shellText: "#e8edf5",
  shellMutedText: "#8e9ab1",
  shellBorder: "#1d2a43",
  shellBorderStrong: "#29415f",
  shellCardBackground:
    "linear-gradient(180deg, rgba(13,18,30,0.98) 0%, rgba(10,15,24,0.98) 100%)",
  shellPanelBackground: "#0c1320",
  shellControlBackground:
    "linear-gradient(180deg, rgba(14,20,34,0.96) 0%, rgba(10,15,24,0.96) 100%)",
  shellControlActiveBackground:
    "linear-gradient(180deg, rgba(34,54,96,0.98) 0%, rgba(20,34,61,0.98) 100%)",
  shellTableBackground: "#0a101a",
  shellTableBorder: "#182233",
  shellSurfaceShadow:
    "0 0 0 1px rgba(54,110,255,0.04), 0 8px 24px rgba(0,0,0,0.28), inset 0 1px 0 rgba(120,170,255,0.04)",
  brandTextGradient: "linear-gradient(180deg, #edf6ff 0%, #86dfff 100%)",
  glowBlue: "0 0 16px rgba(62,118,255,0.24)",
  glowGreen: "0 0 14px rgba(82,243,154,0.14)",
  glowWarn: "0 0 14px rgba(255,200,87,0.12)",
  glowDanger: "0 0 14px rgba(255,107,134,0.12)",
  glowSoft: "0 0 10px rgba(74,124,255,0.12)",
  toneGood: "#52f39a",
  toneWarn: "#ffc857",
  toneDanger: "#ff6b86",
  toneNeutral: "#d5dcec",
  toneInfo: "#7cd7ff",
  typePageHeading: 16,
  typePageSubtitle: 11,
  typeSectionEyebrow: 9,
  typeFieldLabel: 10,
  typeFieldValue: 11,
  typeHelper: 10,
  panelPadding: "6px 8px",
  compactPanelPadding: "4px 7px",
  rowPadding: "5px 7px",
  cardGap: 6,
  compactGap: 4,
  controlHeight: 34,
  compactControlHeight: 32,
  radiusPanel: 10,
  radiusControl: 8,
  statusBackgrounds: {
    good: "linear-gradient(180deg, rgba(11,42,24,1) 0%, rgba(9,28,18,1) 100%)",
    warn: "linear-gradient(180deg, rgba(46,27,5,1) 0%, rgba(27,17,7,1) 100%)",
    danger: "linear-gradient(180deg, rgba(49,15,24,1) 0%, rgba(28,11,17,1) 100%)",
    neutral: "linear-gradient(180deg, rgba(17,25,40,1) 0%, rgba(11,18,29,1) 100%)",
    info: "linear-gradient(180deg, rgba(10,30,52,1) 0%, rgba(9,20,34,1) 100%)",
  },
  statusBorders: {
    good: "#28513b",
    warn: "#5a3a08",
    danger: "#5b2230",
    neutral: "#243752",
    info: "#275980",
  },
  statusGlows: {
    good: "0 0 14px rgba(82,243,154,0.14)",
    warn: "0 0 14px rgba(255,200,87,0.12)",
    danger: "0 0 14px rgba(255,107,134,0.12)",
    neutral: "0 0 12px rgba(92,114,148,0.10)",
    info: "0 0 14px rgba(124,215,255,0.14)",
  },
};

export type UnifiedWorkspacePageShellContract = {
  pageGap: number;
  sectionRadius: number;
  compactPanelMinHeight: number;
  metricCardMinHeight: number;
  workspaceHeaderGap: number;
  workspaceSummaryLiftVersion: string;
  journalStrategyEventsMaxHeight: number;
  diagnosticsPanelMaxHeight: number;
  headerSummaryColumns: string;
  dualSectionColumns: string;
  shellTabs: string[];
};

export const UNIFIED_WORKSPACE_PAGE_SHELL: UnifiedWorkspacePageShellContract = {
  pageGap: 5,
  sectionRadius: 10,
  compactPanelMinHeight: 34,
  metricCardMinHeight: 24,
  workspaceHeaderGap: 1,
  workspaceSummaryLiftVersion: "shared_workspace_header_lift_v1",
  journalStrategyEventsMaxHeight: 240,
  diagnosticsPanelMaxHeight: 188,
  headerSummaryColumns: "repeat(3, minmax(0, 1fr))",
  dualSectionColumns: "1fr 1fr",
  shellTabs: [
    "Кокпит",
    "Рынок",
    "Портфель",
    "Стратегия",
    "Объяснение",
    "Журнал",
    "Рынки",
  ],
};