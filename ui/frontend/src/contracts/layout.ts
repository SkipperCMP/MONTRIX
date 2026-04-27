export type OperatorCockpitLayoutContract = {
  appMaxWidth: number;
  appPadding: number;
  appGap: number;
  shellColumns: string;
  pageShellColumns: string;
  shellMinHeight: string;
  mainRows: string;
  tableSectionColumns: string;
  tableSectionGap: number;
  validationViewportWidth: number;
  validationViewportHeight: number;
  appViewportHeight: string;
  appViewportOverflowX: "hidden";
  appViewportOverflowY: "hidden";
  shellViewportGuardVersion: string;
  marketsTableViewportOffset: number;
};

export const OPERATOR_COCKPIT_LAYOUT: OperatorCockpitLayoutContract = {
  appMaxWidth: 1460,
  appPadding: 6,
  appGap: 6,
  shellColumns: "128px minmax(0, 1fr) 246px",
  pageShellColumns: "128px minmax(0, 1fr)",
  shellMinHeight: "calc(100vh - 88px)",
  mainRows: "minmax(316px, 1.05fr) minmax(168px, 0.95fr)",
  tableSectionColumns: "1fr 1fr",
  tableSectionGap: 6,
  validationViewportWidth: 1535,
  validationViewportHeight: 735,
  appViewportHeight: "100vh",
  appViewportOverflowX: "hidden",
  appViewportOverflowY: "hidden",
  shellViewportGuardVersion: "viewport_acceptance_guard_v1",
  marketsTableViewportOffset: 298,
};