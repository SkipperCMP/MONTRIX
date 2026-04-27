import type { MarketChartObservationSurface, SystemStatusRailSurface } from "../contracts/shell";
import {
  cardStyle,
  sectionTitleStyle,
  WorkspaceBulletList,
  WorkspaceHeaderBlock,
  WorkspaceMetricCard,
  WorkspaceNoteBlock,
  WorkspaceSignalBox,
  WorkspaceValueRow,
  toneColor,
} from "../shared/ui-primitives";
import { TERMINAL_THEME, UNIFIED_WORKSPACE_PAGE_SHELL } from "../contracts/theme";

const SummaryCard = WorkspaceMetricCard;
const FactCard = WorkspaceMetricCard;

function DiagnosticsPanel({
  diagnostics,
}: {
  diagnostics: SystemStatusRailSurface["intelligenceDiagnostics"];
}) {
  const reasonRows = [
    ...diagnostics.topBlockers.map((reason) => ({ ...reason, tone: "danger" as const })),
    ...diagnostics.topWarnings.map((reason) => ({ ...reason, tone: "warn" as const })),
  ].slice(0, 5);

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
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "minmax(0, 1fr) auto",
          gap: 6,
          alignItems: "center",
          minWidth: 0,
        }}
      >
        <p style={sectionTitleStyle()}>{diagnostics.title}</p>
        <span
          style={{
            fontSize: TERMINAL_THEME.typeFieldValue,
            fontWeight: 800,
            color: toneColor(diagnostics.statusTone),
            whiteSpace: "nowrap",
          }}
        >
          {diagnostics.statusLabel}
        </span>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(4, minmax(0, 1fr))",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <SummaryCard label="Всего" value={String(diagnostics.totalItems)} tone="neutral" />
        <SummaryCard label="Видимые" value={String(diagnostics.visibleCount)} tone="good" />
        <SummaryCard label="Подавлены" value={String(diagnostics.suppressedCount)} tone="warn" />
        <SummaryCard label="Блок" value={String(diagnostics.blockedCount)} tone="danger" />
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <WorkspaceValueRow
          label="Аудит / Объяснение"
          value={`${diagnostics.auditRecordTotal} / ${diagnostics.explanationFactTotal}`}
          tone="neutral"
        />
        <WorkspaceValueRow
          label="Приоритет / Обзор / Наблюдение"
          value={`${diagnostics.sectionCounts.priority} / ${diagnostics.sectionCounts.review} / ${diagnostics.sectionCounts.watch}`}
          tone="neutral"
        />
      </div>

      <div
        style={{
          maxHeight: UNIFIED_WORKSPACE_PAGE_SHELL.diagnosticsPanelMaxHeight,
          overflowY: "auto",
          overflowX: "hidden",
          display: "grid",
          gap: 3,
          paddingRight: 2,
          minWidth: 0,
        }}
      >
        {reasonRows.length > 0 ? (
          reasonRows.map((reason) => (
            <WorkspaceValueRow
              key={`${reason.kind}-${reason.code}`}
              label={reason.kind === "blocker" ? "Блокер" : "Предупреждение"}
              value={`${reason.code} × ${reason.count}`}
              tone={reason.tone}
            />
          ))
        ) : (
          <WorkspaceSignalBox
            title="Причины"
            value="Нет блокеров / предупреждений"
            detail={diagnostics.detail}
            tone={diagnostics.statusTone}
          />
        )}
      </div>
    </section>
  );
}

function RankedOpportunitiesPanel({
  rankedOpportunities,
  signalSourceReadiness,
  marketContext,
}: {
  rankedOpportunities: SystemStatusRailSurface["rankedOpportunities"];
  signalSourceReadiness: SystemStatusRailSurface["signalSourceReadiness"];
  marketContext: SystemStatusRailSurface["marketContext"];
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
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "minmax(0, 1fr) auto",
          gap: 6,
          alignItems: "center",
          minWidth: 0,
        }}
      >
        <p style={sectionTitleStyle()}>{rankedOpportunities.title}</p>
        <span
          style={{
            fontSize: TERMINAL_THEME.typeFieldValue,
            fontWeight: 800,
            color: toneColor(rankedOpportunities.statusTone),
            whiteSpace: "nowrap",
          }}
        >
          {rankedOpportunities.statusLabel}
        </span>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(3, minmax(0, 1fr))",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <SummaryCard label="Всего" value={String(rankedOpportunities.totalItems)} tone="neutral" />
        <SummaryCard label="Приоритет" value={String(rankedOpportunities.sectionCounts.priority)} tone="good" />
        <SummaryCard label="Блок" value={String(rankedOpportunities.sectionCounts.blocked)} tone="danger" />
      </div>

      <div
        style={{
          maxHeight: UNIFIED_WORKSPACE_PAGE_SHELL.diagnosticsPanelMaxHeight,
          overflowY: "auto",
          overflowX: "hidden",
          display: "grid",
          gap: 3,
          paddingRight: 2,
          minWidth: 0,
        }}
      >
        {rankedOpportunities.items.length > 0 ? (
          rankedOpportunities.items.map((item) => (
            <WorkspaceSignalBox
              key={item.itemId}
              title={`${item.sectionLabel} · ${item.symbol}`}
              value={`${item.scoreLabel} · ${item.bucketLabel}`}
              detail={`${item.stateLabel} · ${item.reasonLabel} · ${item.detail}`}
              tone={item.tone}
            />
          ))
        ) : (
          <WorkspaceSignalBox
            title="Кандидаты"
            value="Нет кандидатов"
            detail={rankedOpportunities.detail}
            tone={rankedOpportunities.statusTone}
          />
        )}
      </div>

      <WorkspaceValueRow
        label="Полномочия"
        value={rankedOpportunities.authorityLabel}
        tone="neutral"
      />

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
        }}
      >
        <WorkspaceValueRow
          label={signalSourceReadiness.title}
          value={`${signalSourceReadiness.statusLabel} · ${signalSourceReadiness.readyCount}/${signalSourceReadiness.waitingCount}/${signalSourceReadiness.blockedCount}/${signalSourceReadiness.researchOnlyCount}`}
          tone={signalSourceReadiness.statusTone}
        />
        <WorkspaceValueRow
          label={marketContext.title}
          value={`${marketContext.regimeLabel} · score ${marketContext.scoreLabel}`}
          tone={marketContext.statusTone}
        />
      </div>
    </section>
  );
}

function FoundationContoursPanel({
  signalObservationRuntime,
  recommendationContract,
  assistedTradingFoundation,
  externalIntelligenceContour,
  venueRegistry,
}: {
  signalObservationRuntime: SystemStatusRailSurface["signalObservationRuntime"];
  recommendationContract: SystemStatusRailSurface["recommendationContract"];
  assistedTradingFoundation: SystemStatusRailSurface["assistedTradingFoundation"];
  externalIntelligenceContour: SystemStatusRailSurface["externalIntelligenceContour"];
  venueRegistry: SystemStatusRailSurface["venueRegistry"];
}) {
  const signalObservationValue = signalObservationRuntime.items[0]
    ? `${signalObservationRuntime.statusLabel} · ${signalObservationRuntime.totalClasses}`
    : signalObservationRuntime.statusLabel;

  const recommendationContractValue = `${recommendationContract.statusLabel} · ${recommendationContract.rulesLabel}`;
  const assistedFoundationValue = `${assistedTradingFoundation.statusLabel} · ${assistedTradingFoundation.rulesLabel}`;

  const externalContourValue = externalIntelligenceContour.items[0]
    ? `${externalIntelligenceContour.statusLabel} · ${externalIntelligenceContour.totalSources}`
    : externalIntelligenceContour.statusLabel;

  const venueRegistryValue = venueRegistry.items[0]
    ? `${venueRegistry.statusLabel} · ${venueRegistry.totalVenues}`
    : venueRegistry.statusLabel;

  return (
    <section
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(5, minmax(0, 1fr))",
        gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
        minWidth: 0,
        alignItems: "start",
      }}
    >
      <WorkspaceSignalBox
        title={signalObservationRuntime.title}
        value={signalObservationValue}
        detail="Только чтение · без сканера, рекомендации и пути ордера."
        tone={signalObservationRuntime.statusTone}
      />
      <WorkspaceSignalBox
        title="Контракт recommendation context"
        value={recommendationContractValue}
        detail="Только чтение · не приказ, не preview, не ордер."
        tone={recommendationContract.statusTone}
      />
      <WorkspaceSignalBox
        title="Контракт assisted trading"
        value={assistedFoundationValue}
        detail="Только чтение · confirm/cancel ещё закрыты."
        tone={assistedTradingFoundation.statusTone}
      />
      <WorkspaceSignalBox
        title={externalIntelligenceContour.title}
        value={externalContourValue}
        detail="Только чтение · без внешней торговой власти."
        tone={externalIntelligenceContour.statusTone}
      />
      <WorkspaceSignalBox
        title={venueRegistry.title}
        value={venueRegistryValue}
        detail="Только чтение · Binance остаётся рабочей биржей."
        tone={venueRegistry.statusTone}
      />
    </section>
  );
}

export function ExplainWorkspace({
  surface,
  marketChartObservation,
}: {
  surface: SystemStatusRailSurface;
  marketChartObservation?: MarketChartObservationSurface;
}) {
  const compactStatusLines = surface.statusLines.slice(0, 5);
  const compactFacts = surface.explainFacts.slice(0, 3);
  const compactPanels = surface.observabilityPanels.slice(0, 1);
  const compactExplainBullets = surface.explainSummary.bullets.slice(0, 3);
  const diagnostics = surface.intelligenceDiagnostics;
  const rankedOpportunities = surface.rankedOpportunities;
  const signalSourceReadiness = surface.signalSourceReadiness;
  const marketContext = surface.marketContext;
  const signalObservationRuntime = surface.signalObservationRuntime;
  const recommendationContract = surface.recommendationContract;
  const assistedTradingFoundation = surface.assistedTradingFoundation;
  const externalIntelligenceContour = surface.externalIntelligenceContour;
  const venueRegistry = surface.venueRegistry;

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
        eyebrow="Объяснение / Рабочий экран"
        heading="Главная причина / Объяснение / Следующее действие"
        lead="Экран объяснения собирает причины разрешения или запрета, ключевые факты и следующее действие оператора в одном read-only месте без скрытых исполнительных полномочий."
        note="Экран объяснения приведён к тому же компактному ритму терминала: единая шапка, общая полоса сводки, парные секции и единое семейство заметок."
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
          gridTemplateColumns: "1.1fr 0.9fr",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
          alignItems: "start",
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
          <p style={sectionTitleStyle()}>Состояние системы</p>
          {compactStatusLines.map((line) => (
            <WorkspaceValueRow
              key={line.label}
              label={line.label}
              value={line.value}
              tone={line.tone}
            />
          ))}

          <WorkspaceBulletList
            title="Сводка explain"
            items={compactExplainBullets}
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
          <p style={sectionTitleStyle()}>Ключевые факты</p>
          {compactFacts.map((fact) => (
            <FactCard
              key={fact.label}
              label={fact.label}
              value={fact.value}
              tone={fact.tone}
            />
          ))}

          <WorkspaceSignalBox
            title={marketChartObservation?.title ?? "График / Наблюдение рынка"}
            value={
              marketChartObservation
                ? `${marketChartObservation.symbol} · ${marketChartObservation.timeframe} · ${marketChartObservation.statusLabel}`
                : "ОЖИДАЕТ ГРАФИК"
            }
            detail={
              marketChartObservation
                ? `${marketChartObservation.candleCount} свечей · C ${marketChartObservation.lastCloseLabel} · диапазон ${marketChartObservation.rangeLabel} · ${marketChartObservation.authorityLabel}`
                : "Explain ждёт первый read-only candles payload из вкладки Рынок; recommendation, action preview и order submit отсутствуют."
            }
            tone={marketChartObservation?.statusTone ?? "warn"}
          />

          {compactPanels.map((panel) => (
            <WorkspaceSignalBox
              key={panel.title}
              title={panel.title}
              value={panel.items[0]?.value ?? "—"}
              detail={panel.items
                .slice(1, 3)
                .map((item) => `${item.label}: ${item.value}`)
                .join(" • ")}
              tone={panel.items[0]?.tone ?? "neutral"}
            />
          ))}
        </section>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1.15fr 0.85fr",
          gap: UNIFIED_WORKSPACE_PAGE_SHELL.pageGap,
          minWidth: 0,
          alignItems: "start",
        }}
      >
        <DiagnosticsPanel diagnostics={diagnostics} />

        <RankedOpportunitiesPanel
          rankedOpportunities={rankedOpportunities}
          signalSourceReadiness={signalSourceReadiness}
          marketContext={marketContext}
        />
      </div>

      <FoundationContoursPanel
        signalObservationRuntime={signalObservationRuntime}
        recommendationContract={recommendationContract}
        assistedTradingFoundation={assistedTradingFoundation}
        externalIntelligenceContour={externalIntelligenceContour}
        venueRegistry={venueRegistry}
      />

      <WorkspaceNoteBlock
        eyebrow="Объяснение / Контекст экрана"
        tone="neutral"
        text="Экран объяснения приведён к тому же ритму типографики и отступов: компактная сводка сверху, затем разделение на объяснение и статус, и отдельный блок следующего действия без локального визуального дрейфа."
      />
    </section>
  );
}