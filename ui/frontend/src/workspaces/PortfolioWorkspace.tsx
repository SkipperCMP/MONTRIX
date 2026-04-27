import type { ShellTableViewModel } from "../contracts/view-model";
import type { SystemStatusRailSurface, TopStripSurface } from "../contracts/shell";
import {
  cardStyle,
  sectionTitleStyle,
  WorkspaceBulletList,
  WorkspaceHeaderBlock,
  WorkspaceMetricCard,
  WorkspaceNoteBlock,
  WorkspaceSignalBox,
} from "../shared/ui-primitives";
import { TERMINAL_THEME, UNIFIED_WORKSPACE_PAGE_SHELL } from "../contracts/theme";
import { TableCard } from "../shared/TableCard";

const SummaryCard = WorkspaceMetricCard;
const FactCard = WorkspaceMetricCard;

export function PortfolioWorkspace({
  topStrip,
  systemStatusRail,
  positionsTable,
}: {
  topStrip: TopStripSurface;
  systemStatusRail: SystemStatusRailSurface;
  positionsTable: ShellTableViewModel;
}) {
  const capitalMetric = topStrip.metrics.find((metric) => metric.label === "Капитал");
  const feeMetric = topStrip.metrics.find((metric) => metric.label === "Комиссия");
  const readinessLine =
    systemStatusRail.statusLines.find((line) => line.label === "Готовность") ??
    systemStatusRail.statusLines.find((line) => line.label === "Readiness");
  const policyLine =
    systemStatusRail.statusLines.find((line) => line.label === "Политика") ??
    systemStatusRail.statusLines.find((line) => line.label === "Policy");

  return (
    <section
      style={{
        ...cardStyle(),
        padding: TERMINAL_THEME.panelPadding,
        display: "grid",
        gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
        alignContent: "start",
        minWidth: 0,
      }}
    >
      <WorkspaceHeaderBlock
        eyebrow="Портфель / Workspace"
        heading="Капитал / Позиции / Готовность"
        lead="Экран портфеля собирает capital truth, позиции и readiness context в одном operator-facing месте, не давая интерфейсу hidden execution authority."
        note="Портфель нормализован под тот же visual contract, что и «Кокпит» с «Рынком»: summary band сверху, затем table/detail split без document-like разрастания."
      />

      <div
        style={{
          display: "grid",
          gridTemplateColumns: UNIFIED_WORKSPACE_PAGE_SHELL.headerSummaryColumns,
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <SummaryCard
          label={systemStatusRail.statusSummary.title}
          value={systemStatusRail.statusSummary.value}
          tone={systemStatusRail.statusSummary.tone}
        />
        <SummaryCard
          label="Главная причина"
          value={systemStatusRail.explainSummary.primaryReason}
          tone="good"
        />
        <SummaryCard
          label={systemStatusRail.operatorActionHint.title}
          value={systemStatusRail.operatorActionHint.value}
          tone={systemStatusRail.operatorActionHint.tone}
        />
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(4, minmax(0, 1fr))",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <SummaryCard
          label="Капитал"
          value={capitalMetric?.value ?? "—"}
          tone={capitalMetric?.tone}
        />
        <SummaryCard
          label="Комиссия"
          value={feeMetric?.value ?? "—"}
          tone={feeMetric?.tone}
        />
        <SummaryCard
          label="Готовность"
          value={readinessLine?.value ?? "—"}
          tone={readinessLine?.tone}
        />
        <SummaryCard
          label="Политика"
          value={policyLine?.value ?? "—"}
          tone={policyLine?.tone}
        />
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "minmax(0, 1.2fr) minmax(0, 0.8fr)",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <TableCard
          title={positionsTable.title}
          columns={positionsTable.columns}
          rows={positionsTable.rows}
          variant={positionsTable.variant}
        />

        <section
          style={{
            ...cardStyle(),
            padding: TERMINAL_THEME.panelPadding,
            display: "grid",
            gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          }}
        >
          <p style={sectionTitleStyle()}>Ключевые факты портфеля</p>
          {systemStatusRail.explainFacts.map((fact) => (
            <FactCard
              key={fact.label}
              label={fact.label}
              value={fact.value}
              tone={fact.tone}
            />
          ))}
          <WorkspaceSignalBox
            title="Следующее действие"
            value={systemStatusRail.operatorActionHint.value}
            detail={systemStatusRail.operatorActionHint.detail}
            tone={systemStatusRail.operatorActionHint.tone}
          />
          <WorkspaceBulletList
            title="Фокус экрана"
            minHeight={0}
            items={[
              "Портфель держит capital truth и позиции в одном viewport-first shell.",
              "Подробные explain и trade trails вынесены в соседние вкладки.",
            ]}
          />
        </section>
      </div>

      <WorkspaceNoteBlock
        eyebrow="Портфель / Контекст экрана"
        tone="neutral"
        text="Подробные explain- и trade-секции убраны из вкладки «Портфель». Экран портфеля должен помещаться в браузерный viewport на 100% масштабе, а детали остаются во вкладках «Объяснение» и «Журнал»."
      />
    </section>
  );
}