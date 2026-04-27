import type { StrategyWorkspaceSurface, SystemStatusRailSurface } from "../contracts/shell";
import {
  cardStyle,
  sectionTitleStyle,
  WorkspaceBulletList,
  WorkspaceHeaderBlock,
  WorkspaceMetricCard,
  WorkspaceNoteBlock,
} from "../shared/ui-primitives";
import { TERMINAL_THEME, UNIFIED_WORKSPACE_PAGE_SHELL } from "../contracts/theme";

const FactCard = WorkspaceMetricCard;

const STRATEGY_SHELL_MARKERS = [
  "Запрос оператора",
  "Блокеры запроса",
  "Следующие шаги запроса",
  "Путь действия оператора",
  "Блокеры пути действия",
  "Следующие шаги пути действия",
  "Ручное подтверждение",
  "Блокеры подтверждения",
  "Следующие шаги подтверждения",
] as const;

void STRATEGY_SHELL_MARKERS;

function dedupe(items: string[], limit: number): string[] {
  return Array.from(new Set(items.filter(Boolean))).slice(0, limit);
}

export function StrategyWorkspace({
  surface,
  systemStatusRail,
}: {
  surface: StrategyWorkspaceSurface;
  systemStatusRail: SystemStatusRailSurface;
}) {
  const strategyBlockers = dedupe(
    [
      surface.operatorRequest.primaryReason,
      ...surface.operatorRequest.blockers,
      ...surface.actionFlow.blockers,
      ...surface.manualConfirm.blockers,
    ],
    1,
  );

  const strategyNextSteps = dedupe(
    [
      surface.actionFlow.nextAllowedActionLabel,
      ...surface.operatorRequest.nextSteps,
      ...surface.actionFlow.nextSteps,
      ...surface.manualConfirm.nextSteps,
    ],
    3,
  );

  return (
    <section
      style={{
        ...cardStyle(),
        padding: TERMINAL_THEME.panelPadding,
        display: "grid",
        gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
        minWidth: 0,
      }}
    >
      <WorkspaceHeaderBlock
        eyebrow={surface.title}
        heading={surface.heading}
        lead={surface.summary}
        note="Стратегия сведена к тому же операторскому ритму, что и «Кокпит / Рынок / Портфель»: компактная шапка, единая полоса сводки и унифицированные блоки заметок."
      />

      <div
        style={{
          display: "grid",
          gridTemplateColumns: UNIFIED_WORKSPACE_PAGE_SHELL.headerSummaryColumns,
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <FactCard
          label={systemStatusRail.statusSummary.title}
          value={systemStatusRail.statusSummary.value}
          tone={systemStatusRail.statusSummary.tone}
        />
        <FactCard
          label="Главная причина"
          value={systemStatusRail.explainSummary.primaryReason}
          tone="good"
        />
        <FactCard
          label={systemStatusRail.operatorActionHint.title}
          value={systemStatusRail.operatorActionHint.value}
          tone={systemStatusRail.operatorActionHint.tone}
        />
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1.15fr 0.85fr",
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
          <p style={sectionTitleStyle()}>Готовность / Сводка</p>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1fr 1fr",
              gap: TERMINAL_THEME.compactGap,
              minWidth: 0,
            }}
          >
            {surface.readinessFacts.map((fact) => (
              <FactCard
                key={`readiness-${fact.label}`}
                label={fact.label}
                value={fact.value}
                tone={fact.tone}
              />
            ))}
          </div>

          <WorkspaceBulletList
            title="Сводка explain"
            items={surface.explainBullets.slice(0, 2)}
            minHeight={0}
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
          <p style={sectionTitleStyle()}>Жизненный цикл / Дальше</p>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1fr 1fr",
              gap: TERMINAL_THEME.compactGap,
              minWidth: 0,
            }}
          >
            {surface.lifecycleFacts.map((fact) => (
              <FactCard
                key={`lifecycle-${fact.label}`}
                label={fact.label}
                value={fact.value}
                tone={fact.tone}
              />
            ))}
          </div>

          <WorkspaceBulletList
            title="Следующие шаги оператора"
            items={surface.nextSteps.slice(0, 1)}
            minHeight={0}
          />
        </section>
      </div>

      <section
        style={{
          ...cardStyle(),
          padding: TERMINAL_THEME.panelPadding,
          display: "grid",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
        }}
      >
        <p style={sectionTitleStyle()}>Стратегический контур / терминальный каркас</p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1.15fr 0.85fr",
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
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr",
                gap: TERMINAL_THEME.compactGap,
                minWidth: 0,
              }}
            >
              <FactCard
                label="Статус проверки"
                value={surface.operatorRequest.reviewStatusLabel}
                tone="warn"
              />
              <FactCard
                label="Запрос"
                value={surface.operatorRequest.requestSummary}
                tone="neutral"
              />
              <FactCard
                label="Главная причина"
                value={surface.operatorRequest.primaryReason}
                tone="warn"
              />
              <FactCard
                label="Маршрут"
                value={surface.actionFlow.routeLabel}
                tone="warn"
              />
            </div>

            <WorkspaceBulletList
              title="Блокеры стратегии"
              items={strategyBlockers}
              minHeight={0}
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
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr",
                gap: TERMINAL_THEME.compactGap,
                minWidth: 0,
              }}
            >
              <FactCard
                label="Текущая стадия"
                value={surface.actionFlow.stageLabel}
                tone="warn"
              />
              <FactCard
                label="Стадия подтверждения"
                value={surface.manualConfirm.stageLabel}
                tone="warn"
              />
              <FactCard
                label="Разрешённый следующий шаг"
                value={surface.actionFlow.nextAllowedActionLabel}
                tone="neutral"
              />
              <FactCard
                label="Отправка"
                value={surface.manualConfirm.submitLabel}
                tone="warn"
              />
            </div>

            <WorkspaceBulletList
              title="Следующие шаги стратегии"
              items={strategyNextSteps}
              minHeight={0}
            />
          </section>
        </div>
      </section>

      <WorkspaceNoteBlock
        eyebrow="Стратегия / Контекст экрана"
        tone="neutral"
        text="Экран стратегии теперь использует тот же ритм экранного каркаса, что и ранее нормализованные вкладки: полоса сводки сверху, ниже разделение на готовность и жизненный цикл, и отдельный стратегический контур без документного разрастания."
      />
    </section>
  );
}