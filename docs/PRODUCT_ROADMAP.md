# MONTRIX — Product Roadmap

## Статус документа
- Статус: CANONICAL
- Тип: дорожная карта
- Область: продуктовая эволюция
- Уровень: изменяемый только через Governance Decision

---

## Назначение документа

Этот документ описывает:

- стадии развития MONTRIX
- порядок добавления возможностей
- что считается завершением стадии
- как проект идёт от foundation к first real product release

Документ **не описывает**:
- абсолютные законы системы (см. `INVARIANTS.md`)
- архитектурные границы (см. `ARCHITECTURE.md`)
- процесс изменений (см. `GOVERNANCE.md`)
- текущий оперативный статус версии (см. `SSOT.md`)

---

## Базовый принцип roadmap

> **MONTRIX развивается по стадиям,  
> от меньшего риска к большему,  
> при сохранении explainability, safety и operator trust.**

Roadmap не является списком желаний.  
Roadmap определяет допустимую последовательность усложнения продукта.

---

## Общий принцип версионирования

Номер версии проекта обычно следует активной стадии Roadmap.

Базовая логика:

- `0.1.x` — Foundation & Canon
- `0.2.x` — Execution & Risk Foundation
- `0.3.x` — Operator Cockpit Foundation
- `0.4.x` — Intelligence & Signal Foundation
- `0.5.x` — Assisted Trading
- `0.6.x` — Binance REAL Foundation
- `0.7.x` — One Real Strategy
- `0.8.x` — Bounded Autotrade Stabilization
- `0.9.x` — Product Hardening
- `1.0.x` — First Real Product Release

Допустимое исключение:
- при переходе между стадиями может существовать короткое окно,
  где semver ещё на предыдущей линии, а следующая стадия уже зафиксирована как активная в `SSOT.md`.

Это окно должно быть явно отражено в `SSOT.md`.

---

## Definition of Done для стадии

Стадия считается завершённой, если:

- её ключевые цели реализованы **или формально перенесены** с явной причиной
- новые capability surfaces наблюдаемы
- новые capability surfaces объяснимы
- не нарушены инварианты из `INVARIANTS.md`
- нет hidden execution paths
- есть операторски понятный путь использования
- при real-facing изменениях существует безопасный rollback / fail-closed path

---

## Shell Growth Policy

Текущая ближайшая рамка top-level shell — 7 вкладок:

- `Кокпит`
- `Рынок`
- `Портфель`
- `Стратегия`
- `Объяснение`
- `Журнал`
- `Рынки`

Зрелая target-структура главного shell может вырасти до 11 вкладок:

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

Расширение top-level shell разрешено только поэтапно. Новая вкладка добавляется
только если у неё есть самостоятельная operator value и она не является просто
новым backend/read-model block, который можно честно встроить в существующую вкладку.

Второй уровень (`Исполнение`, `Replay`, `Контроль`, `Уведомления`, `Скринер`, `Аккаунт`)
и внутренние подпространства (`Позиции`, `Сделки`, `Сигналы`, `Безопасность`,
`Готовность`, `Политики`, `Подключения`, `Интеграции`, `Данные`, `Архив`,
`Отчёты`, `Рабочие пространства`) не считаются top-level вкладками.

Фундамент будущего роста должен закладываться заранее через:

- `screen registry`
- `block registry`
- `truth layers`
- `settings layer`
- `layout engine`
- `feature flags`

Но наличие такого foundation не расширяет sidebar само по себе.

---

## ✅ 0.1.x — Foundation & Canon

### Цель
Зафиксировать MONTRIX как новый продукт:
- по смыслу,
- по канону,
- по архитектуре,
- по operational direction,
- и по стартовой release discipline.

### Содержимое
- canonical document set
- SSOT discipline
- product formula
- governance
- invariants
- architecture
- roadmap
- Binance-first policy
- Russian-first UI rule
- REAL execution base semantics
- intelligence framework base semantics
- observability / diagnostics principles
- style consistency rules
- archive-based process discipline

### Обязательные deliverables стадии
К завершению стадии должны существовать и быть согласованы между собой:

- `README.md`
- `docs/SSOT.md`
- `docs/PRODUCT_VISION.md`
- `docs/INVARIANTS.md`
- `docs/GOVERNANCE.md`
- `docs/ARCHITECTURE.md`
- `docs/PRODUCT_ROADMAP.md`
- `docs/BINANCE_FIRST.md`
- `docs/REAL_EXECUTION.md`
- `docs/INTELLIGENCE_FRAMEWORK.md`
- `docs/UI_CONTRACT.md`
- `docs/OBSERVABILITY_AND_DIAGNOSTICS.md`

Также должны быть явно зафиксированы:
- состав канона
- read order канона
- semver + SSOT update discipline
- contract-first rule
- archive-as-SSOT rule when snapshot is provided
- единый стиль канонических документов
- product formula MONTRIX
- Binance-first direction
- Russian-first UI rule

### Definition of Done
Стадия `0.1.x` считается завершённой, если:

- существует весь канонический набор документов
- между каноническими документами нет явных смысловых противоречий
- текущая стадия и `Next` согласованы в `docs/SSOT.md`
- структура проекта согласована с `docs/ARCHITECTURE.md`
- product formula MONTRIX зафиксирована явно
- UI boundary зафиксирован явно
- REAL execution base contract зафиксирован явно
- intelligence не имеет hidden execution authority
- observability и diagnostics зафиксированы как обязательные свойства системы
- дальнейшие стадии можно реализовывать без повторного “переизобретения смысла проекта”

### Запрещено
- неканоническая document sprawl
- скрытая смена product semantics
- реализация поведения без контрактного основания
- расширение execution authority без документной фиксации
- создание параллельного источника истины рядом с каноном

---

## ✅ 0.2.x — Execution & Risk Foundation

### Цель
Построить execution/risk фундамент без hidden authority.

### Содержимое
- execution pipeline skeleton
- policy gate foundation
- risk gate foundation
- readiness gate foundation
- one-position-per-instrument contract
- ownership model foundation
- fail-closed execution deny-paths
- Binance-specific filter/precheck foundation
- operator-visible blockers
- risk reason registry
- baseline safe/degraded states
- document-level reference-product foundation
- future exchange capability foundation without breaking Binance-first path
- exchange-doc reference set foundation
- document-level foundation for canonical risk tiers: minimal / moderate / risky
- reference-product intake mapped to risk-tier suitability
- expanded research layer foundation for weakly covered classes
- non-canonical research coverage for DEX / MEV / on-chain / support / compliance / AI-assistant zones

### Definition of Done
- каждое execution-facing действие проходит через один canonical gate path
- unknown / invalid / stale state блокирует execution
- risk и policy не обходятся
- execution diagnostics surfaced оператору
- канон явно фиксирует reference-product intake policy
- канон явно фиксирует future multi-exchange capability direction
- канон явно фиксирует exchange-doc reference set для первых целевых интеграций
- канон явно фиксирует три risk tiers и их product meaning
- reference-product patterns классифицируются по risk-tier suitability
- expanded research layer явно отделён от канона
- weakly covered classes получили non-canonical research coverage

### Запрещено
- прямой exchange submit вне canonical path
- hidden auto execution
- UI authority drift

---

## ✅ 0.3.x — Operator Cockpit Foundation

### Цель
Собрать первый полноценный operator cockpit.

### Содержимое
- главный операторский статусный экран
- explain-first surfaces
- why-not surfaces
- journal foundation
- portfolio overview foundation
- market / chart workspace foundation
- operator request surfaces
- manual confirm surface
- русский UI как основной presentation language
- deterministic command/query separation in operator UX

### Definition of Done
- оператор может понять:
  - что происходит
  - что разрешено
  - что заблокировано
  - почему
  - что делать дальше
- UI не получает direct execution authority
- основные screen-facing элементы на русском

### Запрещено
- settings-as-hidden-control
- UI-owned business truth
- красивые, но ложные explain surfaces

---

## ✅ 0.4.x — Intelligence & Signal Foundation

### Цель
Построить intelligence-layer как bounded context,
не превращая его в hidden execution engine.

### Содержимое
- typed signal intake contract — ✅ foundation closed in `v0.4.1`
- signal normalization & freshness — ✅ foundation closed in `v0.4.2`
- shared metrics layer — ✅ foundation closed in `v0.4.3`
- deterministic opportunity scoring — ✅ foundation closed in `v0.4.4`
- opportunity candidate model — ✅ foundation closed in `v0.4.5`
- signal fate model — ✅ foundation closed in `v0.4.6`
- explanation inputs — ✅ foundation closed in `v0.4.7`
- intelligence audit trail — ✅ foundation closed in `v0.4.8`
- ranked opportunity surfaces — ✅ foundation closed in `v0.4.9`
- signal observation intake binding — ✅ foundation closed in `v0.4.27`
- recommendation contracts — ✅ foundation closed in `v0.4.28`
- intelligence diagnostics — ✅ foundation closed in `v0.4.13`
- diagnostics UI surface — ✅ foundation closed in `v0.4.14`
- diagnostics UI Russian-first validation — ✅ foundation closed in `v0.4.15`
- journal diagnostics Russian-first follow-up — ✅ foundation closed in `v0.4.16`
- journal runtime events Russian-first sweep — ✅ foundation closed in `v0.4.17`
- compact ranked explain surface — ✅ foundation closed in `v0.4.18`
- intelligence runtime surface boundary — ✅ foundation closed in `v0.4.19`
- time sync guard & repair assistant — ✅ foundation closed in `v0.4.20`
- signal source readiness surface — ✅ foundation closed in `v0.4.21`
- market context layer — ✅ foundation closed in `v0.4.22`
- primary market live candles surface — ✅ foundation closed in `v0.4.24`
- cockpit open instruments strip — ✅ foundation closed in `v0.4.25`
- market chart observation explain binding — ✅ foundation closed in `v0.4.26`
- signal observation intake binding — ✅ foundation closed in `v0.4.27`
- signal observation runtime skeleton — ✅ foundation closed in `v0.4.23`
- external intelligence contour foundation — ✅ foundation closed in `v0.4.23`
- future venue registry foundation — ✅ foundation closed in `v0.4.23`

### Definition of Done
- первый typed signal intake contract существует как read-only no-authority foundation
- signal normalization/freshness существует как read-only no-authority foundation
- shared metrics layer существует как read-only no-authority foundation
- deterministic scoring/ranking существует как read-only no-authority foundation
- opportunity candidate model существует как read-only no-authority foundation
- signal fate model существует как read-only no-authority foundation
- explanation inputs model существует как read-only no-authority foundation
- intelligence audit trail существует как read-only no-authority foundation
- ranked opportunity read model существует как read-only no-authority foundation
- intelligence diagnostics существует как read-only no-authority foundation
- diagnostics UI surface существует как read-only no-authority screen-facing foundation
- diagnostics UI surface прошёл русский-first validation без расширения shell
- journal diagnostics event прошёл русский-first validation без нового UI surface
- journal runtime events Russian-first sweep переводит screen-facing runtime/market/account/stream/operator event rows без нового UI surface
- compact ranked explain surface показывает read-only очередь внимания без новой top-level вкладки или UI command path
- intelligence runtime surface boundary отделяет ranked/diagnostics runtime surfaces от общего runtime assembler без изменения payload shape или authority
- time sync guard показывает offset/threshold/repair path без hidden OS mutation, UI command path или execution authority
- signal source readiness surface показывает future source classes как ready / waiting / blocked / research_only без запуска scanner worker, signal ingestion runtime, recommendation, action preview, UI command path или execution authority
- market context layer показывает regime / liquidity / volatility / spread / 24h change как read-only context package без scanner worker, signal ingestion runtime, recommendation, action preview, UI command path или execution authority
- primary market live candles surface заменяет псевдографик вкладки `Рынок` на backend-owned Binance REST `uiKlines` candles для выбранного инструмента и таймфрейма без WebSocket worker, signed user data stream, BUY/SELL, action preview, order submit, UI command path или execution authority
- cockpit open instruments strip показывает открытые/активные инструменты как компактный workspace-state в `Кокпите` без подмены их позициями, сигналами, recommendation, action preview, order submit, UI command path или execution authority
- market chart observation explain binding показывает во вкладке `Объяснение`, какой active chart сейчас объясняется: symbol, timeframe, candles status, candle count, last close/range/volume/source/authority без scanner worker, signal ingestion runtime, recommendation, action preview, order submit, UI command path или execution authority
- signal observation intake binding пропускает один bounded market-derived observation через `SignalIntakeService`, показывает accepted/rejected fate и blockers/warnings без scanner worker, market-wide ingestion runtime, recommendation, action preview, order submit, UI command path или execution authority
- signals и recommendations имеют наблюдаемую судьбу
- recommendation contracts задают read-only recommendation context без order submit, action preview, UI command path или execution authority
- intelligence enriches decisioning, but does not bypass policy/risk/execution
- explain может показать, откуда взялся recommendation context

### Запрещено
- intelligence-driven direct execution
- скрытое auto-enable стратегий
- неаудируемое “лучшее решение системы”

---

## 🚧 0.5.x — Assisted Trading

### Цель
Запустить первый безопасный assisted trading path.

### Содержимое
- assisted trading foundation contract — ✅ foundation opened in `v0.5.0`
- assisted mode semantics
- operator request → review → confirm flow
- explicit action preview
- confirm / cancel path
- explain before action
- journal / audit for assisted actions
- blocking reasons surfaced before confirm
- kill-switch / hard stop integrated into assisted path

### Definition of Done
- assisted trading foundation contract фиксирует allowed inputs / staged lifecycle / forbidden outputs без confirm/cancel command, order submit, UI command path или execution authority
- каждая assisted action:
  - явна
  - подтверждаема
  - объяснима
  - журналируема
- без confirm нет real execution

### Запрещено
- implicit consent
- hidden confirm shortcuts
- misleading operator UX

---

## 🚧 0.6.x — Binance REAL Foundation

### Цель
Поднять базовый Binance real-money execution foundation.

### Содержимое
- Binance Spot adapter foundation
- Binance filters / precision / minQty / minNotional enforcement
- connectivity/readiness diagnostics
- balance / asset visibility
- BNB fee-operational logic
- exchange truth reconciliation foundation
- restart-safe execution readiness
- degraded exchange states surfaced to operator

### Definition of Done
- system can safely prepare and gate Binance real execution
- exchange truth and local truth are comparable and diagnosable
- degraded exchange states block execution correctly

### Запрещено
- optimistic real execution without reconciliation semantics
- ignoring exchange constraints
- exchange IO hidden outside canonical path

---

## 🚧 0.7.x — One Real Strategy

### Цель
Запустить одну первую реальную стратегию в controlled режиме.

На этой стадии первой canonical real strategy MONTRIX фиксируется:

- `Rocket + 2 Anchors` (из `STRATEGY_CATALOG.md`)

Выбор иной стратегии для версии 1.0.0 требует отдельного Governance Decision.

### Содержимое
- одна canonical real strategy: `Rocket + 2 Anchors`
- strategy lifecycle
- ownership semantics
- position lifecycle
- signal acceptance/rejection semantics
- manage-only after stop
- strategy/operator workflow for one real strategy
- recovery and orphan handling for этой стратегии
- baseline parameter source discipline
- Binance-first normalization of strategy parameters
- bounded parameter adaptation rules without hidden drift

### Обязательные deliverables стадии
К завершению стадии должны быть зафиксированы и наблюдаемы:

- first real strategy identity
- baseline parameter contract
- strategy ownership model
- one-position-per-instrument behavior
- signal fate for this strategy
- strategy block / disable / manage-only semantics
- recovery / orphan handling for этой стратегии
- operator-facing diagnostics for strategy state
- explain path for strategy decisions

### Definition of Done
- `Rocket + 2 Anchors` реально может жить end-to-end в canonical real path
- параметры стратегии имеют явный baseline source
- Binance constraints учтены в реальном path стратегии
- все состояния стратегии объяснимы
- ownership однозначен
- одна стратегия не разрушает risk / ownership / operator clarity
- strategy parameter changes не происходят скрыто
- operator может понять:
  - почему стратегия активна или неактивна
  - почему вход разрешён или запрещён
  - почему позиция сопровождается или не сопровождается

### Запрещено
- multiple real strategies simultaneously as baseline
- strategy conflict chaos
- uncontrolled re-entry semantics
- hidden parameter drift
- подмена `Rocket + 2 Anchors` другой первой стратегией без отдельной фиксации в каноне и `docs/SSOT.md`

---

## 🚧 0.8.x — Bounded Autotrade Stabilization

### Цель
Перевести одну реальную стратегию в bounded autotrade с устойчивым, наблюдаемым и operator-trustworthy поведением.

На этой стадии bounded autotrade строится только вокруг:

- `Rocket + 2 Anchors`

Стартовая practical-конфигурация этой стадии:
- bounded autotrade на небольшом капитале
- базовая валюта: `USDT`
- валюта комиссии: `BNB`
- operator UI — плотный terminal/scalping-style

### Содержимое
- bounded auto mode semantics
- assisted vs auto separation
- explicit operator-visible readiness for auto
- operator veto / hard stop supremacy
- stable auto gating
- execution/reasoning observability for auto mode
- reconciliation and restart safety under auto mode
- stable operator-facing diagnostics
- bounded parameter adaptation without hidden drift
- no-hidden-authority validation for auto path
- auto-mode explain, journal and replay completeness

### Обязательные deliverables стадии
К завершению стадии должны быть зафиксированы и наблюдаемы:

- auto readiness surface
- bounded auto enable/disable semantics
- explicit operator-visible auto state
- auto gating diagnostics
- explain trail for every auto action
- journal trail for every auto action
- replay-suitable history for auto actions
- hard stop behavior under auto mode
- degraded / stale / reconcile blockers under auto mode
- restart-safe bounded auto behavior
- separation between assisted and auto workflows

### Definition of Done
- bounded auto работает без hidden path
- каждый auto action explainable
- каждый auto action journaled
- operator retains trust and visibility
- stop / hard stop / degraded conditions behave deterministically
- restart / reconcile не создают hidden auto behavior
- assisted and auto semantics не смешиваются
- `Rocket + 2 Anchors` в auto mode не нарушает:
  - one-position-per-instrument rule
  - ownership clarity
  - policy / risk / readiness gating
  - operator-visible truth
- auto path пригоден для replay и post-mortem

### Запрещено
- uncontrolled multi-strategy autotrading
- hidden auto activation
- silent mode transitions
- auto behavior without explain trail
- auto behavior without journal trail
- auto behavior that cannot be reconstructed post-factum

---

## 🚧 0.9.x — Product Hardening

### Цель
Сделать продукт устойчивым и operator-trustworthy перед first release.

### Содержимое
- invariant validation surfaces
- replay hardening
- explain completeness checks
- UI/snapshot consistency checks
- recovery hardening
- portfolio/risk visibility hardening
- no-drift / no-hidden-authority hardening
- performance and stability hardening
- docs/contract sync hardening

### Definition of Done
- продукт не вводит оператора в заблуждение
- explain/replay/diagnostics достаточны для post-mortem
- hidden authority paths отсутствуют
- snapshot/UI divergence не допускается

### Запрещено
- shipping with unresolved authority ambiguity
- shipping with operator-confusing UI semantics
- shipping with silent degraded behavior

---

## 🚧 1.0.x — First Real Product Release

### Цель
Собрать первый честный, устойчивый и боевой релиз MONTRIX.

Этот релиз должен означать не “демо готово”, а:
- реальный money-path работает
- operator понимает систему
- bounded auto контролируем
- trust model не нарушена
- используется ровно одна стратегия из `STRATEGY_CATALOG.md`, выбранная Governance Decision

### Содержимое
- один рабочий real-money strategy path
- первая canonical real strategy: `Rocket + 2 Anchors`
- Binance-first controlled execution
- bounded autotrade for one strategy
- bounded autotrade на небольшом капитале
- базовая валюта первого real path: `USDT`
- валюта комиссии первого real path: `BNB`
- operator cockpit
- плотный terminal/scalping-style UI
- journal / replay / explain
- clear portfolio/risk view
- Russian-first operator experience
- trustable action-to-explain linkage
- no hidden execution paths
- release-grade diagnostics
- release-grade restart/reconcile behavior

### Обязательные deliverables стадии
К завершению стадии должны существовать и быть проверяемы:

- один end-to-end real-money path
- одна canonical bounded-auto strategy
- operator-visible system state
- operator-visible blockers
- operator-visible auto state
- explain surfaces for trade allow / deny / block
- journal surfaces
- replay / incident surfaces
- portfolio and balance visibility
- stop / hard stop / manage-only semantics
- recovery / reconcile semantics
- release-suitable Binance readiness diagnostics

### Definition of Done
- система выполняет реальные сделки в рамках разрешённой модели
- `Rocket + 2 Anchors` является единственной canonical auto-capable strategy first release
- operator понимает текущее состояние и причины решений
- snapshot/status/explain отражают реальность
- stop / hard stop / recovery / reconcile работают надёжно
- UI не даёт ложного ощущения контроля или ложного ощущения готовности
- bounded auto устойчив и не нарушает invariants
- нет hidden execution paths
- нет hidden authority paths
- каждый critical action:
  - explainable
  - journaled
  - diagnostically visible
  - reconstructable post-factum
- Binance-first path достаточно устойчив для реальной эксплуатации в рамках first release scope

### Release blockers
First release не может считаться состоявшимся, если присутствует хотя бы одно из следующего:

- hidden execution path
- hidden authority path
- unexplained auto actions
- reconcile/restart ambiguity
- ownership ambiguity
- operator-confusing UI semantics
- stale or misleading readiness surfaces
- inability to reconstruct critical trading behavior

---

## Post-1.0 направления

Следующие направления допустимы только после first release
и только без разрушения базовой trust model:

- multi-strategy real trading
- adaptive capital allocation
- richer portfolio arbitration
- broader exchange coverage
- advanced intelligence / ML
- deeper strategy auto-selection
- post-1.0 operator automation improvements

### Future Adaptive Autonomy Target

Зрелая цель MONTRIX включает explicit bounded adaptive autonomy.

Целевое поведение зрелого продукта:

- режим по умолчанию — assistive: MONTRIX предлагает действия, но execution требует confirm
- full autonomy включается отдельно
- в autonomous mode MONTRIX может сам включать любые стратегии из каталога,
  если они прошли strategy / policy / risk / readiness gates
- если стратегия находится в autonomous mode, MONTRIX может менять любые её параметры
- MONTRIX может перераспределять весь доступный капитал при green global gates,
  но только между стратегиями в autonomous mode
- manual confirm для крупных autonomous changes не требуется,
  если стратегия находится в autonomous mode и gates зелёные
- Soft stop запрещает новые действия и отменяет открытые заявки без закрытия позиций
- Hard stop запрещает новые действия, отменяет открытые заявки и закрывает позиции
- auto-rollback к последнему stable strategy/capital/parameter profile допустим
  при drawdown, repeated rejects, degraded readiness, abnormal slippage,
  strategy underperformance или других policy/risk triggers

Этот target не отменяет текущие запреты ранних стадий.
До появления canonical autonomy authority любые hidden auto-enable, hidden parameter mutation,
capital reallocation без gates, UI-owned execution path и unaudited autonomous action запрещены.

---

## Жёсткие ограничения roadmap

### 1. One real strategy first
До first release проект не распыляется на множество боевых стратегий.

### 2. Binance-first
До first stable release проект не размывает основной money-path на много бирж.

### 3. Explainability mandatory
Ни одна стадия не может получить real-facing расширение без explainability.

### 4. Trust before convenience
Нельзя добавлять удобство ценой потери прозрачности.

### 5. No hidden acceleration
Нельзя “ускорить roadmap”, скрыто ослабив safety / risk / explain boundaries.

---

## Итог

Roadmap MONTRIX — это путь:

- от канона
- к execution foundation
- к operator cockpit
- к intelligence foundation
- к assisted mode
- к Binance REAL foundation
- к одной real strategy
- к bounded autotrade
- к hardening
- к first real product release

Именно в таком порядке MONTRIX остаётся:
- боевым,
- объяснимым,
- безопасным,
- и доверяемым.