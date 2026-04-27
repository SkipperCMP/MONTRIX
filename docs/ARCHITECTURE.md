# MONTRIX — Architecture

## Статус документа

- Статус: CANONICAL
- Тип: архитектурный
- Область: архитектурное устройство системы
- Уровень: изменяемый только через Governance Decision

---

## Назначение документа

Этот документ описывает:

- архитектурную форму MONTRIX
- основные слои системы
- bounded contexts
- допустимые связи между слоями
- жёсткие границы ответственности
- trade authorization pipeline
- место UI, intelligence, policy, risk и execution в общей системе

Документ **не описывает**:

- продуктовый смысл проекта (см. `PRODUCT_VISION.md`)
- абсолютные законы системы (см. `INVARIANTS.md`)
- процесс изменения канона (см. `GOVERNANCE.md`)
- стадии развития продукта (см. `PRODUCT_ROADMAP.md`)
- детальные REAL execution semantics (см. `REAL_EXECUTION.md`)

---

## Базовый архитектурный принцип

Архитектура MONTRIX основана на:

- строгом разделении ответственности
- explicit boundaries
- fail-closed execution model
- query/command separation
- explain-first и observability-first подходе
- operator-first product form

MONTRIX не должен быть:

- giant core
- giant real-layer
- UI-centric execution system
- intelligence-centric hidden execution system
- набором слабо связанных модулей без общей authority model

---

## Архитектурная формула MONTRIX

> **MONTRIX = modular monolith + bounded contexts + platform layer + separate UI layer**

Это означает:

- система развивается как один продуктовый монолит
- предметные зоны разделены на bounded contexts
- техническая инфраструктура вынесена в platform layer
- UI живёт как отдельный delivery layer
- direct execution authority централизована и строго ограничена

---

## Архитектурные цели

MONTRIX должен одновременно поддерживать:

- terminal-grade operator UX
- safe execution pipeline
- bounded automation
- intelligence / scoring / context layer
- portfolio-aware decisioning
- explainability
- replay / diagnostics / auditability
- Binance-first real trading

---

## Принцип normalized pattern intake

Внешние reference-продукты и expanded research products
не являются authority-source для архитектуры MONTRIX.

Они могут быть только source of patterns.

MONTRIX обязан различать два слоя внешнего intake:

- **canonical reference-product set**
- **expanded research layer**

Canonical reference-product set используется как load-bearing product reference layer.

Expanded research layer используется как non-canonical layer
для добора лучших идей по узким и пока неполно закрытым направлениям.

Каждый внешний product pattern обязан быть нормализован в один из внутренних capability классов:

- operator
- automation
- strategies
- signals
- intelligence
- trading
- risk
- portfolio
- observability
- platform

Запрещено переносить внешний продукт в архитектуру
в виде прямой runtime-модели 1:1.

Expanded research layer также запрещено переносить в runtime как есть.
Сначала любой такой pattern обязан пройти internal normalization.

---

## Принцип future exchange capability model

Начиная с `v0.2.1`
внутренние контракты MONTRIX должны различать:

- common exchange capabilities
- exchange-specific constraints
- exchange-specific diagnostics
- venue-scoped balances / positions / orders
- reconciliation semantics

Это не означает немедленную multi-exchange реализацию.

Это означает запрет на Binance-only dead-end design.

---

## Принцип risk-tier normalization

Все стратегии, инструменты и внешние product patterns,
заимствуемые MONTRIX
как из canonical reference-product set,
так и из expanded research layer,
должны классифицироваться не только по capability class,
но и по risk-tier suitability.

Канонические tiers:

- `minimal_risk`
- `moderate_risk`
- `risky`

Risk tiers образуют вложенную иерархию допуска:

- `minimal_risk` — самый узкий admissible set
- `moderate_risk` — strict superset относительно `minimal_risk`
- `risky` — strict superset относительно `moderate_risk`

Это влияет на:

- strategy admission
- signal admission
- execution aggressiveness
- capital allocation limits
- venue/instrument eligibility
- operator arming requirements
- observability / explain detail
- допустимость intake из expanded research layer

Следовательно,
даже non-canonical research products
должны получать как минимум:

- capability classification
- `minimum_allowed_tier`
- operator/research-only или execution-relevant status

---

## Структура проекта

Каноническая верхнеуровневая структура MONTRIX:

    MONTRIX/
    ├── apps/
    ├── modules/
    ├── platform/
    ├── ui/
    ├── scripts/
    ├── tests/
    ├── docs/
    └── runtime_data/

### I. Верхнеуровневые слои

#### I-1. apps/

Точки входа в систему.

Содержит:

- `apps/desktop/` — desktop shell entrypoint
- `apps/api/` — API / WebSocket entrypoint
- `apps/cli/` — operator/admin/dev commands
- `apps/workers/` — background workers, scanners, ingestion, schedulers

`apps/` **не должен** содержать доменную бизнес-логику.

Начиная с `v0.3.26`, `apps/api/main.py` также не должен владеть
read-model assembly для runtime API. HTTP route может вызывать platform-owned
assembler, но не должен напрямую собирать unavailable payload, operator previews
или cockpit projections.

#### I-2. modules/

Главный продуктовый слой системы.

Здесь живут bounded contexts и предметная логика MONTRIX.

#### I-3. platform/

Общий технический слой.

Здесь живут:

- bootstrap
- contracts
- runtime
- events
- storage
- policy
- observability
- clock
- config
- security

`platform/` не должен превращаться в скрытый продуктовый слой.

#### I-4. ui/

Отдельный интерфейсный слой.

Здесь живут:

- frontend
- desktop bridge
- UI contracts / view contracts
- operator-facing market/browser projections

UI не владеет бизнес-логикой и не является execution authority.

Начиная с `v0.2.11` shell обязан различать:
- navigation-only sidebar
- отдельный market-browser workspace `Рынки`

Следовательно, длинный market universe не должен оставаться частью sidebar
как побочный список навигации,
а должен приходить через отдельный canonical `markets[]` runtime projection.

Начиная с `v0.3.11`, frontend дополнительно обязан иметь
отдельный **visual theme contract layer**.

Этот слой отвечает за:

- canonical palette tokens
- typography tokens
- shell/card/table/control surface tokens
- operator tone-color mapping
- chart-theme direction
- brand-consistent shell styling
- unified page-shell visual grammar для всех 7 основных вкладок

Этот слой не является business authority
и не содержит runtime truth.

Его задача — удерживать единый screen-facing visual contract,
чтобы shell не распадался на набор ad hoc компонентов
с разными фонами, шрифтами и visual rules.

Следовательно:

- shared theme/tokens допустимо и желательно централизовать
- workspace-компоненты должны постепенно сходиться к одному contract
- визуальная унификация shell должна идти через shared contract,
  а не через локальные точечные inline-стили без общей модели
- shared visual primitives (`header`, `metric card`, `label/value row`, `bullet list`,
  `reason/action signal box`) допустимо и желательно выносить в единый frontend primitive-layer
- non-market workspaces должны в первую очередь переводиться на этот слой,
  потому что именно они сильнее всего страдают от visual drift при близкой композиции

#### I-4-A. Shell growth registry foundation

Начиная с `v0.4.10`, архитектура MONTRIX различает:

- текущий top-level shell
- зрелую target-структуру shell
- второй уровень экранов
- внутренние подпространства
- registry/settings/layout foundation

Текущий canonical top-level shell остаётся ограничен 7 вкладками:

- `Кокпит`
- `Рынок`
- `Портфель`
- `Стратегия`
- `Объяснение`
- `Журнал`
- `Рынки`

Зрелая target-структура может вырасти до 11 вкладок:

- `Кокпит`
- `Рынок`
- `Рынки`
- `Портфель`
- `Стратегия`
- `Объяснение`
- `Журнал`
- `Ордера`
- `Риск`
- `Аналитика`
- `Настройки`

Но top-level shell раньше времени не расширяется. Новые bounded-context/read-model
surfaces не становятся вкладками автоматически. Сначала они должны быть представлены
как вложенные read-only blocks/routes внутри существующих экранов или второго уровня.

Для роста shell допускается foundation-layer:

- `screen registry` — реестр экранов и routes
- `block registry` — реестр reusable panels/blocks
- `truth layers` — явное разделение market/account/execution/strategy/risk/operator/settings truth
- `settings layer` — workspace/layout/chart/table/watchlist/notification preferences
- `layout engine` — сборка экранов без ad hoc page growth
- `feature flags` — включение будущих экранов без ломки текущего shell

Settings нельзя смешивать с runtime truth:

- settings управляют workspace preferences
- operator state описывает выбранный инструмент и текущий рабочий контекст
- runtime/system truth описывает безопасность, readiness и live/degraded/offline состояния
- account/execution truth приходят только из backend-owned runtime paths

Следствие для intelligence surfaces: ranked opportunities, diagnostics, audit, fate и explanation
сначала живут внутри `Объяснение`, `Журнал`, `Кокпит` или `Стратегия` как read-only
operator guidance blocks. Они не создают отдельную top-level вкладку и не получают
UI command path.
  
#### I-5. runtime_data/

Runtime artifacts и локальные операционные артефакты.

На текущей стадии `v0.1.14` каталог `runtime_data/` уже существует в корне репозитория
как каноническая runtime artifact zone.

Содержит:

- snapshots
- events
- replays
- logs
- cache

Это не source-of-truth кода, а operational artifact layer.

#### I-6. Canonical Execution Gate v1 (v0.2.0)

Начиная со стадии `v0.2.0`, backend имеет первый runtime-bearing execution foundation:

- `modules/trading/application/service.py` — canonical execution gate orchestration
- `modules/risk/application/service.py` — composition policy / risk / readiness gates
- `modules/risk/policies/service.py` — baseline risk reason registry и fail-closed gate evaluators
- `platform/bootstrap/bootstrap.py` — минимальный composition root без no-op wiring

Этот слой:

- не делает direct exchange submit
- не даёт UI execution authority
- не создаёт второй параллельный execution pipeline
- существует как baseline foundation для следующих operator/UI/Binance-facing стадий

Начиная с `v0.2.1`, canonical execution gate обязан дополнительно удерживать typed
`safe / degraded / why-not` truth, чтобы operator-facing explain surfaces не жили только
в UI-shell и не сводились к ad-hoc строкам внутри diagnostics.

Начиная с `v0.2.2`, этот же path обязан уметь вернуть baseline Binance-facing precheck truth:

- exchange capability profile
- symbol rule awareness
- step/minQty/minNotional precheck verdict
- fail-closed exchange blocker codes без real submit

Начиная с `v0.2.3`, readiness truth больше не может оставаться только набором булей.
Canonical gate обязан дополнительно отдавать typed readiness evidence package:

- checked-at truth
- source truth
- blocker codes
- warning codes
- remediation / next action truth

Начиная с `v0.2.4`, canonical execution gate обязан дополнительно удерживать typed
ownership / reservation truth:

- reservation state (`FREE / RESERVED / ACTIVE`)
- reservation owner / symbol / reservation_id
- release-pending semantics
- ownership-aware blocker codes

Начиная с `v0.2.5`, canonical execution gate обязан дополнительно удерживать typed
execution intent lifecycle truth:

- intent state (`NONE / CREATED / RESERVED / AWAITING_CONFIRM / CANCELLED / EXPIRED`)
- intent_id / reservation linkage
- confirm-required semantics
- terminal lifecycle semantics

Начиная с `v0.2.6`, canonical execution gate обязан дополнительно удерживать typed
operator arming / release truth:

- armed / not-armed semantics
- release-requested semantics
- manual-hold semantics
- operator-control blocker codes

Начиная с `v0.2.7`, canonical execution gate обязан дополнительно удерживать typed
Binance connectivity truth как отдельный слой между readiness/exchange-precheck
и будущим controlled real-start path.

Этот слой обязан:
- быть machine-readable
- быть operator-visible
- fail-closed блокировать execution при отсутствии connectivity readiness
- не расширять execution authority сам по себе
- не давать UI прямой network authority

Начиная с `v0.2.9`, рядом с execution-gate connectivity truth обязан существовать
отдельный Binance real read-only runtime layer.

Этот слой:
- читает реальные market/account data с Binance
- не равен execution authority
- не открывает submit path
- не даёт UI прямой network authority
- обязан публиковать time-sync truth как отдельную operator-visible часть runtime state
- обязан собирать весь spot-каталог пар как runtime source of truth

---

### II. Bounded Contexts

Канонический набор bounded contexts:

#### II-1. market

Отвечает за:

- market data
- candles
- ticks
- book/market surfaces
- market regimes
- universe context

#### II-2. trading

Отвечает за:

- orders
- positions
- executions
- fills
- ownership
- trade lifecycle

#### II-3. portfolio

Отвечает за:

- balances
- exposure
- allocation
- capital usage
- PnL
- portfolio projections

#### II-4. automation

Отвечает за:

- assisted flows
- semi-auto flows
- bounded automation
- smart trade orchestration
- bot runtime semantics

#### II-5. intelligence

Отвечает за:

- market understanding
- scoring
- opportunity ranking
- explanation inputs
- context derivation
- recommendation logic

#### II-6. risk

Отвечает за:

- risk policies
- limits
- blocking conditions
- guard rails
- safe-mode-facing risk semantics

#### II-7. journal

Отвечает за:

- event journal
- decision history
- operator-facing history
- timeline reconstruction surfaces

#### II-8. replay

Отвечает за:

- replay sessions
- incident reconstruction
- post-mortem tooling
- deterministic historical playback surfaces

#### II-9. signals

Отвечает за:

- signal ingestion
- normalization
- signal contracts
- external/internal signal mapping

#### II-10. strategies

Отвечает за:

- strategy registry
- strategy contracts
- strategy lifecycle
- strategy templates
- strategy selection surfaces

Канонический список допустимых стратегий зафиксирован в `STRATEGY_CATALOG.md`. Любая стратегия, используемая в системе, должна соответствовать одному из контрактов каталога.

#### II-11. operator

Отвечает за:

- operator-facing command semantics
- cockpit-facing summaries
- operator state projections
- command request surfaces

---

### III. Разрешённые зависимости между слоями

#### III-1. apps/ зависит от:

- `modules/`
- `platform/`
- `ui/` (где применимо)

#### III-2. ui/ зависит от:

- UI contracts
- visual system contracts (theme / surface tokens / semantic tones / workspace primitives)
- API / bridge surfaces
- snapshot/view-model/query surfaces

UI **не должен** напрямую зависеть от exchange adapters, runtime mutation или domain internals.

#### III-3. modules/ могут зависеть от:

- `platform/`
- собственных контрактов
- shared interfaces / events / read models

#### III-4. platform/ не должен зависеть от продуктовой бизнес-семантики

`platform/` предоставляет технический фундамент,  
но не определяет продуктовые торговые решения.

---

### IV. Query / Command Boundary

#### IV-1. Query side

Read-path строится через:

- snapshots
- status surfaces
- projections
- view models
- read-only contracts

#### IV-2. Command side

Write/action path строится через:

- operator requests
- command handlers
- application services
- execution-side orchestration
- policy/risk-gated flows

#### IV-3. UI не может смешивать эти пути

UI:

- читает только query-side surfaces
- инициирует действия только через command-side interfaces

---

### V. Источник истины

#### V-1. UI не источник истины

UI никогда не является source of truth.

#### V-2. Canonical runtime truth

Execution-facing и operator-facing truth должны собираться из canonical runtime surfaces:

- status
- events
- projections
- diagnostics
- replay artifacts

#### V-3. Snapshot/status/event surfaces обязательны

MONTRIX должен строить operator-facing систему вокруг:

- snapshot/state visibility
- event spine
- explain surfaces
- replay surfaces

---

### VI. Trade Authorization Pipeline

Торговое разрешение в MONTRIX не принадлежит одному компоненту.

Сделка считается допустимой только если одновременно выполнены все обязательные условия:

- strategy / decision intent существует
- policy allow подтверждён
- risk allow подтверждён
- system / exchange / readiness позволяют исполнение
- portfolio / ownership / arbitration checks пройдены
- execution path разрешён текущим mode semantics

Канонический pipeline:

`signal / intelligence / strategy detection → decision intent → policy gate → risk gate → readiness gate → portfolio / ownership / arbitration → execution`

---

### VII. Роль intelligence в архитектуре

#### VII-1. Intelligence — отдельный bounded context

`intelligence` **не является**:

- скрытым global core
- execution authority
- альтернативным policy слоем

#### VII-2. Intelligence поставляет context, а не скрытую власть

Intelligence может:

- анализировать
- ранжировать
- рекомендовать
- объяснять
- enrich decision context

**Но не может**:

- обходить policy
- обходить risk
- обходить readiness
- напрямую отправлять execution commands на биржу

#### VII-3. Signal intake — отдельный read-only вход intelligence

Начиная с `v0.4.1`, `modules/signals` содержит первый typed signal intake contract.

Этот слой принимает только observations/context:

- market-derived observations
- strategy-derived observations
- indicator-derived observations
- operator/research reference observations

Signal intake обязан нормализовать source/symbol/venue/timeframe и вернуть
наблюдаемую fate-семантику `accepted / degraded / rejected`.

Signal intake не может:

- создать execution intent
- отправить order submit
- включить strategy auto-enable
- изменить operator arming/release semantics
- записать account/order/fill truth
- открыть UI command path

Все signal read-models обязаны явно удерживать:

- `authority = none`
- `execution_authority = none`

#### VII-4. Signal normalization/freshness — gate качества входного контекста

Начиная с `v0.4.2`, signal intake разделён на два безопасных read-only шага:

1. normalization — привести source/symbol/venue/timeframe/tokens к canonical форме;
2. freshness — определить `fresh / stale / invalid` и посчитать `lag_seconds`.

Этот слой нужен до scoring/ranking/recommendation, чтобы intelligence не строился
на разрозненных `BTC/USDT`, `btcusdt`, `Binance Spot`, `60s` и подобных вариантах.

Normalization/freshness не может:

- открыть stream worker;
- считать stream candidate canonical truth;
- записать account/order/fill truth;
- создать execution intent;
- отправить order submit;
- дать UI command path.

#### VII-5. Shared signal metrics — общий слой факторов до scoring

Начиная с `v0.4.3`, `modules/intelligence` содержит read-only shared metrics layer.

Этот слой получает только accepted normalized signal intake result и выводит
общий metric vector:

- liquidity
- volatility
- momentum
- spread
- freshness
- confidence
- risk_penalty
- market_context

Metrics layer является evidence layer для будущих scoring/ranking/explain surfaces.
Он не является scoring layer и не создаёт rank/recommendation.

Metrics layer не может:

- создать execution intent;
- отправить order submit;
- включить strategy auto-enable;
- открыть UI command path;
- подменить policy/risk/readiness;
- записать account/order/fill truth.

#### VII-6. Deterministic opportunity scoring — score/rank без authority

Начиная с `v0.4.4`, `modules/intelligence/scoring` содержит первый
deterministic no-ML scoring layer поверх shared signal metrics.

Этот слой получает только accepted metrics result и выводит:

- score
- rank_bucket
- contributions
- explanation_inputs
- blockers
- warnings

Scoring layer является read-only guidance layer.
Он не является opportunity candidate model и не является recommendation layer.

Scoring layer не может:

- создать execution intent;
- отправить order submit;
- включить strategy auto-enable;
- открыть UI command path;
- создать scanner worker;
- подменить policy/risk/readiness;
- записать account/order/fill truth.

#### VII-7. Opportunity candidate — кандидат без рекомендации и authority

Начиная с `v0.4.5`, `modules/intelligence/scoring` содержит read-only opportunity candidate layer
поверх deterministic score/rank-bucket.

Этот слой получает только `OpportunityScore` и выводит:

- candidate_id
- candidate_state
- visibility
- score
- rank_bucket
- contributions
- explanation_inputs
- blockers
- warnings

Candidate layer является отдельной моделью наблюдаемой возможности.
Он не является recommendation layer и не является action preview.

Candidate layer не может:

- создать execution intent;
- отправить order submit;
- включить strategy auto-enable;
- открыть UI command path;
- создать scanner worker;
- подменить policy/risk/readiness;
- записать account/order/fill truth.

#### VII-8. Signal fate — наблюдаемая судьба сигнала без authority

Начиная с `v0.4.6`, `modules/intelligence/explanation` содержит read-only signal fate layer.

Этот слой связывает уже существующую цепочку:

- observed
- normalized
- metrics_ready
- scored
- candidate

Fate layer выводит единый trace с steps, final_state, blockers и warnings.
Он нужен для будущих explain/journal/replay surfaces, чтобы MONTRIX мог показать,
где конкретный сигнал был принят, ухудшен, заблокирован, подавлен или стал visible candidate.

Fate layer не может:

- создать execution intent;
- отправить order submit;
- включить strategy auto-enable;
- открыть UI command path;
- создать scanner worker;
- подменить policy/risk/readiness;
- записать account/order/fill truth;
- создать recommendation или action preview.

#### VII-9. Explanation inputs — факты для explain без authority

Начиная с `v0.4.7`, `modules/intelligence/explanation` содержит read-only explanation-input layer
поверх signal fate trace.

Этот слой получает только `SignalFateTrace` и выводит:

- primary_reason_code
- identity facts
- final_state facts
- stage facts
- score facts
- candidate facts
- blocker facts
- warning facts

Explanation inputs нужны для будущих explain/journal/replay surfaces,
чтобы MONTRIX мог показать, из каких фактов собрана судьба сигнала и почему он стал
visible, suppressed или blocked.

Explanation inputs layer не может:

- создать recommendation;
- создать action preview;
- создать execution intent;
- отправить order submit;
- включить strategy auto-enable;
- открыть UI command path;
- создать scanner worker;
- подменить policy/risk/readiness;
- записать account/order/fill truth.

#### VII-10. Intelligence audit trail — проверяемый след без authority

Начиная с `v0.4.8`, `modules/intelligence/explanation` содержит read-only audit trail layer
поверх signal fate trace и explanation inputs.

Этот слой получает только `SignalFateTrace` и `ExplanationInputsResult` и выводит:

- audit_id
- record_kind
- stage
- status
- final_state
- input_summary
- output_summary
- primary_reason_code
- blockers
- warnings

Audit trail нужен для будущих journal/replay/diagnostics surfaces,
чтобы MONTRIX мог восстановить, что пришло, как сигнал был обработан,
какие warnings/blockers возникли и почему authority осталась read-only.

Audit trail layer не может:

- создать recommendation;
- создать action preview;
- создать execution intent;
- отправить order submit;
- включить strategy auto-enable;
- открыть UI command path;
- создать scanner worker;
- подменить policy/risk/readiness;
- записать account/order/fill truth.

#### VII-11. Ranked opportunity read model — сортировка без authority

Начиная с `v0.4.9`, `modules/intelligence/explanation` содержит read-only ranked opportunity read model
поверх candidate, fate, explanation inputs и audit trail.

Этот слой получает только read-only evidence и выводит:

- ranked items
- priority / review / watch sections
- suppressed section
- blocked section
- section_counts
- primary_reason_code
- blockers
- warnings
- audit/explanation counts

Ranked opportunity read model нужен для будущих operator/explain/journal surfaces,
чтобы MONTRIX мог показать, какие candidates стоят выше в очереди внимания,
а какие подавлены или заблокированы.

Ranked read model layer не может:

- создать recommendation;
- создать action preview;
- создать execution intent;
- отправить order submit;
- включить strategy auto-enable;
- открыть UI command path;
- создать scanner worker;
- подменить policy/risk/readiness;
- записать account/order/fill truth.

#### VII-12. Intelligence diagnostics — health summary без authority

Начиная с `v0.4.13`, `modules/intelligence/explanation` содержит read-only intelligence diagnostics layer
поверх ranked opportunity read model.

Этот слой получает только `RankedOpportunityReadModelResult` и выводит:

- health_status
- total_items
- section_counts
- visible_count
- suppressed_count
- blocked_count
- audit_record_total
- explanation_fact_total
- top_blockers
- top_warnings

Diagnostics layer нужен для будущих cockpit/explain/journal surfaces, чтобы MONTRIX мог показать
состояние intelligence pipeline без превращения diagnostics в рекомендацию, action preview или execution path.

Diagnostics layer не может:

- создать recommendation;
- создать action preview;
- создать execution intent;
- отправить order submit;
- включить strategy auto-enable;
- открыть UI command path;
- создать scanner worker;
- подменить policy/risk/readiness;
- записать account/order/fill truth.

#### VII-13. Diagnostics UI surface — screen-facing evidence без command path

Начиная с `v0.4.14`, platform runtime assembler отдаёт `intelligence_diagnostics`
как backend-owned read-only payload, а frontend отображает его во вкладке `Объяснение`
как compact diagnostics panel.

Этот surface:

- строится поверх existing diagnostics read model
- допускает empty diagnostics, если signal source ещё не производит ranked opportunities
- не запускает scanner worker
- не создаёт candidate store
- не добавляет новую top-level вкладку
- не расширяет page height как новый вертикальный блок
- не создаёт UI command path

UI может использовать fallback только как honest unavailable state при отсутствии
`intelligence_diagnostics` в runtime payload.

Начиная с `v0.4.16`, journal-visible diagnostics event также переводится в русский
operator-facing слой: `GREEN / YELLOW / RED` остаются внутренними health codes, но
экранный журнал показывает `НОРМА / ВНИМАНИЕ / БЛОК / НЕТ ДАННЫХ` и русские counters
`всего / видимые / подавлены / блок`.

Начиная с `v0.4.17`, journal runtime events Russian-first sweep переводит весь
screen-facing журнал runtime/market/account/stream/operator событий на русский
operator-facing слой. Внутренние enum/status/reason/source codes остаются стабильными,
но journal boundary отображает русские titles/status/details/source labels.

Этот sweep не меняет:

- backend payload contract;
- runtime semantics;
- stream lifecycle;
- scanner worker;
- account/order/fill truth;
- execution authority;
- UI command path.

#### VII-14. Compact ranked explain surface — read-only очередь внимания

Начиная с `v0.4.18`, platform runtime assembler может отдавать отдельный
`ranked_opportunities` payload поверх уже существующего ranked opportunity read model.
Frontend отображает его во вкладке `Объяснение` как compact ranked opportunities panel.

Этот surface:

- строится поверх existing ranked opportunity read model
- показывает compact attention queue внутри существующей вкладки `Объяснение`
- допускает empty state, если signal source ещё не производит ranked opportunities
- не добавляет новую top-level вкладку
- не расширяет shell navigation
- не запускает scanner worker
- не создаёт candidate store
- не создаёт recommendation, action preview, order submit или UI command path

Full ranked list остаётся future surface и должен жить только внутри fixed-height/scroll-contained
panel или отдельного mature analytics context после Governance Decision.

#### VII-15. Intelligence Runtime Surface Boundary v1

Начиная с `v0.4.19`, platform runtime assembly обязан отделять intelligence runtime surfaces
от общего `platform/runtime/service.py` через отдельный boundary builder.

Минимальная boundary-сборка:

- `ranked_opportunities`
- `intelligence_diagnostics`
- `signal_source_readiness`
- `market_context`

Этот boundary:

- остаётся частью platform-owned read-model assembly
- не меняет runtime API payload shape
- не создаёт новый bounded context
- не запускает scanner worker
- не создаёт signal ingestion runtime
- не создаёт candidate store
- не создаёт recommendation, action preview, order submit или UI command path
- не переносит execution authority в intelligence layer

Цель boundary — не новая функциональность, а сдерживание роста общего runtime assembler,
чтобы будущие signal/source/scanner-readiness surfaces добавлялись через явную
read-only intelligence boundary, а не через разрастание `platform/runtime/service.py`.

#### VII-16. Signal Source Readiness Surface v1

Начиная с `v0.4.21`, intelligence runtime boundary может additionally surfaced
`signal_source_readiness` как отдельный read-only readiness surface
для future signal sources.

Этот surface:

- summarises readiness для `market_derived`, `strategy_derived`, `indicator_derived`,
  `operator_research` и `external_reference`
- может показывать partial / degraded / blocked state даже без scanner worker
- использует уже существующую runtime truth (`market_data_ok`, `time_sync_ok`, primary symbol, strategy context)
- не запускает scanner worker
- не создаёт signal ingestion runtime
- не создаёт recommendation, action preview, order submit или UI command path
- не создаёт execution authority

Следовательно, `signal_source_readiness` является operator guidance surface,
а не ingress-runtime или trading path.

#### VII-17. Market Context Layer v1

Начиная с `v0.4.22`, intelligence runtime boundary может additionally surfaced
`market_context` как отдельный read-only context layer для future signal sources.

Этот surface:

- summarises market regime / liquidity / volatility / spread / 24h change
- может показывать ready / degraded / blocked state
- использует уже существующую runtime market truth для primary symbol
- не запускает scanner worker
- не создаёт signal ingestion runtime
- не создаёт recommendation, action preview, order submit или UI command path
- не создаёт execution authority

Следовательно, `market_context` является operator guidance surface,
а не analytics dashboard, scanner runtime или trading path.

#### VII-17-B. Primary Market Live Candles Surface v1

Начиная с `v0.4.24`, market workspace получает первый настоящий
read-only chart surface: backend читает Binance REST `uiKlines` для выбранного
оператором инструмента и таймфрейма, а UI отображает OHLCV-свечи вместо
декоративного псевдографика.

Этот surface:

- использует локальный backend endpoint `/api/runtime/binance-market-candles`
- поддерживает bounded intervals `1m / 5m / 15m / 1h / 3h`
- выбирает symbol из уже существующего operator market state / вкладки `Рынки`
- не даёт UI прямого Binance network path
- не открывает WebSocket worker или signed user data stream
- не создаёт BUY/SELL, recommendation, action preview, order submit или UI command path
- не создаёт execution authority

Следовательно, это market visualization truth, а не scanner runtime,
strategy trigger или trading path.

#### VII-17-C. Cockpit Open Instruments Strip v1

Начиная с `v0.4.25`, `Кокпит` показывает открытые/активные инструменты
как компактный workspace-state поверх canonical operator market state.

Этот surface:

- хранит `openSymbols` в root shell operator market state
- строит строки из уже существующего `marketsWorkspace.rows`
- отличает active symbol, primary symbol и open symbols
- даёт быстрый переход к графику выбранного инструмента
- не считает open instrument позицией или торговым намерением
- не создаёт scanner, recommendation, action preview, order submit или UI command path
- не создаёт execution authority

Следовательно, это cockpit navigation/awareness surface,
а не trading blotter, signal board или execution path.

#### VII-17-D. Market Chart → Observation Explain Binding v1

Начиная с `v0.4.26`, активный chart surface вкладки `Рынок`
может передавать read-only `marketChartObservation` в root shell,
а вкладка `Объяснение` может показывать, какой именно рынок сейчас объясняется.

Этот binding:

- берёт symbol и timeframe из active chart surface
- берёт candle status/count/last close/range/volume из Binance REST UIKlines payload
- показывает degraded/empty/disabled state как explain truth
- остаётся workspace/explain binding, а не signal ingestion runtime
- не создаёт scanner, recommendation, action preview, order submit или UI command path
- не создаёт execution authority

Следовательно, это explainability bridge между market visualization и operator explanation,
а не trading path или signal scanner.

#### VII-17-E. Signal Observation Intake Binding v1

Начиная с `v0.4.27`, `signal_observation_runtime` может bind один bounded
market-derived observation из текущего backend-owned market truth в уже существующий
`SignalIntakeService`.

Этот binding:

- выбирает только active/primary market observation
- использует текущий runtime `markets` payload
- создаёт typed `SignalObservation` с `source_kind = market_derived`
- пропускает observation через `SignalIntakeService`
- показывает accepted/rejected fate, blockers/warnings и counters
- сохраняет `authority = none` и `execution_authority = none`
- не запускает scanner worker или market-wide ingestion runtime
- не создаёт recommendation, action preview, order submit или UI command path
- не создаёт execution authority

Следовательно, это bounded intake proof, а не signal scanner,
recommendation engine или trading path.

#### VII-17-F. Recommendation Contracts & 0.4.x Closure v1

Начиная с `v0.4.28`, MONTRIX фиксирует read-only recommendation context contract.
Этот contract описывает, какие inputs могут участвовать в explain/audit context,
и какие outputs запрещены.

Contract:

- допускает только explain/audit inputs: signal observation, ranked opportunities, market context, diagnostics и readiness
- запрещает action preview, execution intent, order submit и UI command path
- фиксирует `authority = none` и `execution_authority = none`
- не создаёт торговую рекомендацию или приказ
- закрывает `0.4.x — Intelligence & Signal Foundation`

Следовательно, recommendation context остаётся объяснимым контекстом,
а не trading path, strategy trigger или execution authority.

#### VII-17-G. Assisted Trading Foundation Contract v1

Начиная с `v0.5.0`, MONTRIX открывает стадию `0.5.x — Assisted Trading`
через read-only assisted foundation contract.

Contract:

- фиксирует allowed inputs из operator request preview, manual confirm preview,
  operator action flow preview, recommendation context и execution gate truth
- фиксирует staged lifecycle как contract-only state machine
- запрещает confirm command, cancel command, execution intent, order submit и UI command path
- сохраняет `authority = none` и `execution_authority = none`
- не добавляет POST endpoints или exchange submit
- не создаёт hidden execution authority

Следовательно, `v0.5.0` является stage-entry contract,
а не assisted command path или execution path.

#### VII-18. Signal Observation Runtime Skeleton v1

Начиная с `v0.4.23`, intelligence runtime boundary может additionally surfaced
`signal_observation_runtime` как отдельный read-only runtime skeleton
для future signal observations.

Этот surface:

- summarises canonical observation classes (`market`, `strategy`, `indicator`, `external`)
- показывает `skeleton_only / foundation_ready / waiting` без live ingestion runtime
- не запускает scanner worker
- не создаёт signal ingestion runtime
- не создаёт recommendation, action preview, order submit или UI command path
- не создаёт execution authority

Следовательно, `signal_observation_runtime` является operator guidance surface,
а не scanner runtime, live signal bus или trading path.

#### VII-19. External Intelligence Contour Foundation v1

Начиная с `v0.4.23`, architecture может фиксировать отдельный bounded subsystem
`external_intelligence` для future wallet/profile/user-flow intelligence.

Этот subsystem:

- собирает только read-only foundation descriptors
- future-wise допускает `polymarket_profile_flow`, `hyperliquid_user_flow`,
  `birdeye_wallet_layer`, `etherscan_multichain_explorer`
- поставляет hypothesis-only context
- не создаёт execution intent
- не выбирает final venue / market expression
- не получает execution authority

Следовательно, `external_intelligence` — это не второй trading brain,
а отдельный intelligence contour с жёсткой no-authority границей.

#### VII-20. Future Venue Registry Foundation v1

Начиная с `v0.4.23`, architecture может фиксировать отдельный bounded subsystem
`venues` как read-only foundation под future multi-venue direction.

Этот subsystem:

- surfaces venue registry truth для `binance`, `bybit`, `okx`, `kraken`,
  `coinbase_advanced`, `hyperliquid` и research-only external sources
- различает `operational_now`, `future_only`, `research_extended`,
  `external_intelligence_only`
- не открывает multi-exchange execution path
- не подменяет Binance-first operational truth

Следовательно, `venues` — это foundation under future expansion,
а не ранний multi-exchange execution engine.

---

### VIII. Роль policy и risk

#### VIII-1. Policy — слой разрешений

Policy отвечает за:

- capability/permission semantics
- explicit allow/deny
- traceable reason path
- deny-by-default behavior

#### VIII-2. Risk — отдельный слой ограничений

Risk отвечает за:

- sizing boundaries
- loss limits
- exposure limits
- safety blockers
- execution denial on unsafe conditions

#### VIII-3. Ни UI, ни intelligence не подменяют policy/risk

Это жёсткая граница архитектуры.

---

### IX. Роль operator слоя

#### IX-1. Operator — это не UI-only concept

Operator semantics живут не только в интерфейсе.

Есть отдельный `operator` bounded context, который отвечает за:

- command semantics
- operator request surfaces
- operator-facing summaries
- cockpit-oriented workflows

#### IX-2. UI отображает operator model, но не владеет им

Operator workflow не должен прятаться внутри UI components.

#### IX-3. Operator request surface отделён от execution authority

Начиная с `v0.3.1`, operator cockpit обязан различать:

- request / review surface
- manual confirm surface
- реальную execution authority

Это три разных слоя.

Request surface:
- показывает, что именно оператор собирается провести через canonical path
- показывает review-status, blockers и next steps
- не открывает direct exchange submit
- не подменяет собой confirm/cancel flow более поздних стадий

Начиная с `v0.3.17`, между request surface и manual confirm surface
допустима отдельная **operator action flow preview surface**.

Это не assisted confirm/cancel flow и не новая authority model.

Её задача:
- собрать текущую стадию operator path
- показать, какой следующий шаг допустим сейчас
- связать explain / request preview / manual confirm preview
- честно показать blockers и safe next action
- остаться read-only projection поверх уже существующей canonical truth

Такой слой:
- не вводит UI-owned workflow engine
- не открывает confirm/cancel path стадии `0.5.x`
- не создаёт второй command model рядом с canonical backend path

#### IX-4. Real runtime projection важнее demo-нормы

Начиная с `v0.3.2`, новые screen-facing surfaces должны по возможности строиться
сразу от реальных backend/runtime данных.

Если реальная truth уже доступна через:
- runtime payload
- diagnostics
- canonical preview/projection

то shell обязан выводить именно её.

Если реальная truth ещё не готова,
shell обязан показывать честный unavailable/degraded/not-ready state,
а не выдуманную operational картину.

Начиная с `v0.3.4`, bootstrap shell тоже должен по возможности стартовать
от canonical unavailable/read-only state,
а не от псевдо-боевого demo-first экрана.

#### IX-5. Главный operator cockpit entry screen собирает surfaces, а не изобретает их

Начиная с `v0.3.5`, shell может иметь отдельный главный cockpit entry screen,
но такой экран:

- не создаёт новую business truth
- не дублирует authority path
- не подменяет собой детальные workspace-экраны
- собирает уже существующие canonical surfaces в единую точку чтения состояния

Главный cockpit entry screen обязан сводить в одном месте:
- статус контура
- главную причину
- следующее действие
- краткий market context
- operator request surface
- manual confirm surface
- позиции / journal highlights

Такой экран остаётся explain-first и read-only.

#### IX-6. Cockpit runtime projections собираются backend-слоем, а не shell-слоем

Начиная с `v0.3.18`, operator cockpit может дополнительно читать
отдельную read-only surface `cockpit_projections`,
в которой backend заранее собирает компактные operator-facing summaries для:

- operator path
- portfolio state
- journal/runtime state
- market focus

Обязательные свойства такого слоя:

- он не создаёт новую authority model
- он не открывает confirm/cancel path
- он не заменяет полноценные domain-ledger / journal / replay контуры
- он существует как projection layer поверх уже имеющейся canonical truth
- shell только читает его и не достраивает ad hoc business truth локально

Такой слой нужен для того, чтобы главный cockpit screen
собирал уже готовые runtime-facing summaries,
а не склеивал их заново из разрозненных полей в UI.

---

### X. REAL / assisted / auto architecture

#### X-1. Assisted и auto — это execution modes, а не отдельные архитектуры

MONTRIX не должен иметь две раздельные системы:

- одну для assisted
- одну для auto

Должна быть одна общая архитектура с разными mode semantics.

#### X-2. Bounded autotrade не отменяет pipeline

Даже в auto-mode сделка всё равно обязана проходить:

- policy
- risk
- readiness
- ownership
- explainability / diagnostics path

---

### XI. Recovery / Replay / Journal

#### XI-1. Recovery — часть архитектуры, а не add-on

Recovery / reconcile / orphan detection должны быть архитектурно предусмотрены.

#### XI-2. Replay — не аналитическая игрушка

Replay нужен для:

- incident analysis
- post-mortem
- operator trust
- deterministic reconstruction

#### XI-3. Journal обязателен как системный слой

История решений и событий должна быть архитектурно встроена в систему.

---

### XII. Binance-first архитектурный смысл

Первая боевая линия MONTRIX строится под Binance.

Это означает, что архитектура с самого начала должна учитывать:

- Binance Spot constraints
- filters / precision / minQty / minNotional
- BNB fee context
- exchange readiness
- exchange truth reconciliation
- degraded exchange states
- rate-limit-aware execution semantics

Но это не означает, что Binance-specific логика должна расползаться по всем слоям.  
Она должна быть локализована в соответствующих bounded responsibilities и integrations.

---

### XIII. Архитектурная цельность файлов

#### XIII-1. Архитектурная цельность обязательна

Файлы и модули должны оставаться архитектурно цельными.

#### XIII-2. Запрещены оба перекоса

Запрещены:

- god-files
- file-fragmentation

#### XIII-3. Правило разбиения

Новая единица кода выделяется только по границе ответственности,  
а не “ради маленьких файлов”.

#### XIII-4. Новый путь создаётся только при реальной новой роли

Нельзя создавать путь без самостоятельной архитектурной подответственности.

---

### XIV. Что архитектура MONTRIX запрещает

Архитектура MONTRIX запрещает:

- `giant core/`
- `giant real/`
- UI-driven execution
- intelligence-driven hidden execution
- exchange submit из UI
- state authority inside frontend
- смешение domain/runtime/integrations в одном месте
- параллельные authority models
- скрытый второй execution pipeline

---

### XV. Итог

Архитектура MONTRIX должна обеспечивать одновременно:

- боевой execution path
- bounded automation
- сильный operator cockpit
- explainability
- observability
- replayability
- Binance-first operational truth
- чёткое разделение authority boundaries

MONTRIX строится как единый продукт,  
но с жёсткими архитектурными границами между:

- intelligence
- policy
- risk
- execution
- UI
- operator semantics
- runtime truth
