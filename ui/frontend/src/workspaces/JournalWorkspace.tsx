import type { ShellTableViewModel } from "../contracts/view-model";
import type { SystemStatusRailSurface } from "../contracts/shell";
import { TableCard } from "../shared/TableCard";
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

const SummaryCard = WorkspaceMetricCard;

export function JournalWorkspace({
  surface,
  tradesTable,
  strategyEventsTable,
}: {
  surface: SystemStatusRailSurface;
  tradesTable: ShellTableViewModel;
  strategyEventsTable: ShellTableViewModel;
}) {
  const readinessLine =
    surface.statusLines.find((line) => line.label === "Готовность") ??
    surface.statusLines.find((line) => line.label === "Readiness");
  const riskLine =
    surface.statusLines.find((line) => line.label === "Риск") ??
    surface.statusLines.find((line) => line.label === "Risk");
  const safeModeLine =
    surface.statusLines.find((line) => line.label === "БЕЗОПАСНЫЙ РЕЖИМ") ??
    surface.statusLines.find((line) => line.label === "SAFE MODE");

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
        eyebrow="Журнал / Рабочий экран"
        heading="История / События / Расследование"
        lead="Экран журнала собирает читаемую для оператора историю событий, сигналы стратегии и текущий контекст объяснения в одном read-only месте без скрытых исполнительных полномочий."
        note="Журнал приведён к тому же ритму терминального каркаса: компактная шапка, единая полоса сводки, разделение табличных секций и одно семейство контекстных заметок."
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
          label={surface.statusSummary.title}
          value={surface.statusSummary.value}
          tone={surface.statusSummary.tone}
        />
        <SummaryCard
          label="Главная причина"
          value={surface.explainSummary.primaryReason}
          tone="good"
        />
        <SummaryCard
          label={surface.operatorActionHint.title}
          value={surface.operatorActionHint.value}
          tone={surface.operatorActionHint.tone}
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
          label="Статус контура"
          value={surface.statusSummary.value}
          tone={surface.statusSummary.tone}
        />
        <SummaryCard
          label="Готовность"
          value={readinessLine?.value ?? "—"}
          tone={readinessLine?.tone}
        />
        <SummaryCard
          label="Риск"
          value={riskLine?.value ?? "—"}
          tone={riskLine?.tone}
        />
        <SummaryCard
          label="БЕЗОПАСНЫЙ РЕЖИМ"
          value={safeModeLine?.value ?? "—"}
          tone={safeModeLine?.tone}
        />
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: UNIFIED_WORKSPACE_PAGE_SHELL.dualSectionColumns,
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <TableCard
          title={tradesTable.title}
          columns={tradesTable.columns}
          rows={tradesTable.rows}
          variant={tradesTable.variant}
        />

        <TableCard
          title={strategyEventsTable.title}
          columns={strategyEventsTable.columns}
          rows={strategyEventsTable.rows}
          variant={strategyEventsTable.variant}
          bodyMaxHeight={UNIFIED_WORKSPACE_PAGE_SHELL.journalStrategyEventsMaxHeight}
        />
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: UNIFIED_WORKSPACE_PAGE_SHELL.dualSectionColumns,
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <section
          style={{
            ...cardStyle(),
            padding: TERMINAL_THEME.panelPadding,
            display: "grid",
            gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          }}
        >
          <p style={sectionTitleStyle()}>Расследование / Контекст объяснения</p>
          <WorkspaceSignalBox
            title="Главная причина"
            value={surface.explainSummary.primaryReason}
            tone="good"
          />
          <WorkspaceBulletList
            title="Сводка explain"
            items={surface.explainSummary.bullets}
          />
        </section>

        <section
          style={{
            ...cardStyle(),
            padding: TERMINAL_THEME.panelPadding,
            display: "grid",
            gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          }}
        >
          <p style={sectionTitleStyle()}>Следующее действие</p>
          <WorkspaceSignalBox
            title={surface.operatorActionHint.title}
            value={surface.operatorActionHint.value}
            detail={surface.operatorActionHint.detail}
            tone={surface.operatorActionHint.tone}
          />
        </section>
      </div>

      <WorkspaceNoteBlock
        eyebrow="Журнал / Контекст экрана"
        tone="neutral"
        text="Журнал использует тот же визуальный контракт: полоса сводки, затем компактная статусная лента, таблицы истории и отдельное разделение на расследование и следующее действие без дополнительного визуального дрейфа."
      />
    </section>
  );
}