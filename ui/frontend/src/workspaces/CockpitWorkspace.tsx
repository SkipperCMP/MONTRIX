import type {
  CockpitProjectionCardSurface,
  CockpitProjectionsSurface,
  MarketWorkspaceSurface,
  SystemStatusRailSurface,
} from "../contracts/shell";
import type { ShellTableViewModel } from "../contracts/view-model";
import {
  cardStyle,
  WorkspaceBulletList,
  WorkspaceHeaderBlock,
  WorkspaceMetricCard,
  WorkspaceNoteBlock,
  WorkspaceValueRow,
} from "../shared/ui-primitives";
import { TERMINAL_THEME, UNIFIED_WORKSPACE_PAGE_SHELL } from "../contracts/theme";

const FactCard = WorkspaceMetricCard;
const ValueRow = WorkspaceValueRow;

function projectionCardValue(
  cards: CockpitProjectionCardSurface[],
  label: string,
  fallback = "—",
) {
  return cards.find((card) => card.label === label)?.value ?? fallback;
}

function projectionFacts(cards: CockpitProjectionCardSurface[]) {
  return cards.map((card) => ({
    label: card.label,
    value: card.value,
    tone: card.tone,
  }));
}

function CockpitProjectionSection({
  title,
  primaryReason,
  facts,
  bullets,
}: {
  title: string;
  primaryReason: string;
  facts: Array<{
    label: string;
    value: string;
    tone?: "neutral" | "good" | "warn" | "danger";
  }>;
  bullets: string[];
}) {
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
        eyebrow="Кокпит / Проекция"
        heading={title}
        lead="Единый компактный блок: главная причина сверху, ниже backend-собранные факты и краткие operator-facing bullets без ad hoc пересборки в UI."
      />
      <FactCard label="Главная причина" value={primaryReason} tone="good" />
      <div style={{ display: "grid", gap: TERMINAL_THEME.compactGap, minWidth: 0 }}>
        {facts.map((fact) => (
          <ValueRow
            key={`${title}-${fact.label}`}
            label={fact.label}
            value={fact.value}
            tone={fact.tone}
          />
        ))}
      </div>
      <WorkspaceBulletList title="Контекст" items={bullets} />
    </section>
  );
}

export function CockpitWorkspace({
  marketWorkspace,
  systemStatusRail,
  cockpitProjections,
  positionsTable,
}: {
  marketWorkspace: MarketWorkspaceSurface;
  systemStatusRail: SystemStatusRailSurface;
  cockpitProjections: CockpitProjectionsSurface;
  positionsTable: ShellTableViewModel;
}) {
  void positionsTable;

  const operatorFacts = projectionFacts(cockpitProjections.operator.cards);
  const runtimeFacts = projectionFacts(cockpitProjections.journal.cards);
  const portfolioFacts = projectionFacts(cockpitProjections.portfolio.cards);

  const marketSummary = [
    [
      "Последняя цена",
      projectionCardValue(
        cockpitProjections.market.cards,
        "Последняя цена",
        marketWorkspace.marketSummary[0]?.[1] ?? "—",
      ),
    ],
    [
      "Bid / Ask",
      projectionCardValue(
        cockpitProjections.market.cards,
        "Bid / Ask",
        marketWorkspace.marketSummary[1]?.[1] ?? "—",
      ),
    ],
    [
      "Объём 24ч",
      projectionCardValue(
        cockpitProjections.market.cards,
        "Объём 24ч",
        marketWorkspace.marketSummary[2]?.[1] ?? "—",
      ),
    ],
    ["Статус рынка", cockpitProjections.market.statusLabel],
  ] as const;

  return (
    <section
      style={{
        display: "grid",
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
        <WorkspaceHeaderBlock
          eyebrow="Кокпит / Главный экран"
          heading="Операторский обзор"
          lead="Кокпит оставляет только главное: статус контура, главную причину, следующее действие, краткий рынок, операторский статус и сводку runtime/аккаунта без скрытых исполнительных полномочий."
        />

        <div
          style={{
            display: "grid",
            gridTemplateColumns: UNIFIED_WORKSPACE_PAGE_SHELL.headerSummaryColumns,
            gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
            minWidth: 0,
            alignItems: "stretch",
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
      </section>

      <section
        style={{
          display: "grid",
          gridTemplateColumns: "minmax(0, 1.2fr) minmax(0, 0.8fr)",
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
            minWidth: 0,
          }}
        >
          <WorkspaceHeaderBlock
            eyebrow="Рынок / Краткий контекст"
            heading={marketWorkspace.symbolLine}
            lead="Кокпит держит только краткую рыночную сводку; подробная рыночная поверхность остаётся во вкладке «Рынок»."
            note="Верхний экранный блок остаётся терминальным по характеру: только ритм сводки, без разворачивания таблиц и без документного повествования."
          />

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(4, minmax(0, 1fr))",
              gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
              alignItems: "stretch",
            }}
          >
            {marketSummary.map(([label, value]) => (
              <FactCard key={label} label={label} value={value} tone="neutral" />
            ))}
          </div>
        </section>

        <CockpitProjectionSection
          title="Операторский статус"
          primaryReason={cockpitProjections.operator.primaryReason}
          facts={operatorFacts}
          bullets={cockpitProjections.operator.bullets}
        />
      </section>

      <section
        style={{
          display: "grid",
          gridTemplateColumns: UNIFIED_WORKSPACE_PAGE_SHELL.dualSectionColumns,
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <CockpitProjectionSection
          title="Связь / Аккаунт"
          primaryReason={cockpitProjections.journal.primaryReason}
          facts={runtimeFacts}
          bullets={cockpitProjections.journal.bullets}
        />

        <CockpitProjectionSection
          title="Портфель / Аккаунт"
          primaryReason={cockpitProjections.portfolio.primaryReason}
          facts={portfolioFacts}
          bullets={cockpitProjections.portfolio.bullets}
        />
      </section>

      <WorkspaceNoteBlock
        eyebrow="Кокпит / Контекст экрана"
        tone="neutral"
        text="Кокпит теперь заметно прямее читает backend-owned runtime projections: рынок, оператор, runtime и портфель приходят как готовые summaries без лишней ad hoc пересборки в UI."
      />
    </section>
  );
}