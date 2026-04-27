import type {
  CockpitProjectionCardSurface,
  CockpitProjectionsSurface,
  MarketRowSurface,
  MarketsWorkspaceSurface,
  MarketWorkspaceSurface,
  OperatorMarketStateSurface,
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

function uniqueSymbols(symbols: Array<string | null | undefined>): string[] {
  return Array.from(new Set(symbols.filter((symbol): symbol is string => Boolean(symbol))));
}

function formatNumber(value: number, digits = 2): string {
  return new Intl.NumberFormat("ru-RU", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(value);
}

function formatCompactVolume(value: number): string {
  if (value >= 1_000_000_000) {
    return `${formatNumber(value / 1_000_000_000, 2)}B`;
  }
  if (value >= 1_000_000) {
    return `${formatNumber(value / 1_000_000, 2)}M`;
  }
  return formatNumber(value, 0);
}

function buildOpenMarketRows({
  marketsWorkspace,
  operatorMarketState,
  marketWorkspace,
}: {
  marketsWorkspace: MarketsWorkspaceSurface;
  operatorMarketState: OperatorMarketStateSurface;
  marketWorkspace: MarketWorkspaceSurface;
}): MarketRowSurface[] {
  const rowsBySymbol = new Map(marketsWorkspace.rows.map((row) => [row.symbol, row]));
  const symbols = uniqueSymbols([
    operatorMarketState.selectedSymbol,
    ...operatorMarketState.openSymbols,
    operatorMarketState.primarySymbol,
    marketWorkspace.selectedSymbol,
  ]);

  return symbols
    .map((symbol) => rowsBySymbol.get(symbol))
    .filter((row): row is MarketRowSurface => Boolean(row))
    .slice(0, 6);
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
  marketsWorkspace,
  operatorMarketState,
  systemStatusRail,
  cockpitProjections,
  positionsTable,
  onOpenMarket,
}: {
  marketWorkspace: MarketWorkspaceSurface;
  marketsWorkspace: MarketsWorkspaceSurface;
  operatorMarketState: OperatorMarketStateSurface;
  systemStatusRail: SystemStatusRailSurface;
  cockpitProjections: CockpitProjectionsSurface;
  positionsTable: ShellTableViewModel;
  onOpenMarket?: (symbol: string) => void;
}) {
  void positionsTable;

  const operatorFacts = projectionFacts(cockpitProjections.operator.cards);
  const runtimeFacts = projectionFacts(cockpitProjections.journal.cards);
  const portfolioFacts = projectionFacts(cockpitProjections.portfolio.cards);
  const openMarketRows = buildOpenMarketRows({
    marketsWorkspace,
    operatorMarketState,
    marketWorkspace,
  });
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
  const activeSymbol = operatorMarketState.selectedSymbol ?? marketWorkspace.selectedSymbol ?? "—";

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
          gridTemplateColumns: "minmax(0, 1fr) minmax(0, 1fr)",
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
            heading="Кокпит / Открытые инструменты"
            lead="Кокпит держит только краткую рыночную сводку по открытым инструментам; подробная рыночная поверхность остаётся во вкладке «Рынок»."
            note={`Активный: ${activeSymbol}. Полоса открытых инструментов показывает состояние рабочего пространства, а не позицию, сигнал или торговое намерение.`}
          />

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(4, minmax(0, 1fr))",
              gap: TERMINAL_THEME.compactGap,
              alignItems: "stretch",
            }}
          >
            {marketSummary.map(([label, value]) => (
              <FactCard key={label} label={label} value={value} tone="neutral" />
            ))}
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
              gap: TERMINAL_THEME.compactGap,
              alignItems: "stretch",
            }}
          >
            {openMarketRows.length ? openMarketRows.map((row) => {
              const isActive = row.symbol === activeSymbol;
              const isPrimary = row.symbol === operatorMarketState.primarySymbol;
              return (
                <button
                  key={row.symbol}
                  onClick={() => onOpenMarket?.(row.symbol)}
                  style={{
                    ...cardStyle(),
                    padding: "8px 10px",
                    textAlign: "left",
                    display: "grid",
                    gap: 5,
                    borderColor: isActive ? TERMINAL_THEME.glowBlue : TERMINAL_THEME.shellBorder,
                    boxShadow: isActive ? "0 0 14px rgba(81,135,255,0.16)" : "none",
                    cursor: onOpenMarket ? "pointer" : "default",
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      gap: 8,
                      alignItems: "baseline",
                      minWidth: 0,
                    }}
                  >
                    <strong style={{ fontSize: 13, lineHeight: 1, color: "#ffffff" }}>{row.symbol}</strong>
                    <span
                      style={{
                        fontSize: 9,
                        lineHeight: 1,
                        color: isActive ? TERMINAL_THEME.toneInfo : TERMINAL_THEME.shellMutedText,
                        textTransform: "uppercase",
                      }}
                    >
                      {isActive ? "АКТИВЕН" : isPrimary ? "ОСНОВНОЙ" : "ОТКРЫТ"}
                    </span>
                  </div>
                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 4, minWidth: 0 }}>
                    <ValueRow label="Цена" value={formatNumber(row.lastPrice)} tone="neutral" />
                    <ValueRow
                      label="24ч"
                      value={`${formatNumber(row.priceChangePercent)}%`}
                      tone={row.priceChangePercent >= 0 ? "good" : "danger"}
                    />
                    <ValueRow label="Спред" value={`${formatNumber(row.spreadPct, 3)}%`} tone="neutral" />
                    <ValueRow label="Объём" value={formatCompactVolume(row.quoteVolume)} tone="neutral" />
                  </div>
                  <span
                    style={{
                      color: TERMINAL_THEME.shellMutedText,
                      fontSize: 10,
                      lineHeight: 1,
                      textTransform: "uppercase",
                    }}
                  >
                    Открыть график
                  </span>
                </button>
              );
            }) : (
              <FactCard
                label="Открытые инструменты"
                value="НЕТ РЫНКОВ"
                tone="warn"
              />
            )}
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