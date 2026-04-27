from __future__ import annotations

from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "ui" / "frontend"
DOCS = ROOT / "docs"
SCRIPTS = ROOT / "scripts"


def test_frontend_core_files_exist() -> None:
    required_files = [
        FRONTEND / "package.json",
        FRONTEND / "tsconfig.json",
        FRONTEND / "vite.config.ts",
        FRONTEND / "index.html",
        FRONTEND / "src" / "main.tsx",
        FRONTEND / "src" / "app" / "App.tsx",
        FRONTEND / "src" / "contracts" / "shell.ts",
        FRONTEND / "src" / "contracts" / "view-model.ts",
        FRONTEND / "src" / "contracts" / "layout.ts",
        FRONTEND / "src" / "contracts" / "theme.ts",
        FRONTEND / "src" / "shared" / "demo-shell-data.ts",
        FRONTEND / "src" / "shared" / "runtime-shell-data.ts",
        FRONTEND / "src" / "shared" / "build-shell-view-model.ts",
        FRONTEND / "src" / "shared" / "ui-primitives.ts",
        FRONTEND / "src" / "shared" / "TableCard.tsx",
        FRONTEND / "src" / "widgets" / "TopStrip.tsx",
        FRONTEND / "src" / "widgets" / "SidebarNav.tsx",
        FRONTEND / "src" / "widgets" / "SystemStatusRail.tsx",
        FRONTEND / "src" / "workspaces" / "CockpitWorkspace.tsx",
        FRONTEND / "src" / "workspaces" / "MarketWorkspace.tsx",
        FRONTEND / "src" / "workspaces" / "MarketsWorkspace.tsx",
        FRONTEND / "src" / "workspaces" / "StrategyWorkspace.tsx",
        FRONTEND / "src" / "workspaces" / "WorkspacePageView.tsx",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required_files if not path.is_file()]
    assert not missing, f"Отсутствуют frontend-файлы: {missing}"


def test_frontend_package_has_required_scripts() -> None:
    package_json = json.loads((FRONTEND / "package.json").read_text(encoding="utf-8"))
    scripts = package_json.get("scripts", {})

    assert scripts.get("dev") == "vite"
    assert scripts.get("build") == "vite build"
    assert scripts.get("preview") == "vite preview"


def test_index_html_mount_contract() -> None:
    text = (FRONTEND / "index.html").read_text(encoding="utf-8")

    assert '<div id="root"></div>' in text
    assert "/src/main.tsx" in text
    assert "MONTRIX Terminal" in text


def test_main_mounts_app_component() -> None:
    text = (FRONTEND / "src" / "main.tsx").read_text(encoding="utf-8")
    assert "createRoot" in text
    assert "App" in text
    assert "root" in text


def test_app_is_composition_layer() -> None:
    text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")

    assert "export default function App" in text
    assert "useState" in text
    assert "useEffect" in text
    assert "buildRuntimeShellSurfaces" in text
    assert "buildBootstrapShellSurfaces" in text
    assert "TopStrip" in text
    assert "SidebarNav" in text
    assert "WorkspacePageView" in text
    assert "SystemStatusRail" in text
    assert "pageUsesRightRail" in text
    assert "pageUsesSplitMainRows" in text
    assert "buildShellViewModel" in text
    assert "viewModel" in text
    assert "activeNavKey" in text
    assert "OPERATOR_COCKPIT_LAYOUT" in text
    assert "TERMINAL_THEME" in text


def test_frontend_terminal_shell_contract_is_explicit() -> None:
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    top_strip_text = (FRONTEND / "src" / "widgets" / "TopStrip.tsx").read_text(encoding="utf-8")
    sidebar_text = (FRONTEND / "src" / "widgets" / "SidebarNav.tsx").read_text(encoding="utf-8")
    market_text = (FRONTEND / "src" / "workspaces" / "MarketWorkspace.tsx").read_text(encoding="utf-8")
    strategy_text = (FRONTEND / "src" / "workspaces" / "StrategyWorkspace.tsx").read_text(encoding="utf-8")
    rail_text = (FRONTEND / "src" / "widgets" / "SystemStatusRail.tsx").read_text(encoding="utf-8")
    data_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")

    shell_text = "\n".join([app_text, top_strip_text, sidebar_text, market_text, strategy_text, rail_text, data_text])

    assert "MONTRIX" in shell_text
    assert "Кокпит" in shell_text
    assert "Рынок" in shell_text
    assert "Портфель" in shell_text
    assert "Стратегия" in shell_text
    assert "Объяснение" in shell_text
    assert "Журнал" in shell_text
    assert "Рынки" in shell_text
    assert "Rocket + 2 Anchors" in shell_text
    assert "Binance Spot" in shell_text
    assert "Стратегия / Workspace" in shell_text
    assert "События стратегии" in shell_text


def test_frontend_shell_sections_exist() -> None:
    cockpit_text = (FRONTEND / "src" / "workspaces" / "CockpitWorkspace.tsx").read_text(encoding="utf-8")
    market_text = (FRONTEND / "src" / "workspaces" / "MarketWorkspace.tsx").read_text(encoding="utf-8")
    strategy_text = (FRONTEND / "src" / "workspaces" / "StrategyWorkspace.tsx").read_text(encoding="utf-8")
    rail_text = (FRONTEND / "src" / "widgets" / "SystemStatusRail.tsx").read_text(encoding="utf-8")
    top_strip_text = (FRONTEND / "src" / "widgets" / "TopStrip.tsx").read_text(encoding="utf-8")
    data_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    shell_text = "\n".join([cockpit_text, market_text, strategy_text, rail_text, top_strip_text, data_text])

    expected_markers = [
        "Кокпит / Главный экран",
        "Операторский обзор",
        "Рынок / Краткий контекст",
        "Операторский статус",
        "Связь / Аккаунт",
        "Ключевые факты",
        "Рынок / Workspace",
        "Стратегия / Workspace",
        "Готовность / Сводка",
        "Жизненный цикл / Дальше",
        "Запрос оператора",
        "Блокеры запроса",
        "Следующие шаги запроса",
        "Путь действия оператора",
        "Текущая стадия",
        "Разрешённый следующий шаг",
        "Блокеры пути действия",
        "Следующие шаги пути действия",
        "Ручное подтверждение",
        "Блокеры подтверждения",
        "Следующие шаги подтверждения",
        "Состояние системы",
        "Почему вход разрешён / запрещён",
        "Журнал",
        "БЕЗОПАСНЫЙ РЕЖИМ",
        "ЗАПУСК",
        "СТОП",
        "Статус контура",
        "Внимание оператора",
        "Свежесть / деградация",
        "Следующее действие",
        'variant: "compactRail"',
    ]

    missing = [marker for marker in expected_markers if marker not in shell_text]
    assert not missing, f"Отсутствуют секции shell: {missing}"


def test_positions_trades_and_strategy_events_tables_are_wired() -> None:
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    page_view_text = (FRONTEND / "src" / "workspaces" / "WorkspacePageView.tsx").read_text(encoding="utf-8")
    builder_text = (FRONTEND / "src" / "shared" / "build-shell-view-model.ts").read_text(encoding="utf-8")

    assert "WorkspacePageView" in app_text
    assert "positionsTable" in page_view_text
    assert "tradesTable" in page_view_text
    assert "strategyEventsTable" in page_view_text
    assert 'activePage === "portfolio"' in page_view_text
    assert 'activePage === "journal"' in page_view_text
    assert 'activePage === "market"' in page_view_text
    assert "MarketWorkspace" in page_view_text
    assert "compactMarket" in page_view_text

    assert 'title: "Позиции"' in builder_text
    assert 'title: "Сделки / События"' in builder_text
    assert 'title: "События стратегии"' in builder_text


def test_workspace_page_view_is_canonical_page_composition_layer() -> None:
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    page_view_text = (FRONTEND / "src" / "workspaces" / "WorkspacePageView.tsx").read_text(encoding="utf-8")
    markets_workspace_text = (
        FRONTEND / "src" / "workspaces" / "MarketsWorkspace.tsx"
    ).read_text(encoding="utf-8")

    assert "WorkspacePageView" in app_text
    assert "pageUsesRightRail" in app_text
    assert "pageUsesSplitMainRows" in app_text

    assert "export function WorkspacePageView" in page_view_text
    assert "activePage" in page_view_text
    assert "ShellViewModel" in page_view_text
    assert "MarketWorkspace" in page_view_text
    assert "MarketsWorkspace" in page_view_text
    assert "Показать выбранный в таблице" in markets_workspace_text
    assert "Последнее обновление" in markets_workspace_text
    assert "Ликвидные" in markets_workspace_text
    assert "Узкий спред" in markets_workspace_text
    assert "Скальпинг" in markets_workspace_text
    assert "Список наблюдения" in markets_workspace_text
    assert "Сохранить фильтр" in markets_workspace_text
    assert "Удалить фильтр" in markets_workspace_text
    assert "Только список наблюдения" in markets_workspace_text
    assert "Добавить в список наблюдения" in markets_workspace_text
    assert "Сделать основным" in markets_workspace_text
    assert "Основной инструмент" in markets_workspace_text
    assert "operatorMarketState" in markets_workspace_text
    assert "onSetPrimarySymbol" in page_view_text
    assert "onSetSelectedSymbol" in page_view_text
    assert "onSetWatchSymbols" in page_view_text
    assert "CockpitWorkspace" in page_view_text
    assert "PortfolioWorkspace" in page_view_text
    assert "StrategyWorkspace" in page_view_text
    assert "ExplainWorkspace" in page_view_text
    assert "JournalWorkspace" in page_view_text


def test_documented_validation_viewport_baseline_is_fixed_for_current_shell_line() -> None:
    layout_text = (FRONTEND / "src" / "contracts" / "layout.ts").read_text(encoding="utf-8")
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    markets_text = (FRONTEND / "src" / "workspaces" / "MarketsWorkspace.tsx").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "validationViewportWidth: 1535" in layout_text
    assert "validationViewportHeight: 735" in layout_text
    assert 'appViewportHeight: "100vh"' in layout_text
    assert 'appViewportOverflowX: "hidden"' in layout_text
    assert 'appViewportOverflowY: "hidden"' in layout_text
    assert 'shellViewportGuardVersion: "viewport_acceptance_guard_v1"' in layout_text
    assert "marketsTableViewportOffset: 298" in layout_text

    assert 'data-shell-viewport-lock="true"' in app_text
    assert 'minHeight: OPERATOR_COCKPIT_LAYOUT.appViewportHeight' in app_text
    assert 'height: OPERATOR_COCKPIT_LAYOUT.appViewportHeight' in app_text
    assert 'overflowX: OPERATOR_COCKPIT_LAYOUT.appViewportOverflowX' in app_text
    assert 'overflowY: OPERATOR_COCKPIT_LAYOUT.appViewportOverflowY' in app_text
    assert 'data-shell-main-viewport="true"' in app_text
    assert 'overflow: "hidden"' in app_text

    assert 'data-markets-viewport-budget="true"' in markets_text
    assert 'OPERATOR_COCKPIT_LAYOUT.marketsTableViewportOffset' in markets_text
    assert 'OPERATOR_COCKPIT_LAYOUT.appViewportHeight' in markets_text
    assert 'maxHeight: `calc(${OPERATOR_COCKPIT_LAYOUT.appViewportHeight} - ${OPERATOR_COCKPIT_LAYOUT.marketsTableViewportOffset}px)`' in markets_text

    assert "Validation viewport baseline для текущей cockpit-линии" in ui_contract_text
    assert "Code-level viewport acceptance guard для текущей shell-линии" in ui_contract_text
    assert "1535 px" in ui_contract_text
    assert "735 px" in ui_contract_text
    assert "page-level vertical scroll не считается нормой" in ui_contract_text
    assert "local vertical table scroll" in ui_contract_text
    assert "shellViewportGuardVersion" in ui_contract_text
    assert 'data-shell-viewport-lock="true"' in ui_contract_text

    assert "validation viewport baseline `1535 × 735`" in ssot_text
    assert "viewport acceptance guard `1535 × 735` теперь тоже должен удерживаться как code-level layout/shell contract" in ssot_text
    assert "runtime assembly decomposition v1" in ssot_text


def test_documented_visual_normalization_contract_is_fixed_for_current_shell_line() -> None:
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "Visual normalization contract для screen-facing cockpit-линии" in ui_contract_text
    assert "Typography contract" in ui_contract_text
    assert "Spacing and density contract" in ui_contract_text
    assert "Unified component families" in ui_contract_text
    assert "Russian-first visual rule" in ui_contract_text
    assert "Visual drift запрещён как нормальное состояние" in ui_contract_text
    assert "Acceptance правило для дальнейших UI patch'ей" in ui_contract_text
    assert "Technical normalization path" in ui_contract_text
    assert "shared theme tokens" in ui_contract_text
    assert "shared typography scale" in ui_contract_text

    assert "visual normalization contract для текущей terminal-line считается кодово закрытым на уровне foundation/tests" in ssot_text
    assert "screen-facing вкладки используют единый visual contract" in ssot_text
    assert "единый typography rhythm" in ssot_text
    assert "единые card / row / signal / note / table families" in ssot_text
    assert "shared theme tokens для typography / spacing / density" in ssot_text


def test_diagnostics_ui_surface_is_read_only_and_screen_budgeted() -> None:
    contracts_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    theme_text = (FRONTEND / "src" / "contracts" / "theme.ts").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    demo_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    intelligence_surfaces_text = (ROOT / "platform" / "runtime" / "intelligence_surfaces.py").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "type IntelligenceDiagnosticsSurface" in contracts_text
    assert "intelligenceDiagnostics: IntelligenceDiagnosticsSurface" in contracts_text
    assert "diagnosticsPanelMaxHeight" in theme_text
    assert "RuntimeIntelligenceDiagnosticsPayload" in runtime_text
    assert "buildIntelligenceDiagnosticsSurface" in runtime_text
    assert "intelligence_diagnostics" in runtime_text
    assert "Диагностика сигналов" in demo_text
    assert "Диагностика intelligence" not in demo_text
    assert "function DiagnosticsPanel" in explain_text
    assert "surface.intelligenceDiagnostics" in explain_text
    assert "Аудит / Объяснение" in explain_text
    assert "Приоритет / Обзор / Наблюдение" in explain_text
    assert "Предупреждение" in explain_text
    assert "Нет блокеров / предупреждений" in explain_text
    assert "Audit / Explain" not in explain_text
    assert "Priority / Review / Watch" not in explain_text
    assert '"Блокер" : "Warning"' not in explain_text
    assert "Нет blockers / warnings" not in explain_text
    assert "diagnosticsStatusLabel" in runtime_text
    assert "НОРМА" in runtime_text
    assert "ВНИМАНИЕ" in runtime_text
    assert "Сводка здоровья из серверной диагностики" in runtime_text
    assert "источник:" in runtime_text
    assert "· source:" not in runtime_text
    assert "Read-only health summary" not in runtime_text
    assert "backend-owned ranked opportunity diagnostics" not in runtime_text
    assert "Панель диагностики ждёт серверные данные" in demo_text
    assert "Diagnostics surface" not in demo_text
    assert "UNIFIED_WORKSPACE_PAGE_SHELL.diagnosticsPanelMaxHeight" in explain_text
    assert 'overflowY: "auto"' in explain_text
    assert "build_intelligence_diagnostics_surface" in intelligence_surfaces_text
    assert "_intelligence_diagnostics_status_label" in runtime_service_text
    assert 'title="Диагностика сигналов"' in runtime_service_text
    assert 'status=_intelligence_diagnostics_status_label(diagnostics.get("health_status"))' in runtime_service_text
    assert "items=" not in runtime_service_text
    assert "visible=" not in runtime_service_text
    assert "suppressed=" not in runtime_service_text
    assert 'payload.update(build_intelligence_runtime_surfaces(payload))' in runtime_service_text
    assert "Diagnostics UI Surface v1" in ui_contract_text
    assert "Diagnostics UI surface" in architecture_text
    assert "diagnostics ui surface v1" in ssot_text
    assert "diagnostics ui russian-first validation v1" in ssot_text
    assert "без новой top-level вкладки" in ssot_text
    assert "Diagnostics UI Russian-first validation v1" in ui_contract_text
    assert "Journal diagnostics Russian-first follow-up v1" in ui_contract_text
    assert "raw `GREEN / YELLOW / RED`" in ui_contract_text
    assert "Диагностика сигналов" in ui_contract_text
    assert "journal diagnostics russian-first follow-up v1" in ssot_text


def test_ranked_surface_decision_compact_ui_followup_is_read_only() -> None:
    contracts_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    demo_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    intelligence_surfaces_text = (ROOT / "platform" / "runtime" / "intelligence_surfaces.py").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    intelligence_text = (DOCS / "INTELLIGENCE_FRAMEWORK.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "type RankedOpportunitiesSurface" in contracts_text
    assert "rankedOpportunities: RankedOpportunitiesSurface" in contracts_text
    assert "RuntimeRankedOpportunityPayload" in runtime_text
    assert "buildRankedOpportunitiesSurface" in runtime_text
    assert "ranked_opportunities" in runtime_text
    assert "Очередь внимания" in demo_text
    assert "rankedOpportunities.title" in explain_text
    assert "surface.rankedOpportunities" in explain_text
    assert "Нет кандидатов" in explain_text
    assert "Нет ranked candidates" not in explain_text
    assert "Диагностика intelligence" not in explain_text
    assert "build_ranked_opportunity_surface" in intelligence_surfaces_text
    assert 'payload.update(build_intelligence_runtime_surfaces(payload))' in runtime_service_text
    assert '"authority": "none"' in intelligence_surfaces_text
    assert '"execution_authority": "none"' in intelligence_surfaces_text
    assert '"order_submit": None' in intelligence_surfaces_text
    assert "Compact Ranked Explain Surface v1" in intelligence_text
    assert "Compact ranked explain surface" in architecture_text
    assert "Compact Ranked Explain Surface v1" in ui_contract_text
    assert "compact ranked explain surface — ✅ foundation closed in `v0.4.18`" in roadmap_text
    assert "compact ranked explain surface v1" in ssot_text
    assert "без recommendation, action preview, scanner worker, UI command path, order submit или execution authority" in ssot_text


def test_intelligence_runtime_surface_boundary_v1_is_explicit() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    intelligence_surfaces_text = (ROOT / "platform" / "runtime" / "intelligence_surfaces.py").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    intelligence_text = (DOCS / "INTELLIGENCE_FRAMEWORK.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "from platform.runtime.intelligence_surfaces import build_intelligence_runtime_surfaces" in runtime_service_text
    assert "modules.intelligence.explanation.service" not in runtime_service_text
    assert "def build_intelligence_runtime_surfaces" in intelligence_surfaces_text
    assert '"ranked_opportunities": build_ranked_opportunity_surface()' in intelligence_surfaces_text
    assert '"intelligence_diagnostics": build_intelligence_diagnostics_surface()' in intelligence_surfaces_text
    assert "RankedOpportunityReadModelService" in intelligence_surfaces_text
    assert "IntelligenceDiagnosticsService" in intelligence_surfaces_text
    assert 'payload.update(build_intelligence_runtime_surfaces(payload))' in runtime_service_text
    assert 'payload["ranked_opportunities"] = build_ranked_opportunity_surface()' not in runtime_service_text
    assert 'payload["intelligence_diagnostics"] = build_intelligence_diagnostics_surface()' not in runtime_service_text
    assert "Intelligence Runtime Surface Boundary v1" in architecture_text
    assert "Intelligence Runtime Surface Boundary v1" in intelligence_text
    assert "Intelligence Runtime Surface Boundary v1" in ui_contract_text
    assert "intelligence runtime surface boundary — ✅ foundation closed in `v0.4.19`" in roadmap_text
    assert "intelligence runtime surface boundary v1" in ssot_text
    assert "не меняя runtime API payload shape" in ssot_text


def test_time_sync_guard_repair_assistant_v1_is_explicit() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    binance_service_text = (ROOT / "modules" / "market" / "integrations" / "service.py").read_text(encoding="utf-8")
    binance_models_text = (ROOT / "modules" / "market" / "integrations" / "models.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    repair_script_text = (SCRIPTS / "repair_time_sync_windows.ps1").read_text(encoding="utf-8")
    binance_first_text = (DOCS / "BINANCE_FIRST.md").read_text(encoding="utf-8")
    real_execution_text = (DOCS / "REAL_EXECUTION.md").read_text(encoding="utf-8")
    observability_text = (DOCS / "OBSERVABILITY_AND_DIAGNOSTICS.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "max_allowed_offset_ms" in binance_models_text
    assert "absolute_offset_ms" in binance_models_text
    assert "repair_required" in binance_models_text
    assert "repair_command" in binance_models_text
    assert "TIME_SYNC_REPAIR_COMMAND" in binance_service_text
    assert "repair_time_sync_windows.ps1" in binance_service_text
    assert "repair_required=repair_required" in binance_service_text
    assert "repair_requires_admin=True" in binance_service_text
    assert '"repair_command": r"powershell -ExecutionPolicy Bypass -File scripts\\repair_time_sync_windows.ps1"' in runtime_service_text
    assert "max_allowed_offset_ms" in runtime_text
    assert "repair_hint" in runtime_text
    assert "ОШИБКА /" in runtime_text
    assert "#Requires -RunAsAdministrator" in repair_script_text
    assert "w32tm /query /status" in repair_script_text
    assert 'w32tm /config "/manualpeerlist:$peerList" /syncfromflags:manual /reliable:no /update' in repair_script_text
    assert "w32tm /resync /rediscover" in repair_script_text
    assert "w32tm /stripchart /computer:time.google.com /samples:5 /dataonly" in repair_script_text
    assert "Time Sync Guard & Repair Assistant v1" in binance_first_text
    assert "Time Sync Guard & Repair Assistant v1" in real_execution_text
    assert "Time Sync Guard Diagnostics v1" in observability_text
    assert "Time Sync Guard & Repair Assistant v1" in ui_contract_text
    assert "time sync guard & repair assistant — ✅ foundation closed in `v0.4.20`" in roadmap_text
    assert "time sync guard repair assistant v1" in ssot_text
    assert "hidden OS mutation" in ssot_text
    assert "automatic REAL start" in ssot_text


def test_signal_source_readiness_surface_v1_is_read_only() -> None:
    contracts_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    demo_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    intelligence_surfaces_text = (ROOT / "platform" / "runtime" / "intelligence_surfaces.py").read_text(encoding="utf-8")
    signal_models_text = (ROOT / "modules" / "signals" / "application" / "models.py").read_text(encoding="utf-8")
    signal_service_text = (ROOT / "modules" / "signals" / "application" / "service.py").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    intelligence_text = (DOCS / "INTELLIGENCE_FRAMEWORK.md").read_text(encoding="utf-8")
    observability_text = (DOCS / "OBSERVABILITY_AND_DIAGNOSTICS.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "type SignalSourceReadinessSurface" in contracts_text
    assert "signalSourceReadiness: SignalSourceReadinessSurface" in contracts_text
    assert "RuntimeSignalSourceReadinessPayload" in runtime_text
    assert "buildSignalSourceReadinessSurface" in runtime_text
    assert "signal_source_readiness" in runtime_text
    assert "Готовность источников сигналов" in demo_text
    assert "surface.signalSourceReadiness" in explain_text
    assert "signalSourceReadiness.title" in explain_text
    assert "SignalSourceReadinessResult" in signal_models_text
    assert "SignalSourceReadinessService" in signal_service_text
    assert "build_signal_source_readiness_surface" in intelligence_surfaces_text
    assert '"signal_source_readiness": build_signal_source_readiness_surface(runtime_context)' in intelligence_surfaces_text
    assert '"market_context": build_market_context_surface(runtime_context)' in intelligence_surfaces_text
    assert "Signal Source Readiness Surface v1" in architecture_text
    assert "Signal Source Readiness Surface v1" in intelligence_text
    assert "Signal Source Readiness Diagnostics v1" in observability_text
    assert "Signal Source Readiness Surface v1" in ui_contract_text
    assert "signal source readiness surface — ✅ foundation closed in `v0.4.21`" in roadmap_text
    assert "signal source readiness surface v1" in ssot_text
    assert "без запуска scanner worker, signal ingestion runtime, recommendation, action preview, UI command path или execution authority" in ssot_text


def test_assisted_trading_foundation_contract_v1_opens_05x_without_command_authority() -> None:
    operator_models_text = (ROOT / "modules" / "operator" / "application" / "models.py").read_text(encoding="utf-8")
    operator_service_text = (ROOT / "modules" / "operator" / "application" / "service.py").read_text(encoding="utf-8")
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    shell_contract_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    demo_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    real_execution_text = (DOCS / "REAL_EXECUTION.md").read_text(encoding="utf-8")
    observability_text = (DOCS / "OBSERVABILITY_AND_DIAGNOSTICS.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "class AssistedTradingFoundationContract" in operator_models_text
    assert "class AssistedTradingFoundationResult" in operator_models_text
    assert "class AssistedTradingFoundationService" in operator_service_text
    assert "def build_foundation_contract" in operator_service_text
    assert "assisted_stage_is_contract_only" in operator_service_text
    assert "assisted_submit_forbidden_in_foundation" in operator_service_text
    assert "build_assisted_trading_foundation_surface" in runtime_service_text
    assert 'payload["assisted_trading_foundation"] = build_assisted_trading_foundation_surface()' in runtime_service_text
    assert "type AssistedTradingFoundationSurface" in shell_contract_text
    assert "assistedTradingFoundation: AssistedTradingFoundationSurface" in shell_contract_text
    assert "type RuntimeAssistedTradingFoundationPayload" in runtime_text
    assert "buildAssistedTradingFoundationSurface" in runtime_text
    assert "assistedTradingFoundation," in runtime_text
    assert "assistedTradingFoundation" in demo_text
    assert "assistedTradingFoundation={assistedTradingFoundation}" in explain_text
    assert "Контракт assisted trading" in explain_text
    assert "confirm/cancel ещё закрыты" in explain_text
    assert "Assisted Trading Foundation Contract v1" in architecture_text
    assert "Assisted Trading Foundation Contract v1" in real_execution_text
    assert "Assisted Trading Foundation Diagnostics v1" in observability_text
    assert "Assisted Trading Foundation Contract v1" in ui_contract_text
    assert "assisted trading foundation contract — ✅ foundation opened in `v0.5.0`" in roadmap_text
    assert "0.5.x — Assisted Trading" in ssot_text
    assert "confirm/cancel/submit остаются закрыты" in ssot_text
    assert "order submit, UI command path или execution authority" in ssot_text


def test_recommendation_contracts_and_04x_closure_v1_are_read_only() -> None:
    models_text = (ROOT / "modules" / "intelligence" / "explanation" / "models.py").read_text(encoding="utf-8")
    service_text = (ROOT / "modules" / "intelligence" / "explanation" / "service.py").read_text(encoding="utf-8")
    intelligence_surfaces_text = (ROOT / "platform" / "runtime" / "intelligence_surfaces.py").read_text(encoding="utf-8")
    shell_contract_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    demo_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    intelligence_text = (DOCS / "INTELLIGENCE_FRAMEWORK.md").read_text(encoding="utf-8")
    observability_text = (DOCS / "OBSERVABILITY_AND_DIAGNOSTICS.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "class RecommendationContextContract" in models_text
    assert "class RecommendationContextContractResult" in models_text
    assert "class RecommendationContextContractService" in service_text
    assert "def build_read_only_contract" in service_text
    assert "recommendation_context_is_not_order" in service_text
    assert "RECOMMENDATION_CONTEXT_NOT_TRADING_PERMISSION" in service_text
    assert "build_recommendation_contract_surface" in intelligence_surfaces_text
    assert '"recommendation_contracts": build_recommendation_contract_surface()' in intelligence_surfaces_text
    assert "recommendationContract: RecommendationContractSurface" in shell_contract_text
    assert "type RuntimeRecommendationContractPayload" in runtime_text
    assert "buildRecommendationContractSurface" in runtime_text
    assert "recommendationContract," in runtime_text
    assert "recommendationContract" in demo_text
    assert "recommendationContract={recommendationContract}" in explain_text
    assert "Контракт recommendation context" in explain_text
    assert "не приказ, не preview, не ордер" in explain_text
    assert "Recommendation Contracts & 0.4.x Closure v1" in architecture_text
    assert "Recommendation Contracts & 0.4.x Closure v1" in intelligence_text
    assert "Recommendation Contracts Diagnostics v1" in observability_text
    assert "Recommendation Contracts & 0.4.x Closure v1" in ui_contract_text
    assert "recommendation contracts — ✅ foundation closed in `v0.4.28`" in roadmap_text
    assert "0.4.x — Intelligence & Signal Foundation — closed" in ssot_text
    assert "recommendation context ≠ order submit" in ssot_text
    assert "Next: `v0.5.0 — Assisted Trading Foundation v1`" in ssot_text


def test_signal_observation_intake_binding_v1_is_read_only() -> None:
    signal_models_text = (ROOT / "modules" / "signals" / "application" / "models.py").read_text(encoding="utf-8")
    signal_service_text = (ROOT / "modules" / "signals" / "application" / "service.py").read_text(encoding="utf-8")
    intelligence_surfaces_text = (ROOT / "platform" / "runtime" / "intelligence_surfaces.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    intelligence_text = (DOCS / "INTELLIGENCE_FRAMEWORK.md").read_text(encoding="utf-8")
    observability_text = (DOCS / "OBSERVABILITY_AND_DIAGNOSTICS.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")
    canonical_docs_test = (ROOT / "tests" / "contract" / "test_canonical_docs.py").read_text(encoding="utf-8")
    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")

    assert "current_intake: SignalIntakeResult | None" in signal_models_text
    assert "accepted_count: int = 0" in signal_models_text
    assert "def build_market_observation_intake" in signal_service_text
    assert "SignalIntakeService().ingest(observation)" in signal_service_text
    assert "NO_SCANNER_WORKER" in signal_service_text
    assert "NO_RECOMMENDATION_CONTRACT" in signal_service_text
    assert "build_signal_observation_runtime_surface(runtime_context)" in intelligence_surfaces_text
    assert "build_market_observation_intake" in intelligence_surfaces_text
    assert "current_intake" in runtime_text
    assert "SIGNAL INTAKE / СЕРВЕР" in runtime_text
    assert "Signal Observation Intake Binding v1" in architecture_text
    assert "Signal Observation Intake Binding v1" in intelligence_text
    assert "Signal Observation Intake Diagnostics v1" in observability_text
    assert "Signal Observation Intake Binding v1" in ui_contract_text
    assert "signal observation intake binding — ✅ foundation closed in `v0.4.27`" in roadmap_text
    assert "signal observation intake binding v1" in ssot_text
    assert "bounded market-derived observation через `SignalIntakeService`" in ssot_text
    assert "docs/STRATEGY_CATALOG.md" in canonical_docs_test
    assert "test_canonical_document_count_is_13" in canonical_docs_test
    assert "- **12 документов в каталоге `docs/`**" in readme_text


def test_market_chart_observation_explain_binding_v1_is_read_only() -> None:
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    shell_contract_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    page_view_text = (FRONTEND / "src" / "workspaces" / "WorkspacePageView.tsx").read_text(encoding="utf-8")
    market_workspace_text = (FRONTEND / "src" / "workspaces" / "MarketWorkspace.tsx").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    intelligence_text = (DOCS / "INTELLIGENCE_FRAMEWORK.md").read_text(encoding="utf-8")
    observability_text = (DOCS / "OBSERVABILITY_AND_DIAGNOSTICS.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "type MarketChartObservationSurface" in shell_contract_text
    assert "marketChartObservation" in app_text
    assert "buildInitialMarketChartObservation" in app_text
    assert "setMarketChartObservation" in app_text
    assert "onChartObservationChange={setMarketChartObservation}" in app_text
    assert "onChartObservationChange?: (observation: MarketChartObservationSurface) => void" in page_view_text
    assert "marketChartObservation={marketChartObservation}" in page_view_text
    assert "onChartObservationChange={onChartObservationChange}" in page_view_text
    assert "buildMarketChartObservation" in market_workspace_text
    assert "onChartObservationChange?.(buildMarketChartObservation" in market_workspace_text
    assert "График / Наблюдение рынка" in explain_text
    assert "recommendation, action preview и order submit отсутствуют" in explain_text
    assert "Market Chart → Observation Explain Binding v1" in architecture_text
    assert "Market Chart → Observation Explain Binding v1" in intelligence_text
    assert "Market Chart Observation Diagnostics v1" in observability_text
    assert "Market Chart → Observation Explain Binding v1" in ui_contract_text
    assert "market chart observation explain binding — ✅ foundation closed in `v0.4.26`" in roadmap_text
    assert "market chart observation explain binding v1" in ssot_text
    assert "не создаёт сигнал, recommendation, action preview, order submit" in ssot_text


def test_cockpit_open_instruments_strip_v1_is_read_only_workspace_state() -> None:
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    shell_contract_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    demo_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    page_view_text = (FRONTEND / "src" / "workspaces" / "WorkspacePageView.tsx").read_text(encoding="utf-8")
    cockpit_text = (FRONTEND / "src" / "workspaces" / "CockpitWorkspace.tsx").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    observability_text = (DOCS / "OBSERVABILITY_AND_DIAGNOSTICS.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "openSymbols: string[]" in shell_contract_text
    assert "OPEN_SYMBOLS_STORAGE_KEY" in app_text
    assert "function readStoredOpenSymbols" in app_text
    assert "function normalizeOpenSymbols" in app_text
    assert "const openSymbols = addOpenSymbol(current.openSymbols, symbol)" in app_text
    assert 'window.localStorage.setItem(OPEN_SYMBOLS_STORAGE_KEY, JSON.stringify(operatorMarketState.openSymbols))' in app_text
    assert 'openSymbols: ["BTCUSDT"]' in demo_text
    assert "openSymbols: snapshot.primary_symbol ? [snapshot.primary_symbol] : []" in runtime_text
    assert "operatorMarketState={viewModel.operatorMarketState}" in page_view_text
    assert "marketsWorkspace={viewModel.marketsWorkspace}" in page_view_text
    assert "onOpenMarket={onOpenMarket}" in page_view_text
    assert "function buildOpenMarketRows" in cockpit_text
    assert "Кокпит / Открытые инструменты" in cockpit_text
    assert "Открыть график" in cockpit_text
    assert "onOpenMarket?.(row.symbol)" in cockpit_text
    assert "BUY" not in cockpit_text
    assert "SELL" not in cockpit_text
    assert "Cockpit Open Instruments Strip v1" in architecture_text
    assert "Cockpit Open Instruments Diagnostics v1" in observability_text
    assert "Cockpit Open Instruments Strip v1" in ui_contract_text
    assert "cockpit open instruments strip — ✅ foundation closed in `v0.4.25`" in roadmap_text
    assert "cockpit open instruments strip v1" in ssot_text
    assert "не создаёт позицию, сигнал, recommendation, action preview, order submit" in ssot_text


def test_primary_market_live_candles_route_returns_payload_level_degraded_state() -> None:
    api_text = (ROOT / "apps" / "api" / "main.py").read_text(encoding="utf-8")

    assert 'parsed_url.path == "/api/runtime/binance-market-candles"' in api_text
    assert "collect_ui_klines_payload" in api_text
    assert "self._write_json(200, payload)" in api_text
    assert 'self._write_json(200 if payload.get("status") == "ready" else 503, payload)' not in api_text


def test_primary_market_live_candles_surface_v1_is_read_only() -> None:
    api_text = (ROOT / "apps" / "api" / "main.py").read_text(encoding="utf-8")
    binance_service_text = (ROOT / "modules" / "market" / "integrations" / "service.py").read_text(encoding="utf-8")
    contracts_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    demo_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    market_workspace_text = (FRONTEND / "src" / "workspaces" / "MarketWorkspace.tsx").read_text(encoding="utf-8")
    view_model_text = (FRONTEND / "src" / "shared" / "build-shell-view-model.ts").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    binance_first_text = (DOCS / "BINANCE_FIRST.md").read_text(encoding="utf-8")
    observability_text = (DOCS / "OBSERVABILITY_AND_DIAGNOSTICS.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "/api/runtime/binance-market-candles" in api_text
    assert "/api/v3/uiKlines" in binance_service_text
    assert "SUPPORTED_UI_KLINE_INTERVALS" in binance_service_text
    assert "collect_ui_klines_payload" in binance_service_text
    assert "type MarketCandleSurface" in contracts_text
    assert "candles: MarketCandleSurface[]" in contracts_text
    assert "MARKET_CANDLES" in demo_text
    assert "fetch(`/api/runtime/binance-market-candles?${query.toString()}`)" in market_workspace_text
    assert "Array.from({ length: 42 })" not in market_workspace_text
    assert "setActiveTimeframe(tf)" in market_workspace_text
    assert "selectedSymbol: focusedMarket.symbol" in view_model_text
    assert "Primary Market Live Candles Surface v1" in architecture_text
    assert "Primary Market Live Candles Surface v1" in binance_first_text
    assert "Primary Market Live Candles Diagnostics v1" in observability_text
    assert "Primary Market Live Candles Surface v1" in ui_contract_text
    assert "primary market live candles surface — ✅ foundation closed in `v0.4.24`" in roadmap_text
    assert "primary market live candles surface v1" in ssot_text
    assert "без WebSocket worker, signed user data stream, BUY/SELL, action preview, order submit, UI command path или execution authority" in ssot_text


def test_market_context_layer_v1_is_read_only() -> None:
    contracts_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    demo_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    intelligence_surfaces_text = (ROOT / "platform" / "runtime" / "intelligence_surfaces.py").read_text(encoding="utf-8")
    market_context_models_text = (ROOT / "modules" / "intelligence" / "context" / "models.py").read_text(encoding="utf-8")
    market_context_service_text = (ROOT / "modules" / "intelligence" / "context" / "service.py").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    intelligence_text = (DOCS / "INTELLIGENCE_FRAMEWORK.md").read_text(encoding="utf-8")
    observability_text = (DOCS / "OBSERVABILITY_AND_DIAGNOSTICS.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "type MarketContextSurface" in contracts_text
    assert "marketContext: MarketContextSurface" in contracts_text
    assert "RuntimeMarketContextPayload" in runtime_text
    assert "buildMarketContextSurface" in runtime_text
    assert "market_context" in runtime_text
    assert "Контекст рынка" in demo_text
    assert "surface.marketContext" in explain_text
    assert "marketContext.title" in explain_text
    assert "MarketContextResult" in market_context_models_text
    assert "MarketContextService" in market_context_service_text
    assert "build_market_context_surface" in intelligence_surfaces_text
    assert '"market_context": build_market_context_surface(runtime_context)' in intelligence_surfaces_text
    assert "Market Context Layer v1" in architecture_text
    assert "Market Context Layer v1" in intelligence_text
    assert "Market Context Layer Diagnostics v1" in observability_text
    assert "Market Context Layer v1" in ui_contract_text
    assert "market context layer — ✅ foundation closed in `v0.4.22`" in roadmap_text
    assert "market context layer v1" in ssot_text
    assert "без scanner worker, signal ingestion runtime, recommendation, action preview, UI command path или execution authority" in ssot_text


def test_documented_intelligence_diagnostics_contract_is_explicit() -> None:
    models_text = (ROOT / "modules" / "intelligence" / "explanation" / "models.py").read_text(encoding="utf-8")
    service_text = (ROOT / "modules" / "intelligence" / "explanation" / "service.py").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    intelligence_text = (DOCS / "INTELLIGENCE_FRAMEWORK.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "IntelligenceDiagnostics" in models_text
    assert "IntelligenceDiagnosticsService" in service_text
    assert "health_status" in models_text
    assert "top_blockers" in models_text
    assert "top_warnings" in models_text
    assert "Intelligence Diagnostics v1" in intelligence_text
    assert "green / yellow / red" in intelligence_text
    assert "Intelligence diagnostics" in architecture_text
    assert "intelligence diagnostics — ✅ foundation closed in `v0.4.13`" in roadmap_text
    assert "intelligence diagnostics v1" in ssot_text
    assert "без recommendation, action preview, scanner worker, UI command path, order submit или execution authority" in ssot_text


def test_documented_adaptive_autonomy_future_contract_is_explicit() -> None:
    real_execution_text = (DOCS / "REAL_EXECUTION.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    invariants_text = (DOCS / "INVARIANTS.md").read_text(encoding="utf-8")
    intelligence_text = (DOCS / "INTELLIGENCE_FRAMEWORK.md").read_text(encoding="utf-8")
    vision_text = (DOCS / "PRODUCT_VISION.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "Future Adaptive Autonomy Contract" in real_execution_text
    assert "explicit bounded adaptive autonomy" in real_execution_text
    assert "Режим по умолчанию остаётся assistive" in real_execution_text
    assert "Full autonomy включается отдельно" in real_execution_text
    assert "Soft stop означает" in real_execution_text
    assert "Hard stop означает" in real_execution_text
    assert "stable strategy/capital/parameter profile" in real_execution_text

    assert "Adaptive autonomy разрешена только как explicit bounded mode" in invariants_text
    assert "капитал перераспределяется только между autonomous strategies" in invariants_text
    assert "manual confirm не требуется только внутри active autonomous mode" in invariants_text

    assert "Future Adaptive Autonomy Target" in roadmap_text
    assert "MONTRIX может сам включать любые стратегии из каталога" in roadmap_text
    assert "может менять любые её параметры" in roadmap_text
    assert "весь доступный капитал" in roadmap_text
    assert "auto-rollback к последнему stable" in roadmap_text

    assert "Adaptive autonomy не равна hidden authority" in intelligence_text
    assert "canonical autonomy authority" in intelligence_text
    assert "operator-visible state" in vision_text
    assert "adaptive autonomy future contract v1" in ssot_text


def test_documented_external_reference_currency_governance_is_explicit() -> None:
    governance_text = (DOCS / "GOVERNANCE.md").read_text(encoding="utf-8")
    vision_text = (DOCS / "PRODUCT_VISION.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    required_sources = [
        "Binance official docs",
        "MoonBot",
        "MoonTrader",
        "TradingView",
        "3Commas",
        "ATAS",
        "Bookmap",
        "Quantower",
        "Bitsgap",
        "Cryptohopper",
        "Coinrule",
        "HaasOnline",
        "Hummingbot",
        "Freqtrade",
        "GoodCrypto / goodcryptoX",
        "Glassnode",
        "CryptoQuant",
        "Kaiko",
        "Coin Metrics",
        "Nansen",
        "Coinglass",
        "Altrady / Coinigy / TabTrader-style terminals",
    ]
    for source in required_sources:
        assert source in governance_text
        assert source in vision_text

    assert "External reference currency governance" in governance_text
    assert "что смотрел" in governance_text
    assert "что из этого следует" in governance_text
    assert "что берём как идею" in governance_text
    assert "что запрещено брать" in governance_text
    assert "почему это безопасно" in governance_text
    assert "MoonBot и MoonTrader" in governance_text
    assert "one-click buy/sell как UI authority path" in vision_text
    assert "webhook signal → order submit без MONTRIX gates" in vision_text
    assert "AI decided → bot executed" in vision_text
    assert "external reference currency governance v1" in ssot_text


def test_documented_shell_growth_governance_keeps_top_level_scope_bounded() -> None:
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    architecture_text = (DOCS / "ARCHITECTURE.md").read_text(encoding="utf-8")
    roadmap_text = (DOCS / "PRODUCT_ROADMAP.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "Shell growth governance" in ui_contract_text
    assert "Текущий canonical top-level shell состоит из 7 вкладок" in ui_contract_text
    assert "Зрелая target-структура допускает 11 top-level вкладок" in ui_contract_text
    assert "Top-level shell раньше времени не расширяется" in ui_contract_text
    assert "Ranked opportunities, intelligence diagnostics, signal fate, explanation inputs и audit trail" in ui_contract_text
    assert "Settings нельзя смешивать с runtime truth" in ui_contract_text

    assert "Shell growth registry foundation" in architecture_text
    assert "screen registry" in architecture_text
    assert "block registry" in architecture_text
    assert "truth layers" in architecture_text
    assert "settings layer" in architecture_text
    assert "layout engine" in architecture_text
    assert "feature flags" in architecture_text

    assert "Shell Growth Policy" in roadmap_text
    assert "Зрелая target-структура главного shell может вырасти до 11 вкладок" in roadmap_text
    assert "не считаются top-level вкладками" in roadmap_text

    assert "shell growth governance v1" in ssot_text
    assert "текущий canonical top-level shell остаётся ограничен 7 вкладками" in ssot_text
    assert "зрелая target-структура shell допускает 11 вкладок" in ssot_text
    assert "top-level shell раньше времени не расширяется" in ssot_text


def test_visual_foundation_tokens_exist_and_shared_primitives_use_them() -> None:
    theme_text = (FRONTEND / "src" / "contracts" / "theme.ts").read_text(encoding="utf-8")
    primitives_text = (FRONTEND / "src" / "shared" / "ui-primitives.ts").read_text(encoding="utf-8")
    sidebar_text = (FRONTEND / "src" / "widgets" / "SidebarNav.tsx").read_text(encoding="utf-8")

    assert 'visualContractVersion: "visual_normalization_v1"' in theme_text
    assert "typePageHeading:" in theme_text
    assert "typePageSubtitle:" in theme_text
    assert "typeSectionEyebrow:" in theme_text
    assert "typeFieldLabel:" in theme_text
    assert "typeFieldValue:" in theme_text
    assert "typeHelper:" in theme_text
    assert "panelPadding:" in theme_text
    assert "compactPanelPadding:" in theme_text
    assert "rowPadding:" in theme_text
    assert "controlHeight:" in theme_text
    assert "compactControlHeight:" in theme_text
    assert "radiusPanel:" in theme_text
    assert "radiusControl:" in theme_text

    assert "TERMINAL_THEME.typeSectionEyebrow" in primitives_text
    assert "TERMINAL_THEME.typePageHeading" in primitives_text
    assert "TERMINAL_THEME.typePageSubtitle" in primitives_text
    assert "TERMINAL_THEME.typeFieldLabel" in primitives_text
    assert "TERMINAL_THEME.typeFieldValue" in primitives_text
    assert "TERMINAL_THEME.typeHelper" in primitives_text
    assert "TERMINAL_THEME.compactPanelPadding" in primitives_text
    assert "TERMINAL_THEME.compactControlHeight" in primitives_text
    assert "TERMINAL_THEME.radiusPanel" in primitives_text
    assert "TERMINAL_THEME.radiusControl" in primitives_text

    assert "Навигационная панель. Рыночный browser вынесен во вкладку «Рынки»." in sidebar_text
    assert "TERMINAL_THEME.compactPanelPadding" in sidebar_text
    assert "TERMINAL_THEME.typeHelper" in sidebar_text


def test_canonical_operator_market_state_is_owned_by_root_shell() -> None:
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    view_model_text = (FRONTEND / "src" / "shared" / "build-shell-view-model.ts").read_text(
        encoding="utf-8"
    )
    markets_workspace_text = (
        FRONTEND / "src" / "workspaces" / "MarketsWorkspace.tsx"
    ).read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "function areSymbolListsEqual" in app_text
    assert "function readStoredWatchSymbols" in app_text
    assert "function readStoredPrimarySymbol" in app_text
    assert "function loadStoredOperatorMarketState" in app_text
    assert "function buildCanonicalOperatorMarketState" in app_text
    assert "const [localOperatorMarketState, setLocalOperatorMarketState]" in app_text
    assert "buildCanonicalOperatorMarketState(" in app_text
    assert 'window.localStorage.setItem(WATCHLIST_STORAGE_KEY, JSON.stringify(operatorMarketState.watchSymbols))' in app_text
    assert 'current.selectedSymbol === symbol && current.source === "local_operator_state"' in app_text
    assert "areSymbolListsEqual(current.watchSymbols, symbols)" in app_text

    assert "operatorMarketState: input.operatorMarketState" in view_model_text
    assert "input.operatorMarketState.selectedSymbol" in view_model_text

    assert "const watchlist = operatorMarketState.watchSymbols;" in markets_workspace_text
    assert "const primarySymbol = operatorMarketState.primarySymbol;" in markets_workspace_text
    assert "const selectedSymbol = operatorMarketState.selectedSymbol;" in markets_workspace_text
    assert "setWatchlist(" not in markets_workspace_text
    assert "setPrimarySymbol(" not in markets_workspace_text
    assert "setSelectedSymbol(" not in markets_workspace_text
    assert "onSetWatchSymbols?.(" in markets_workspace_text
    assert "onSetPrimarySymbol?.(symbol);" in markets_workspace_text
    assert "onSetSelectedSymbol?.(symbol);" in markets_workspace_text

    assert "root shell обязан быть единственным владельцем canonical operator market state" in ui_contract_text
    assert "runtime assembly decomposition v1" in ssot_text


def test_widgets_accept_shell_surface_contracts() -> None:
    top_strip_text = (FRONTEND / "src" / "widgets" / "TopStrip.tsx").read_text(encoding="utf-8")
    sidebar_text = (FRONTEND / "src" / "widgets" / "SidebarNav.tsx").read_text(encoding="utf-8")
    market_text = (FRONTEND / "src" / "workspaces" / "MarketWorkspace.tsx").read_text(encoding="utf-8")
    strategy_text = (FRONTEND / "src" / "workspaces" / "StrategyWorkspace.tsx").read_text(encoding="utf-8")
    rail_text = (FRONTEND / "src" / "widgets" / "SystemStatusRail.tsx").read_text(encoding="utf-8")

    assert "TopStripSurface" in top_strip_text
    assert "{ surface }" in top_strip_text

    assert "SidebarSurface" in sidebar_text
    assert "activeKey" in sidebar_text
    assert "onSelect" in sidebar_text

    assert "MarketWorkspaceSurface" in market_text
    assert "{ surface }" in market_text

    assert "StrategyWorkspaceSurface" in strategy_text
    assert "operatorRequest" in strategy_text
    assert "actionFlow" in strategy_text
    assert "manualConfirm" in strategy_text
    assert "surface:" in strategy_text
    assert "systemStatusRail" in strategy_text

    assert "SystemStatusRailSurface" in rail_text
    assert "{ surface }" in rail_text
    assert "surface.statusSummary" in rail_text
    assert "surface.explainFacts" in rail_text
    assert "surface.observabilityPanels" in rail_text
    assert "surface.operatorActionHint" in rail_text


def test_market_and_markets_workspaces_use_shared_visual_primitives() -> None:
    market_text = (FRONTEND / "src" / "workspaces" / "MarketWorkspace.tsx").read_text(encoding="utf-8")
    markets_text = (FRONTEND / "src" / "workspaces" / "MarketsWorkspace.tsx").read_text(encoding="utf-8")

    assert "WorkspaceHeaderBlock" in market_text
    assert "WorkspaceMetricCard" in market_text
    assert "WorkspaceNoteBlock" in market_text
    assert "Рынок / Контекст экрана" in market_text
    assert "графический рабочий экран помещался в браузерный viewport" in market_text

    assert "WorkspaceHeaderBlock" in markets_text
    assert "WorkspaceMetricCard" in markets_text
    assert "WorkspaceSignalBox" in markets_text
    assert "WorkspaceValueRow" in markets_text


def test_patch_2_visual_normalization_markers_exist_for_cockpit_market_and_portfolio() -> None:
    cockpit_text = (FRONTEND / "src" / "workspaces" / "CockpitWorkspace.tsx").read_text(encoding="utf-8")
    market_text = (FRONTEND / "src" / "workspaces" / "MarketWorkspace.tsx").read_text(encoding="utf-8")
    portfolio_text = (FRONTEND / "src" / "workspaces" / "PortfolioWorkspace.tsx").read_text(encoding="utf-8")
    theme_text = (FRONTEND / "src" / "contracts" / "theme.ts").read_text(encoding="utf-8")
    primitives_text = (FRONTEND / "src" / "shared" / "ui-primitives.ts").read_text(encoding="utf-8")

    assert "export function WorkspaceNoteBlock" in primitives_text
    assert "UNIFIED_WORKSPACE_PAGE_SHELL.headerSummaryColumns" in cockpit_text
    assert "Кокпит / Контекст экрана" in cockpit_text
    assert "WorkspaceNoteBlock" in market_text
    assert "Рынок / Контекст экрана" in market_text
    assert "Активный инструмент приходит через каноническое рыночное состояние оператора" in market_text
    assert "WorkspaceNoteBlock" in portfolio_text
    assert "Портфель / Контекст экрана" in portfolio_text
    assert "Следующее действие" in portfolio_text
    assert "headerSummaryColumns" in theme_text


def test_patch_3_visual_normalization_markers_exist_for_strategy_explain_journal_and_markets() -> None:
    strategy_text = (FRONTEND / "src" / "workspaces" / "StrategyWorkspace.tsx").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    journal_text = (FRONTEND / "src" / "workspaces" / "JournalWorkspace.tsx").read_text(encoding="utf-8")
    markets_text = (FRONTEND / "src" / "workspaces" / "MarketsWorkspace.tsx").read_text(encoding="utf-8")
    theme_text = (FRONTEND / "src" / "contracts" / "theme.ts").read_text(encoding="utf-8")

    assert "WorkspaceNoteBlock" in strategy_text
    assert "Стратегия / Контекст экрана" in strategy_text
    assert "UNIFIED_WORKSPACE_PAGE_SHELL.headerSummaryColumns" in strategy_text
    assert "WorkspaceNoteBlock" in explain_text
    assert "Объяснение / Контекст экрана" in explain_text
    assert "UNIFIED_WORKSPACE_PAGE_SHELL.headerSummaryColumns" in explain_text
    assert "WorkspaceNoteBlock" in journal_text
    assert "Журнал / Контекст экрана" in journal_text
    assert "UNIFIED_WORKSPACE_PAGE_SHELL.dualSectionColumns" in journal_text
    assert "WorkspaceNoteBlock" in markets_text
    assert "Рынки / Контекст экрана" in markets_text
    assert "Скринер / Сводка" in markets_text
    assert "radiusPanel" in theme_text


def test_patch_4_final_russian_first_cleanup_markers_exist() -> None:
    cockpit_text = (FRONTEND / "src" / "workspaces" / "CockpitWorkspace.tsx").read_text(encoding="utf-8")
    market_text = (FRONTEND / "src" / "workspaces" / "MarketWorkspace.tsx").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    journal_text = (FRONTEND / "src" / "workspaces" / "JournalWorkspace.tsx").read_text(encoding="utf-8")
    strategy_text = (FRONTEND / "src" / "workspaces" / "StrategyWorkspace.tsx").read_text(encoding="utf-8")
    markets_text = (FRONTEND / "src" / "workspaces" / "MarketsWorkspace.tsx").read_text(encoding="utf-8")

    assert "Кокпит / Контекст экрана" in cockpit_text
    assert "краткую рыночную сводку" in cockpit_text
    assert "каноническое рыночное состояние оператора" in market_text
    assert "графический рабочий экран" in market_text
    assert "Объяснение / Рабочий экран" in explain_text
    assert "причины разрешения или запрета" in explain_text
    assert "Журнал / Рабочий экран" in journal_text
    assert "Контекст объяснения" in journal_text
    assert "терминальный каркас" in strategy_text
    assert "padding: TERMINAL_THEME.panelPadding" in strategy_text
    assert "Рынки / Браузер" in markets_text
    assert "Все котируемые" in markets_text
    assert "Только торговые" in markets_text
    assert "Котируемый актив" in markets_text
    assert "скрытых торговых полномочий" in markets_text


def test_non_market_workspaces_show_operator_context_consistency_markers() -> None:
    portfolio_text = (FRONTEND / "src" / "workspaces" / "PortfolioWorkspace.tsx").read_text(encoding="utf-8")
    strategy_text = (FRONTEND / "src" / "workspaces" / "StrategyWorkspace.tsx").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    journal_text = (FRONTEND / "src" / "workspaces" / "JournalWorkspace.tsx").read_text(encoding="utf-8")

    assert "Главная причина" in portfolio_text
    assert "Главная причина" in strategy_text
    assert "Главная причина" in journal_text
    assert "Главная причина / Объяснение / Следующее действие" in explain_text
    assert "Ключевые факты" in explain_text
    assert "Следующее действие" in explain_text
    assert "operatorActionHint" in portfolio_text
    assert "systemStatusRail" in strategy_text
    assert "operatorActionHint" in journal_text


def test_shell_view_model_layer_exists_and_is_used() -> None:
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    builder_text = (FRONTEND / "src" / "shared" / "build-shell-view-model.ts").read_text(encoding="utf-8")
    view_model_contracts_text = (FRONTEND / "src" / "contracts" / "view-model.ts").read_text(encoding="utf-8")
    shell_contracts_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")

    assert "buildShellViewModel" in app_text
    assert "const viewModel =" in app_text

    assert "buildShellViewModel" in builder_text
    assert "marketsWorkspace" in builder_text
    assert "strategyWorkspace" in builder_text
    assert "strategyEventsTable" in builder_text
    assert "positionsTable" in builder_text
    assert "tradesTable" in builder_text

    assert "type ShellViewModel" in view_model_contracts_text
    assert "type ShellTableViewModel" in view_model_contracts_text
    assert "operatorMarketState" in view_model_contracts_text
    assert "marketsWorkspace" in view_model_contracts_text
    assert "OperatorMarketStateSurface" in shell_contracts_text
    assert "runtimeSourceLabel" in shell_contracts_text
    assert "lastUpdatedLabel" in shell_contracts_text
    assert "strategyWorkspace" in view_model_contracts_text
    assert "strategyEventsTable" in view_model_contracts_text


def test_workspace_metric_card_is_shared_convergence_primitive() -> None:
    primitives_text = (FRONTEND / "src" / "shared" / "ui-primitives.ts").read_text(encoding="utf-8")
    portfolio_text = (FRONTEND / "src" / "workspaces" / "PortfolioWorkspace.tsx").read_text(encoding="utf-8")
    strategy_text = (FRONTEND / "src" / "workspaces" / "StrategyWorkspace.tsx").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    journal_text = (FRONTEND / "src" / "workspaces" / "JournalWorkspace.tsx").read_text(encoding="utf-8")

    assert "export function WorkspaceMetricCard" in primitives_text

    assert "WorkspaceMetricCard" in portfolio_text
    assert "const SummaryCard = WorkspaceMetricCard" in portfolio_text
    assert "const FactCard = WorkspaceMetricCard" in portfolio_text

    assert "WorkspaceMetricCard" in strategy_text
    assert "const FactCard = WorkspaceMetricCard" in strategy_text

    assert "WorkspaceMetricCard" in explain_text
    assert "const SummaryCard = WorkspaceMetricCard" in explain_text
    assert "const FactCard = WorkspaceMetricCard" in explain_text

    assert "WorkspaceMetricCard" in journal_text
    assert "const SummaryCard = WorkspaceMetricCard" in journal_text


def test_terminal_theme_contract_exists_and_shell_uses_it() -> None:
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    primitives_text = (FRONTEND / "src" / "shared" / "ui-primitives.ts").read_text(encoding="utf-8")
    top_strip_text = (FRONTEND / "src" / "widgets" / "TopStrip.tsx").read_text(encoding="utf-8")
    sidebar_text = (FRONTEND / "src" / "widgets" / "SidebarNav.tsx").read_text(encoding="utf-8")
    theme_text = (FRONTEND / "src" / "contracts" / "theme.ts").read_text(encoding="utf-8")

    assert "type TerminalThemeContract" in theme_text
    assert "const TERMINAL_THEME" in theme_text
    assert 'name: "dark_neon_terminal_v1"' in theme_text
    assert "const UNIFIED_WORKSPACE_PAGE_SHELL" in theme_text
    assert "workspaceHeaderGap" in theme_text
    assert "workspaceSummaryLiftVersion" in theme_text
    assert 'workspaceSummaryLiftVersion: "shared_workspace_header_lift_v1"' in theme_text
    assert "metricCardMinHeight: 24" in theme_text
    assert '"Кокпит"' in theme_text
    assert '"Рынок"' in theme_text
    assert '"Портфель"' in theme_text
    assert '"Стратегия"' in theme_text
    assert '"Объяснение"' in theme_text
    assert '"Журнал"' in theme_text
    assert '"Рынки"' in theme_text

    assert "TERMINAL_THEME" in app_text
    assert "TERMINAL_THEME" in primitives_text
    assert "TERMINAL_THEME" in top_strip_text
    assert "TERMINAL_THEME" in sidebar_text


def test_operator_cockpit_layout_contract_exists_and_is_used() -> None:
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    page_view_text = (FRONTEND / "src" / "workspaces" / "WorkspacePageView.tsx").read_text(encoding="utf-8")
    layout_text = (FRONTEND / "src" / "contracts" / "layout.ts").read_text(encoding="utf-8")
    top_strip_text = (FRONTEND / "src" / "widgets" / "TopStrip.tsx").read_text(encoding="utf-8")
    cockpit_text = (FRONTEND / "src" / "workspaces" / "CockpitWorkspace.tsx").read_text(encoding="utf-8")
    shared_primitives_text = (FRONTEND / "src" / "shared" / "ui-primitives.ts").read_text(encoding="utf-8")
    markets_text = (FRONTEND / "src" / "workspaces" / "MarketsWorkspace.tsx").read_text(encoding="utf-8")

    assert "OPERATOR_COCKPIT_LAYOUT" in app_text
    assert "shellColumns" in app_text
    assert "pageShellColumns" in app_text
    assert "mainRows" in app_text
    assert 'compactMarket={activeNavKey === "market"}' in app_text
    assert "MarketWorkspace" in page_view_text

    assert "type OperatorCockpitLayoutContract" in layout_text
    assert "const OPERATOR_COCKPIT_LAYOUT" in layout_text
    assert "shellColumns:" in layout_text
    assert "pageShellColumns:" in layout_text
    assert "shellMinHeight:" in layout_text
    assert "mainRows:" in layout_text
    assert 'tableSectionColumns: "1fr 1fr"' in layout_text
    assert "tableSectionGap:" in layout_text
    assert "validationViewportWidth:" in layout_text
    assert "validationViewportHeight:" in layout_text
    assert "validationViewportWidth: 1535" in layout_text
    assert "validationViewportHeight: 735" in layout_text

    assert 'minHeight: 56' in top_strip_text
    assert 'minHeight: 34' in top_strip_text
    assert 'textOverflow: "ellipsis"' in top_strip_text
    assert 'whiteSpace: "nowrap"' in top_strip_text

    assert "WorkspaceMetricCard" in cockpit_text
    assert "WorkspaceBulletList" in cockpit_text
    assert "Операторский обзор" in cockpit_text
    assert "Операторский статус" in cockpit_text
    assert "Связь / Аккаунт" in cockpit_text
    assert "Портфель / Аккаунт" in cockpit_text
    assert "cockpitProjections.operator.cards" in cockpit_text
    assert "cockpitProjections.journal.cards" in cockpit_text
    assert "cockpitProjections.portfolio.cards" in cockpit_text
    assert "TERMINAL_THEME.compactControlHeight" in shared_primitives_text
    assert 'textOverflow: "ellipsis"' in shared_primitives_text
    assert 'whiteSpace: "nowrap"' in shared_primitives_text

    assert 'if (surface.runtimeStatus !== "ready" && !surface.rows.length)' in markets_text
    assert (
        'gridTemplateRows: "auto 1fr"' in markets_text
        or 'gridTemplateRows: "auto minmax(0, 1fr)"' in markets_text
    )
    assert 'gridTemplateColumns: "215px minmax(0, 1fr) 280px"' in markets_text
    assert "Read-only браузер ожидает честные runtime-поверхности Binance." in markets_text
    assert "Геометрия браузерного каркаса удерживается заранее, чтобы живые данные не меняли раскладку вкладки `Рынки`." in markets_text


def test_markets_workspace_keeps_scroll_inside_table_container() -> None:
    markets_text = (FRONTEND / "src" / "workspaces" / "MarketsWorkspace.tsx").read_text(encoding="utf-8")

    assert "const tableScrollRef = useRef<HTMLDivElement | null>(null);" in markets_text
    assert 'data-markets-table-scroll="true"' in markets_text
    assert "function scrollSymbolIntoTable(" in markets_text
    assert "container.scrollTo({ top: centeredTop, behavior: \"smooth\" });" in markets_text
    assert "rowBottom - container.clientHeight" in markets_text
    assert 'scrollIntoView({ block: "nearest" })' not in markets_text
    assert 'scrollIntoView({ block: "center" })' not in markets_text
    assert markets_text.count("minHeight: 34") >= 4


def test_ui_contract_enforces_viewport_first_shell_and_market_only_local_scroll() -> None:
    ui_contract_text = (ROOT / "docs" / "UI_CONTRACT.md").read_text(encoding="utf-8")
    markets_workspace_text = (
        FRONTEND / "src" / "workspaces" / "MarketsWorkspace.tsx"
    ).read_text(encoding="utf-8")

    assert "Viewport-first shell и политика локального scroll" in ui_contract_text
    assert "MONTRIX проектируется от **доступного viewport браузера**" in ui_contract_text
    assert "фиксированные пиксельные размеры не должны быть главной моделью shell-layout" in ui_contract_text
    assert "shell должен строиться от доступного пространства браузера," in ui_contract_text
    assert 'а не от номинального размера физического экрана' in ui_contract_text
    assert "глобальный scroll страницы запрещён" in ui_contract_text
    assert "глобальный горизонтальный scroll запрещён" in ui_contract_text
    assert 'shell не должен проектироваться как один фиксированный pixel-perfect desktop' in ui_contract_text
    assert "Размерный контракт shell:" in ui_contract_text
    assert "через relative sizing, flexible tracks и диапазоны" in ui_contract_text
    assert "обязательны нижние и верхние границы через min/max-подход" in ui_contract_text
    assert 'layout должен использовать reflow по диапазонам viewport,' in ui_contract_text
    assert 'а не по одному "эталонному" разрешению' in ui_contract_text
    assert "диапазоны доступной высоты viewport" in ui_contract_text
    assert "pixel-значения допустимы как guardrail / clamp / minimum / maximum," in ui_contract_text
    assert "внутри панели рыночного списка / таблицы" in ui_contract_text
    assert "внутри этой панели допустим только вертикальный scroll" in ui_contract_text
    assert "горизонтальный scroll внутри рыночной панели недопустим" in ui_contract_text
    assert "Внешний scroll страницы не является нормой." in ui_contract_text
    assert "Допустимый scroll-контейнер текущей shell-линии — только панель рыночного списка / таблицы." in ui_contract_text
    assert "Внутри неё допустим только вертикальный scroll." in ui_contract_text
    assert "Горизонтальный scroll недопустим как на уровне страницы, так и внутри рыночной панели." in ui_contract_text
    assert "рыночная панель не должна требовать horizontal scroll" in ui_contract_text

    assert 'overflowY: "auto"' in markets_workspace_text or 'overflow: "auto"' in markets_workspace_text
    
    
def test_shell_demo_data_is_separated_from_app() -> None:
    app_text = (FRONTEND / "src" / "app" / "App.tsx").read_text(encoding="utf-8")
    data_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    contracts_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    view_model_contracts_text = (FRONTEND / "src" / "contracts" / "view-model.ts").read_text(encoding="utf-8")
    builder_text = (FRONTEND / "src" / "shared" / "build-shell-view-model.ts").read_text(encoding="utf-8")

    assert "const NAV_ITEMS" not in app_text
    assert "const TOP_METRICS" not in app_text
    assert "const POSITIONS" not in app_text
    assert "const TRADES" not in app_text
    assert "const JOURNAL" not in app_text
    assert "const STRATEGY_EVENTS" not in app_text

    assert "const NAV_ITEMS" in data_text
    assert "const TOP_METRICS" in data_text
    assert "const POSITIONS" in data_text
    assert "const TRADES" in data_text
    assert "const JOURNAL" in data_text
    assert "const STRATEGY_EVENTS" in data_text
    assert "const SHELL_SURFACES" in data_text
    assert "strategyWorkspace" in data_text
    assert "operatorRequest" in data_text
    assert "actionFlow" in data_text
    assert "manualConfirm" in data_text
    assert "strategyEventsTable" in data_text

    assert "type ShellSurfaces" in contracts_text
    assert "type TopStripSurface" in contracts_text
    assert "type MarketWorkspaceSurface" in contracts_text
    assert "type StrategyWorkspaceSurface" in contracts_text
    assert "type OperatorRequestPresentationSurface" in contracts_text
    assert "type OperatorActionFlowSurface" in contracts_text
    assert "type ManualConfirmPresentationSurface" in contracts_text
    assert "type SystemStatusRailSurface" in contracts_text
    assert "type StatusSummarySurface" in contracts_text
    assert "type ExplainFactSurface" in contracts_text
    assert "type ObservabilityPanelSurface" in contracts_text
    assert "type OperatorActionHintSurface" in contracts_text

    assert "type ShellViewModel" in view_model_contracts_text
    assert "type ShellTableViewModel" in view_model_contracts_text
    assert "type ShellViewModelInput" in view_model_contracts_text
    assert "buildShellViewModel" in builder_text
    assert "input: ShellViewModelInput" in builder_text
    assert "): ShellViewModel" in builder_text


def test_workspace_visual_convergence_primitives_are_shared() -> None:
    primitives_text = (FRONTEND / "src" / "shared" / "ui-primitives.ts").read_text(encoding="utf-8")
    portfolio_text = (FRONTEND / "src" / "workspaces" / "PortfolioWorkspace.tsx").read_text(encoding="utf-8")
    strategy_text = (FRONTEND / "src" / "workspaces" / "StrategyWorkspace.tsx").read_text(encoding="utf-8")
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    journal_text = (FRONTEND / "src" / "workspaces" / "JournalWorkspace.tsx").read_text(encoding="utf-8")

    assert "WorkspaceHeaderBlock" in primitives_text
    assert "WorkspaceBulletList" in primitives_text
    assert "WorkspaceValueRow" in primitives_text
    assert "WorkspaceSignalBox" in primitives_text

    for text in [portfolio_text, strategy_text, explain_text, journal_text]:
        assert "WorkspaceHeaderBlock" in text
        assert "WorkspaceBulletList" in text

    assert "WorkspaceSignalBox" in portfolio_text
    assert "WorkspaceSignalBox" in explain_text
    assert "WorkspaceSignalBox" in journal_text
    assert "WorkspaceValueRow" in explain_text


def test_shared_workspace_header_lift_is_code_level_visual_acceptance_contract() -> None:
    primitives_text = (FRONTEND / "src" / "shared" / "ui-primitives.ts").read_text(encoding="utf-8")
    theme_text = (FRONTEND / "src" / "contracts" / "theme.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert 'workspaceSummaryLiftVersion: "shared_workspace_header_lift_v1"' in theme_text
    assert "metricCardMinHeight: 24" in theme_text
    assert "workspaceHeaderGap: 1" in theme_text
    assert "gap: UNIFIED_WORKSPACE_PAGE_SHELL.workspaceHeaderGap" in primitives_text
    assert 'lineHeight: "15px"' in primitives_text
    assert 'whiteSpace: "nowrap"' in primitives_text
    assert 'textOverflow: "ellipsis"' in primitives_text
    assert 'padding: "2px 7px 1px"' in primitives_text
    assert "fontSize: 10" in primitives_text
    assert "lineHeight: 1.05" in primitives_text
    assert "Shared workspace header lift" in ui_contract_text
    assert "shared workspace header lift v1" in ssot_text


def test_cockpit_runtime_projections_are_explicit_in_shell_contracts() -> None:
    contracts_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    view_model_text = (FRONTEND / "src" / "contracts" / "view-model.ts").read_text(encoding="utf-8")
    builder_text = (FRONTEND / "src" / "shared" / "build-shell-view-model.ts").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    demo_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")
    cockpit_text = (FRONTEND / "src" / "workspaces" / "CockpitWorkspace.tsx").read_text(encoding="utf-8")
    page_view_text = (FRONTEND / "src" / "workspaces" / "WorkspacePageView.tsx").read_text(encoding="utf-8")

    assert "type CockpitProjectionCardSurface" in contracts_text
    assert "type CockpitProjectionSectionSurface" in contracts_text
    assert "type CockpitProjectionsSurface" in contracts_text
    assert "cockpitProjections" in view_model_text
    assert "cockpitProjections" in builder_text
    assert "cockpit_projections" in runtime_text
    assert "cockpitProjections" in demo_text
    assert "Runtime projection / Оператор" in demo_text
    assert "Runtime projection / Портфель" in demo_text
    assert "Runtime projection / Журнал" in demo_text
    assert "Runtime projection / Рынок" in demo_text
    assert "CockpitProjectionSection" in cockpit_text
    assert "cockpitProjections.operator" in cockpit_text
    assert "cockpitProjections.portfolio" in cockpit_text
    assert "cockpitProjections.journal" in cockpit_text
    assert "cockpitProjections.market" in cockpit_text
    assert "cockpitProjections={viewModel.cockpitProjections}" in page_view_text


def test_cockpit_prefers_backend_owned_runtime_projection_sections() -> None:
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")
    cockpit_text = (FRONTEND / "src" / "workspaces" / "CockpitWorkspace.tsx").read_text(encoding="utf-8")
    api_text = (ROOT / "apps" / "api" / "main.py").read_text(encoding="utf-8")
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    page_view_text = (FRONTEND / "src" / "workspaces" / "WorkspacePageView.tsx").read_text(encoding="utf-8")

    assert "cockpit screen должен читать operator/runtime/portfolio summaries" in ui_contract_text
    assert "Cockpit Runtime Projections v2" in ssot_text
    assert "Platform Runtime Projection Assembly v1" in ssot_text
    assert "runtime assembly decomposition v1" in ssot_text
    assert 'title="Связь / Аккаунт"' in cockpit_text
    assert 'title="Портфель / Аккаунт"' in cockpit_text
    assert "marketSummary.map(([label, value]) => (" in cockpit_text
    assert "strategyWorkspace" not in cockpit_text
    assert "strategyWorkspace={viewModel.strategyWorkspace}" not in page_view_text
    assert "assemble_binance_read_only_runtime_payload" in api_text
    assert "assemble_binance_read_only_unavailable_payload" in api_text
    assert "def _build_cockpit_projections" not in api_text
    assert "def _runtime_unavailable_payload" not in api_text
    assert "def build_cockpit_projections" in runtime_service_text
    assert "def runtime_unavailable_payload" in runtime_service_text
    assert "def assemble_binance_read_only_runtime_payload" in runtime_service_text
    assert "def build_runtime_journal_events" in runtime_service_text
    assert "def build_binance_stream_readiness" in runtime_service_text
    assert "def build_market_data_stream_runtime_skeleton" in runtime_service_text
    assert "def build_market_stream_snapshot_merge_policy" in runtime_service_text
    assert "def build_market_stream_live_transport_plan" in runtime_service_text
    assert "def build_market_stream_live_runtime_boundary" in runtime_service_text
    assert "def build_market_stream_snapshot_candidate" in runtime_service_text
    assert "def build_user_data_stream_readiness" in runtime_service_text
    assert "def build_user_data_stream_runtime_skeleton" in runtime_service_text
    assert 'payload["journal_events"] = build_runtime_journal_events(payload)' in runtime_service_text
    assert 'payload["stream_readiness"] = build_binance_stream_readiness(' in runtime_service_text
    assert 'payload["market_stream_runtime"] = build_market_data_stream_runtime_skeleton(' in runtime_service_text
    assert 'payload["market_snapshot_merge"] = build_market_stream_snapshot_merge_policy(payload)' in runtime_service_text
    assert 'payload["market_stream_transport_plan"] = build_market_stream_live_transport_plan(payload)' in runtime_service_text
    assert 'payload["market_stream_runtime_boundary"] = build_market_stream_live_runtime_boundary(payload)' in runtime_service_text
    assert 'payload["market_stream_snapshot_candidate"] = build_market_stream_snapshot_candidate(payload)' in runtime_service_text
    assert 'payload["user_data_stream_readiness"] = build_user_data_stream_readiness(payload)' in runtime_service_text
    assert 'payload["user_data_stream_runtime"] = build_user_data_stream_runtime_skeleton(payload)' in runtime_service_text
    assert '_card("Арминг"' in runtime_service_text
    assert '_card("Связь"' in runtime_service_text
    assert '_card("Health checked"' in runtime_service_text
    assert '_card("Bid / Ask"' in runtime_service_text


def test_runtime_journal_events_have_honest_frontend_source_path() -> None:
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "type RuntimeJournalEvent" in runtime_text
    assert "journal_events?: RuntimeJournalEvent[]" in runtime_text
    assert "function buildJournalRowsFromEvents" in runtime_text
    assert "function buildRuntimeStrategyEventRows" in runtime_text
    assert "function buildRuntimeTradeRows" in runtime_text
    assert "buildRuntimeJournalRows(snapshot)" in runtime_text
    assert "buildRuntimeStrategyEventRows(snapshot)" in runtime_text
    assert "Runtime Journal / Events Honest Source v1" in ssot_text
    assert "runtime journal/events source" in ui_contract_text


def test_binance_stream_readiness_foundation_is_contract_only() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "Binance Stream Readiness Foundation v1" in ssot_text
    assert "binance stream readiness foundation v1" in ssot_text
    assert "stream_readiness" in runtime_service_text
    assert "def build_binance_stream_readiness" in runtime_service_text
    assert "connection_ttl_hours" in runtime_service_text
    assert "incoming_messages_per_second" in runtime_service_text
    assert "max_streams_per_connection" in runtime_service_text
    assert "No WebSocket connection is opened" in runtime_service_text
    assert "type RuntimeStreamReadiness" in runtime_text
    assert "stream_readiness?: RuntimeStreamReadiness" in runtime_text
    assert "Binance stream readiness" in ui_contract_text
    assert "stream readiness не открывает WebSocket" in ui_contract_text


def test_market_data_stream_runtime_skeleton_is_public_read_only_contract() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "Market Data Stream Runtime Skeleton v1" in ssot_text
    assert "market data stream runtime skeleton v1" in ssot_text
    assert "def build_market_data_stream_runtime_skeleton" in runtime_service_text
    assert "platform.runtime.market_stream_skeleton" in runtime_service_text
    assert 'f"{normalized_symbol}@bookTicker"' in runtime_service_text
    assert 'f"{normalized_symbol}@trade"' in runtime_service_text
    assert 'f"{normalized_symbol}@kline_1m"' in runtime_service_text
    assert "Skeleton only: no WebSocket connection is opened" in runtime_service_text
    assert "REST snapshot remains canonical" in runtime_service_text
    assert "type RuntimeMarketStreamRuntime" in runtime_text
    assert "market_stream_runtime?: RuntimeMarketStreamRuntime" in runtime_text
    assert "Market data stream skeleton" in ui_contract_text
    assert "market stream skeleton не открывает WebSocket" in ui_contract_text


def test_market_stream_snapshot_merge_policy_keeps_rest_snapshot_canonical_contract() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "Market Stream Snapshot Merge v1" in ssot_text
    assert "market stream snapshot merge v1" in ssot_text
    assert "def build_market_stream_snapshot_merge_policy" in runtime_service_text
    assert "platform.runtime.market_snapshot_merge_policy" in runtime_service_text
    assert '"canonical_source": "rest_snapshot"' in runtime_service_text
    assert '"candidate_source": "market_stream_runtime"' in runtime_service_text
    assert '"stream_merge_allowed": False' in runtime_service_text
    assert "Stream candidate must not overwrite REST snapshot truth" in runtime_service_text
    assert "type RuntimeMarketSnapshotMerge" in runtime_text
    assert "market_snapshot_merge?: RuntimeMarketSnapshotMerge" in runtime_text
    assert "Market stream snapshot merge" in ui_contract_text
    assert "REST snapshot remains canonical" in ui_contract_text


def test_market_stream_live_transport_plan_is_transport_only_contract() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "Market Stream Live Transport Plan v1" in ssot_text
    assert "market stream live transport plan v1" in ssot_text
    assert "def build_market_stream_live_transport_plan" in runtime_service_text
    assert "platform.runtime.market_stream_transport_plan" in runtime_service_text
    assert '"server_ping_interval_seconds": 20' in runtime_service_text
    assert '"pong_timeout_seconds": 60' in runtime_service_text
    assert '"incoming_messages_per_second"' in runtime_service_text
    assert "Transport plan only: no WebSocket connection is opened" in runtime_service_text
    assert "type RuntimeMarketStreamTransportPlan" in runtime_text
    assert "market_stream_transport_plan?: RuntimeMarketStreamTransportPlan" in runtime_text
    assert "Market stream live transport plan" in ui_contract_text
    assert "transport plan не открывает WebSocket" in ui_contract_text


def test_market_stream_live_runtime_boundary_does_not_start_worker_contract() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "Market Stream Live Runtime Boundary v1" in ssot_text
    assert "market stream live runtime boundary v1" in ssot_text
    assert "def build_market_stream_live_runtime_boundary" in runtime_service_text
    assert "platform.runtime.market_stream_runtime_boundary" in runtime_service_text
    assert '"state": "NOT_STARTED"' in runtime_service_text
    assert '"api_route_authority": "read_only_snapshot"' in runtime_service_text
    assert '"exchange_submit_authority": "none"' in runtime_service_text
    assert "API route must not own WebSocket lifecycle." in runtime_service_text
    assert "Runtime boundary only: no worker is started in this stage." in runtime_service_text
    assert "type RuntimeMarketStreamRuntimeBoundary" in runtime_text
    assert "market_stream_runtime_boundary?: RuntimeMarketStreamRuntimeBoundary" in runtime_text
    assert "Market stream live runtime boundary" in ui_contract_text
    assert "runtime boundary не запускает worker" in ui_contract_text


def test_market_stream_snapshot_candidate_keeps_rest_snapshot_canonical_contract() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "Market Stream Snapshot Candidate v1" in ssot_text
    assert "market stream snapshot candidate v1" in ssot_text
    assert "def build_market_stream_snapshot_candidate" in runtime_service_text
    assert "platform.runtime.market_stream_snapshot_candidate" in runtime_service_text
    assert '"candidate_source": "market_stream_runtime_boundary"' in runtime_service_text
    assert '"candidate_writes_enabled": False' in runtime_service_text
    assert '"merge_allowed": False' in runtime_service_text
    assert "BookTicker candidate must use receive-time freshness" in runtime_service_text
    assert "type RuntimeMarketStreamSnapshotCandidate" in runtime_text
    assert "market_stream_snapshot_candidate?: RuntimeMarketStreamSnapshotCandidate" in runtime_text
    assert "Market stream snapshot candidate" in ui_contract_text
    assert "snapshot candidate не перезаписывает REST snapshot truth" in ui_contract_text


def test_user_data_stream_readiness_is_signed_readiness_only_contract() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "User Data Stream Readiness v1" in ssot_text
    assert "user data stream readiness v1" in ssot_text
    assert "def build_user_data_stream_readiness" in runtime_service_text
    assert "platform.runtime.user_data_stream_readiness" in runtime_service_text
    assert '"mode": "signed_readiness_only"' in runtime_service_text
    assert '"listen_key_path_allowed": False' in runtime_service_text
    assert '"subscription_id_required": True' in runtime_service_text
    assert '"active_subscriptions_limit_per_session": 1000' in runtime_service_text
    assert "No listenKey/deprecated wss://stream.binance.com user-data path is introduced." in runtime_service_text
    assert "Execution reports must not create exchange submit authority." in runtime_service_text
    assert "type RuntimeUserDataStreamReadiness" in runtime_text
    assert "user_data_stream_readiness?: RuntimeUserDataStreamReadiness" in runtime_text
    assert "User data stream readiness" in ui_contract_text
    assert "user data stream readiness не открывает WebSocket API session" in ui_contract_text


def test_user_data_stream_runtime_skeleton_does_not_subscribe_or_write_contract() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")
    ssot_text = (DOCS / "SSOT.md").read_text(encoding="utf-8")

    assert "User Data Stream Runtime Skeleton v1" in ssot_text
    assert "user data stream runtime skeleton v1" in ssot_text
    assert "def build_user_data_stream_runtime_skeleton" in runtime_service_text
    assert "platform.runtime.user_data_stream_runtime_skeleton" in runtime_service_text
    assert '"mode": "runtime_skeleton_only"' in runtime_service_text
    assert '"endpoint": "wss://ws-api.binance.com:443/ws-api/v3"' in runtime_service_text
    assert '"websocket_api_session_opened": False' in runtime_service_text
    assert '"subscription_started": False' in runtime_service_text
    assert '"subscription_id": None' in runtime_service_text
    assert '"subscription_active": False' in runtime_service_text
    assert "No userDataStream.subscribe request is sent in this stage." in runtime_service_text
    assert "executionReport remains read-only event input" in runtime_service_text
    assert "type RuntimeUserDataStreamRuntime" in runtime_text


def test_user_data_stream_runtime_skeleton_does_not_open_session() -> None:
    runtime_service_text = (ROOT / "platform" / "runtime" / "service.py").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    ui_contract_text = (DOCS / "UI_CONTRACT.md").read_text(encoding="utf-8")

    assert "build_user_data_stream_runtime_skeleton" in runtime_service_text
    assert "user_data_stream_runtime?: RuntimeUserDataStreamRuntime" in runtime_text
    assert "User data stream runtime skeleton" in ui_contract_text
    assert "user data stream runtime skeleton не открывает WebSocket API session" in ui_contract_text


def test_explain_workspace_mentions_new_foundation_panels() -> None:
    explain_text = (FRONTEND / "src" / "workspaces" / "ExplainWorkspace.tsx").read_text(encoding="utf-8")
    shell_contract_text = (FRONTEND / "src" / "contracts" / "shell.ts").read_text(encoding="utf-8")
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")
    demo_text = (FRONTEND / "src" / "shared" / "demo-shell-data.ts").read_text(encoding="utf-8")

    combined = "\n".join([explain_text, shell_contract_text, runtime_text, demo_text])

    assert "Наблюдения сигналов" in combined
    assert "Внешний контур" in combined
    assert "Реестр venue" in combined
    assert "signalObservationRuntime" in combined
    assert "externalIntelligenceContour" in combined
    assert "venueRegistry" in combined


def test_runtime_shell_has_foundation_fallback_cards_for_new_contours() -> None:
    runtime_text = (FRONTEND / "src" / "shared" / "runtime-shell-data.ts").read_text(encoding="utf-8")

    assert "buildSignalObservationRuntimeFoundationSurface" in runtime_text
    assert "buildExternalIntelligenceContourFoundationSurface" in runtime_text
    assert "buildVenueRegistryFoundationSurface" in runtime_text
    assert "ИСТОЧНИК: FOUNDATION / SIGNAL OBSERVATION RUNTIME" in runtime_text
    assert "ИСТОЧНИК: FOUNDATION / ВНЕШНИЙ КОНТУР" in runtime_text
    assert "ИСТОЧНИК: FOUNDATION / РЕЕСТР VENUE" in runtime_text