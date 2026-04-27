# MONTRIX — REAL Execution

## Статус документа
- Статус: CANONICAL
- Тип: нормативный
- Область: real execution, реальные сделки, operator/execution semantics
- Уровень: изменяемый только через Governance Decision

---

## Назначение документа

Этот документ описывает:

- как MONTRIX работает в REAL-контуре
- какие execution modes допустимы
- как устроены START / STOP / SAFE / HARD STOP semantics
- какие гейты обязательны перед реальной сделкой
- как живут ownership, reconcile, recovery и bounded autotrade
- как именно real-money path должен оставаться explainable и fail-closed

Документ **не описывает**:
- общую архитектуру системы (см. `ARCHITECTURE.md`)
- абсолютные инварианты (см. `INVARIANTS.md`)
- intelligence-layer semantics (см. `INTELLIGENCE_FRAMEWORK.md`)
- UI visual contract (см. `UI_CONTRACT.md`)

---

## Базовый принцип REAL

> **REAL в MONTRIX — это не просто отправка ордера,  
> а строго gated, explainable и fail-closed execution path.**

Реальная торговля разрешена только при одновременном соблюдении:

- policy allow
- risk allow
- readiness allow
- корректной mode semantics
- explainability / diagnostics path
- operator-visible truth

---

## I. REAL modes

### I-1. Manual / Operator-Controlled
Режим, в котором:
- оператор инициирует действие
- система показывает параметры действия
- execution идёт только через разрешённый command path
- все safety / policy / risk gates обязательны

### I-2. Assisted
Режим, в котором:
- система формирует recommendation / intent / proposal
- человек явно подтверждает действие
- без confirm execution невозможен

Начиная с `v0.5.0`, Assisted Trading Foundation Contract v1 фиксирует только
read-only stage-entry semantics. Это contract-only layer: allowed inputs и staged lifecycle
описаны, но confirm/cancel commands, execution intent, order submit, UI command path
и execution authority остаются закрыты.

### I-3. Bounded Auto
Режим, в котором:
- система может исполнять сделки без per-trade confirm
- но только в явно разрешённом bounded режиме
- только для разрешённой стратегии и разрешённого execution path
- с полным explain / journal / diagnostics следом

### I-4. Unbounded autonomous trading запрещён
На первом real product path запрещён:
- неконтролируемый multi-strategy auto mode
- silent autonomous enablement
- hidden expansion of auto authority

### I-5. Future Adaptive Autonomy Contract
Начиная с `v0.4.12`, зрелая автономность MONTRIX фиксируется как допустимая
future product target, но только как **explicit bounded adaptive autonomy**.

Это означает, что MONTRIX в зрелой версии может сам:

- включать и отключать стратегии из каталога
- менять параметры автономных стратегий
- перераспределять весь доступный капитал внутри autonomous strategy pool
- действовать без per-action manual confirm
- автоматически откатываться к stable profile при нарушении условий

Но такое поведение допустимо только если одновременно выполнены условия:

- autonomous mode явно включён отдельно от assistive mode
- стратегия находится в autonomous mode или включается через canonical autonomy gate
- strategy / policy / risk / readiness gates зелёные
- capital reallocation происходит только между autonomous strategies
- action видим оператору через state / journal / audit / explain surfaces
- существует rollback profile
- существуют Soft stop и Hard stop semantics
- hidden authority path отсутствует

Режим по умолчанию остаётся assistive:
MONTRIX предлагает действия, но execution-facing действие требует confirm.

Full autonomy включается отдельно.
В autonomous mode manual confirm для крупных изменений не требуется,
если gates зелёные и действие находится внутри canonical autonomy authority.

Soft stop означает:

- запретить новые действия
- отменить открытые заявки
- не закрывать позиции автоматически

Hard stop означает:

- запретить новые действия
- отменить открытые заявки
- закрыть позиции по canonical safe-close semantics

Rollback semantics:

- MONTRIX хранит последний stable strategy/capital/parameter profile
- MONTRIX может автоматически откатиться к нему при drawdown, repeated rejects,
  degraded readiness, abnormal slippage, strategy underperformance или других
  policy/risk triggers

Скрытая автономность остаётся запрещённой навсегда.
Явно включённая bounded adaptive autonomy является допустимой зрелой целью продукта.

---

## II. START / STOP / HARD STOP semantics

### II-1. START
`START` означает:
- разрешение на новые REAL-сделки в рамках текущего режима
- но не отменяет policy / risk / readiness gates

`START` не означает:
- что система обязательно сразу откроет сделку
- что убраны блокировки
- что риск уже разрешён

### II-2. STOP
`STOP` означает:
- новые сделки запрещены
- existing positions продолжают сопровождение по canonical semantics
- стратегии переходят в режим no-new-entry / manage-only

### II-3. STOP не равен force close
Обычный `STOP` не обязан немедленно закрывать все позиции,
если это не предусмотрено отдельной safety/emergency semantics.

### II-4. HARD STOP
`HARD STOP` имеет абсолютный приоритет.

Он означает:
- новые REAL-сделки запрещены
- никакой hidden auto-resume невозможен
- система остаётся в stop semantics, пока canonical conditions не разрешат дальнейшее действие

### II-5. После ручного STOP auto-resume не допускается скрыто
Если оператор вручную остановил торговлю,
система не имеет права вернуться к активному execution path “сама по себе”,
если это не согласовано каноническим mode contract.

---

## III. Execution gate pipeline

Любое real execution-facing действие обязано проходить через следующий pipeline:

```text
intent / proposed action
→ policy gate
→ risk gate
→ readiness gate
→ ownership / portfolio / arbitration checks
→ execution allow
→ exchange submit
```

### III-0. Future multi-exchange rule for REAL
Даже если текущий боевой путь Binance-first,
execution contract уже сейчас должен различать:

- common execution semantics
- exchange-specific precheck semantics
- exchange-specific rejection semantics
- reconciliation semantics
- operator-facing exchange diagnostics

Это не означает немедленную multi-exchange реализацию.

Это означает запрет на такой execution design,
который потом невозможно расширить без второго hidden pipeline.

### III-0-B. External intelligence не владеет final expression
Начиная с `v0.4.23`, future external-intelligence contour может поставлять
только opportunity/hypothesis context.

Он не может:

- выбрать final venue
- выбрать final spot/perpetual expression
- создать execution intent
- создать exchange submit
- обойти policy / risk / readiness gates

Final expression остаётся у MONTRIX core.
Следовательно, внешний контур может усиливать REAL decisioning,
но не становится самостоятельным execution engine.

### III-0-A. Risk tier awareness for REAL
Execution contract должен быть совместим с каноническими режимами:

- `minimal_risk`
- `moderate_risk`
- `risky`

Это не означает три разных hidden execution pipeline.

Это означает,
что один canonical execution path
должен уметь применять разные ограничения,
лимиты, blockers и arming requirements
в зависимости от risk tier.

`moderate_risk` может использовать всё,
что допустимо для `minimal_risk`.

`risky` может использовать всё,
что допустимо для `moderate_risk` и `minimal_risk`.

Обратное наследование запрещено.

### III-1. Policy gate обязателен
Должно существовать явное policy allow/deny решение.

### III-2. Risk gate обязателен
Каждая real-facing сделка должна иметь явный risk verdict.

### III-3. Readiness gate обязателен
Даже при наличии policy/risk allow execution запрещён,
если:
- exchange не готов
- system state не подтверждён
- reconcile не завершён
- snapshot/runtime truth несовместимы или stale

### III-4. Unknown execution reason запрещает execution
Неизвестный reason code или невалидный verdict
не может считаться execution-ready.

### III-5. Baseline Canonical Execution Gate v1 (v0.2.0)
На стадии `v0.2.0` MONTRIX уже обязан иметь минимальный runtime-bearing gate path,
в котором:

- request описан typed execution model
- policy gate проверяет допустимость action/mode
- risk gate проверяет quantity limit и ownership conflict
- readiness gate fail-closed блокирует stale / unsynced / safe-mode state
- deny-path возвращает machine-readable blocker codes
- bootstrap способен собрать этот path без placeholder no-op

Этот baseline gate:

- ещё не равен exchange submit
- ещё не означает Binance integration
- уже считается обязательным canonical foundation для любого следующего REAL-facing слоя

### III-6. Safe / Degraded / Why-Not Truth Surface v1 (v0.2.1)
Начиная с `v0.2.1`, execution-facing verdict обязан не только вернуть `allowed / denied`,
но и отдать typed explain truth:

- primary blocker
- secondary blockers
- safe-state truth
- degraded-state truth
- readiness booleans (`runtime_ready / market_data_fresh / portfolio_synced`)

Это нужно для того, чтобы operator cockpit, explain panels и будущие Binance-facing precheck layers
опирались на один canonical backend contract, а не на shell-level эвристики.

### III-7. Binance Precheck / Filters Foundation v1 (v0.2.2)
Начиная с `v0.2.2`, canonical execution gate обязан получить baseline Binance-facing precheck слой,
который до любого submit path умеет вернуть:

- exchange capability truth
- symbol support verdict
- `minQty` / `stepSize` / `minNotional` baseline precheck
- exchange-facing blocker codes без сетевого вызова и без direct submit

Этот слой нужен для того, чтобы первый Binance-first execution path уже на стадии `0.2.x`
учитывал реальные биржевые ограничения, но ещё не превращался в real submit integration.

### III-8. Readiness Evidence Package v1 (v0.2.3)
Начиная с `v0.2.3`, readiness contract обязан вернуть не только `allow / deny`,
но и typed evidence package, в котором есть:

- checked-at
- source
- blocker codes
- warning codes
- remediation / next action truth
- evidence items для runtime / market / portfolio / safe mode

Это нужно для того, чтобы operator cockpit и explain surfaces
показывали не просто итоговый readiness verdict,
а проверяемую evidence-модель с источником и свежестью readiness truth.

### III-9. Ownership / Reservation Foundation v1 (v0.2.4)
Начиная с `v0.2.4`, canonical execution gate обязан удерживать typed ownership / reservation truth,
в котором есть:

- reservation state
- reservation owner / symbol / reservation_id
- release-pending semantics
- ownership-aware deny codes

Это нужно для того, чтобы следующий confirm / arming / real-start слой строился
не поверх ad-hoc символических блокировок, а поверх одного canonical ownership contract.


### III-10. Execution Intent Lifecycle v1 (v0.2.5)
Начиная с `v0.2.5`, canonical execution gate обязан дополнительно удерживать typed
execution intent lifecycle truth, в котором есть:

- intent state
- intent_id
- reservation linkage
- confirm-required semantics
- terminal lifecycle semantics

Это нужно для того, чтобы следующий confirm / arming / real-start слой строился
не поверх неявных промежуточных состояний, а поверх одного canonical execution intent contract.


### III-11. Operator Arming / Release Semantics v1 (v0.2.6)
Начиная с `v0.2.6`, canonical execution gate обязан дополнительно удерживать typed
operator control truth, в котором есть:

- armed / not-armed semantics
- release-requested semantics
- manual-hold semantics
- operator-control blocker codes

Это нужно для того, чтобы первый controlled Binance-facing path строился
не поверх shell-level формулировок `not armed`, а поверх одного canonical operator control contract.

### III-12. Binance Connectivity Foundation v1 (v0.2.7)

Начиная с `v0.2.7`, canonical execution gate обязан дополнительно удерживать typed
Binance connectivity truth без прямого submit на биржу.

Минимальный состав connectivity truth:
- configured
- api_key_present
- api_secret_present
- connectivity_enabled
- health_status
- ping_ok
- ping_latency_ms
- account_read_allowed
- account_type
- checked_at
- source
- blocker_code / blocker_message

Требования этой стадии:
- connectivity truth видна оператору
- connectivity truth участвует в execution gate
- отсутствие keys/env/ping/account-read confirmation блокирует execution fail-closed
- UI не делает direct network calls к Binance
- submit path по-прежнему отсутствует

### III-13. Binance Real Read-Only Data Foundation v1 (v0.2.9)

Начиная с `v0.2.9`, MONTRIX обязан уметь получать реальные read-only данные Binance
через backend runtime path без order submit.

Минимально required surfaces:
- ping
- server time
- time sync offset
- весь spot symbol catalog
- public ticker / bid-ask
- signed account balances
- account type / canTrade truth
- BNB reserve status truth

Ограничения этой стадии:
- UI не ходит к Binance напрямую
- order placement отсутствует
- cancel / modify отсутствуют
- auto-BNB-rebuy ещё не исполняется, а только наблюдается как reserve status
- real execution authority ещё не открыта

### III-13-A. Time Sync Guard & Repair Assistant v1

Начиная с `v0.4.20`, time sync становится отдельным operational readiness guard
для Binance-first REAL path.

Если Binance server time и local time расходятся сверх допустимого порога:

- readiness остаётся fail-closed
- primary reason должен быть operator-visible
- signed account-read может использовать offset только как read-only diagnostic foundation
- future REAL submit path не может считать такой runtime fully ready
- repair path должен быть явным и journal/explain-visible

Repair assistant допускается только как explicit operator/admin path.
Он не создаёт execution authority, не отправляет ордера, не включает arming
и не продолжает торговлю автоматически после успешной синхронизации времени.

### III-14. Live Binance Read-Only Activation v1 (v0.2.10)

Начиная с `v0.2.10`, MONTRIX обязан иметь канонический local `.env` activation path
для первого живого Binance read-only runtime.

Требования этой стадии:
- backend умеет читать local `.env` без внешней dotenv-зависимости
- activation path не перетирает уже экспортированные environment variables
- API возвращает operator-readable unavailable payload вместо молчаливого пустого fallback
- UI обязан читать degraded/unavailable runtime payload и показывать primary reason
- UI по-прежнему не получает direct network authority к Binance

### III-15. Controlled Confirm Skeleton Truth v1 (v0.2.17)

Начиная с `v0.2.17`, canonical execution gate обязан дополнительно удерживать typed
controlled-confirm skeleton truth без exchange submit.

Минимальный состав этой truth surface:
- `controlled_confirm_stage`
- `controlled_confirm_required`
- `controlled_confirm_ready`
- `controlled_confirm_submit_enabled`

Требования этой стадии:
- controlled confirm path виден оператору как часть canonical gate diagnostics
- `CREATED / RESERVED + armed + no blockers` должны давать состояние `controlled_confirm_ready`
- `AWAITING_CONFIRM` должен оставаться отдельным typed stage
- exchange submit по-прежнему остаётся выключенным
- этот слой не открывает hidden real execution authority, а только подготавливает следующий bounded execution step

### III-16. Manual Confirm Presentation Surface v1 (v0.3.0)

Начиная с `v0.3.0`, operator cockpit обязан проецировать отдельную manual confirm
presentation surface поверх canonical controlled-confirm truth.

Минимальный состав этой presentation surface:
- stage
- required / ready
- submit disabled / enabled truth
- primary reason
- blockers
- next steps

Требования этой стадии:
- UI показывает manual confirm как explain-first operator-facing surface
- UI не получает direct exchange submit authority
- `submit_enabled = false` должно быть явно видно оператору
- shell не создаёт параллельную бизнес-истину, а только читает canonical preview/projection
- manual confirm surface обязана честно оставаться blocked / gate-only, если path ещё не готов

### III-17. Canonical Operator Request Surface v1 (v0.3.1)

Начиная с `v0.3.1`, operator cockpit обязан проецировать отдельную operator request
surface поверх canonical request diagnostics.

Минимальный состав этой surface:
- action
- symbol
- strategy
- mode
- requested_qty
- requested_by
- state_version
- review_status
- primary reason
- blockers
- next steps

Требования этой стадии:
- request виден как отдельный operator-facing объект
- request surface отделён от manual confirm surface
- request surface не даёт direct exchange submit authority
- shell читает canonical preview/projection, а не создаёт UI-owned business truth
- surface честно остаётся review-only, если execution path ещё не должен доходить до submit

### III-18. Canonical Operator Action Flow Preview v1 (v0.3.17)

Начиная с `v0.3.17`, operator cockpit может дополнительно проецировать
отдельную **operator action flow preview surface** поверх уже существующих:

- why-not / explain truth
- operator request preview
- manual confirm preview

Минимальный состав этой surface:
- current stage
- route label
- next allowed action
- primary reason
- blockers
- next steps
- request review status
- confirm preview stage

Требования этой стадии:
- surface остаётся read-only preview layer
- она не является assisted confirm/cancel flow
- она не открывает direct exchange submit authority
- она не подменяет собой `0.5.x — Assisted Trading`
- она обязана честно показывать, что текущий path ограничен preview/review semantics
- `submit_enabled = false` должно оставаться явно видимым оператору через связанные surfaces

Эта surface существует для ответа на вопросы:
- где сейчас находится operator path
- что разрешено дальше
- что блокирует путь
- какой следующий безопасный шаг допустим

---

## IV. Explainability в REAL path

### IV-1. Каждое execution-facing решение обязано быть explainable
Система должна уметь показать:
- почему execution разрешён
- почему execution запрещён
- какой blocker главный
- какие дополнительные blockers известны
- почему сигнал принят или отклонён
- почему strategy action разрешён или запрещён

### IV-2. Execution без explain path запрещён
Если система не может объяснить,
почему real action произошёл или не произошёл,
это считается дефектом.

### IV-3. Нет silent execution
Real execution не может быть “тихим”.

---

## V. Signal fate в REAL

### V-1. Signal не равен execution
Recommendation signal, scanner output или intelligence recommendation
не являются ордером и не дают direct execution authority.

### V-2. Каждый relevant signal должен иметь наблюдаемую судьбу
Минимально допустимые судьбы сигнала:
- accepted
- rejected
- expired
- ignored_for_entry
- used_for_management

### V-3. Expired signal не равен невозможности действия
Если TTL сигнала истёк,
система может переоценить рынок заново,
но explain должен это показать явно.

### V-4. Signal rejection обязан иметь explain reason
Если REAL path не принимает сигнал,
это должно быть объяснимо.

---

## VI. Position ownership

### VI-1. Одна активная позиция на инструмент
В базовой модели MONTRIX:
- по одному инструменту допускается не более одной активной позиции во всей системе

### VI-2. У позиции есть владелец
Каждая активная позиция обязана иметь однозначного владельца:
- strategy owner
- instance owner
- execution lineage

### VI-3. Чужая стратегия не управляет чужой позицией
Другая стратегия не может:
- открывать вторую активную позицию по тому же инструменту
- переопределять ownership
- silently manage чужую позицию

### VI-4. Manual close оператором обязан менять operator/execution context
Если оператор вручную закрывает позицию:
- это фиксируется в journal/events
- strategy получает соответствующий lifecycle consequence
- silent re-entry запрещён

---

## VII. One entry per position

### VII-1. Базовая модель first release
В first release path:
- одна позиция открывается одним входом
- scale-in / pyramiding / complex layered entry не являются обязательной частью baseline

### VII-2. Position scaling не входит в первый обязательный contract
Расширение в сторону сложного scale-in допустимо только в post-first-release evolution.

---

## VIII. Assisted mode

### VIII-1. Assisted mode требует явного подтверждения
Assisted action обязано:
- быть визуализировано
- иметь параметры
- иметь explain до подтверждения
- иметь confirm/cancel path

### VIII-2. Без confirm assisted execution невозможен
Никакая implicit approval semantics не допускается.

### VIII-3. Assisted action должен оставлять diagnostics trail
Каждое confirmed / cancelled assisted действие должно быть журналировано.

---

## IX. Bounded auto mode

### IX-1. Bounded auto возможен только в явно разрешённой форме
Bounded auto может существовать только если одновременно выполнены:
- это разрешено текущей стадией roadmap
- это зафиксировано в SSOT
- стратегия разрешена как auto-capable
- policy/risk/readiness allow path существует
- explain/journal/diagnostics path существует
- operator retains visible stop authority

### IX-2. Bounded auto не отменяет fail-closed
Даже в auto mode:
- неизвестность блокирует execution
- stale state блокирует execution
- reconcile blockers блокируют execution
- hard stop абсолютен

### IX-3. Hidden auto activation запрещён
Система не имеет права:
- молча включить bounded auto
- скрыто перейти из assisted в auto
- расширить auto authority без явной фиксации

## IX-A. First Real Strategy

### IX-A-1. Первая стратегия автоторговли MONTRIX
Первой стратегией bounded autotrading в MONTRIX фиксируется:

- `Rocket + 2 Anchors`
Альтернативный выбор стратегии для версии 1.0.0 возможен только через Governance Decision.

На первой real-money линии MONTRIX именно эта стратегия считается
единственной допустимой auto-capable strategy,
если иное не зафиксировано отдельным Governance Decision и не отражено в `docs/SSOT.md`.

### IX-A-2. One-strategy-first rule
До отдельного расширения канона MONTRIX не допускает:
- несколько одновременно auto-capable real strategies
- конкурентный bounded autotrade по нескольким стратегиям
- скрытую подмену первой стратегии другой стратегией

### IX-A-3. Откуда берутся параметры первой стратегии
Параметры `Rocket + 2 Anchors` берутся не “из головы” и не из UI,
а из следующей канонической иерархии источников:

1. **Strategy baseline contract**
   - стартовый baseline параметров стратегии
   - фильтры
   - allocation logic
   - entry/exit logic
   - cooldown / trailing / stop semantics
   - failure matrix

2. **Binance-first normalization**
   - Binance Spot constraints
   - precision / step size
   - minQty / minNotional
   - fee/BNB context
   - liquidity / slippage / execution validity

3. **MONTRIX risk boundaries**
   - fail-closed discipline
   - policy / risk / readiness gates
   - ownership and one-position-per-instrument rules
   - capital and exposure constraints

4. **Controlled bounded adaptation**
   - только в пределах явно разрешённых bucket/range semantics
   - только с explain / journal / diagnostics trail
   - только без hidden parameter drift

### IX-A-4. Что считается baseline strategy parameters
Baseline parameters первой стратегии включают как минимум:

- universe / asset-role rules
- rocket / anchor selection rules
- liquidity / spread / volume filters
- allocation rules
- entry conditions
- stop / take-profit / trailing rules
- cooldown rules
- timeout / retry / failsafe rules
- emergency / controlled-close semantics

### IX-A-5. UI не является источником параметров
UI может:
- показывать параметры
- показывать их происхождение
- показывать explain/diagnostics по параметрам
- инициировать допустимый operator request на изменение, если это разрешено стадией

UI не может:
- быть источником истины для параметров
- silently менять strategy parameters
- локально подменять baseline strategy configuration

### IX-A-6. Внешние продукты не являются каноническим источником параметров
Идеи и паттерны из внешних торговых продуктов допустимы как reference,
но они не являются каноническим источником параметров первой стратегии MONTRIX.

Каноническим источником являются только:
- зафиксированный baseline strategy contract
- Binance-first operational constraints
- MONTRIX risk / execution / invariants boundaries

### IX-A-7. Hidden parameter drift запрещён
Изменение параметров первой стратегии запрещено, если оно:
- не объяснимо
- не журналируется
- не диагностируется
- не связано с разрешённым adaptation path
- ослабляет risk boundaries
- скрыто меняет execution behavior

### IX-A-8. Любое изменение baseline parameters требует явной фиксации
Если baseline parameters первой стратегии меняются содержательно,
это требует:
- новой версии
- обновления `docs/SSOT.md`
- синхронизации `docs/REAL_EXECUTION.md`
- и при необходимости синхронизации roadmap / diagnostics contracts

---

## X. Risk and portfolio in REAL

### X-1. Каждая real-facing сделка проходит risk evaluation
Минимально должны учитываться:
- position sizing limits
- loss limits
- exposure limits
- system safety blockers
- portfolio-facing constraints

### X-2. Portfolio matters
Execution не может игнорировать:
- already used capital
- exposure concentration
- existing position ownership
- current strategy capacity

### X-3. Opportunity does not override risk
Хорошая opportunity не может отменить risk denial.

---

## XI. Exchange readiness

### XI-1. Exchange unavailable blocks new execution
Если биржа недоступна:
- новые сделки запрещены
- текущие позиции обрабатываются по degraded/recovery semantics
- оператор должен видеть реальное состояние

### XI-2. Exchange truth mismatch требует reconcile
Если local truth и exchange truth расходятся,
execution-ready state не может считаться подтверждённым до reconcile.

### XI-3. Exchange rejection обязан оставлять explain trail
Отказ биржи должен становиться:
- событием
- blocker / reason
- operator-visible фактом

---

## XII. Restart, recovery, reconcile

### XII-1. Restart с открытыми позициями требует reconcile
Если после рестарта есть открытые позиции или потенциальный exchange mismatch,
система обязана пройти reconciliation path.

### XII-2. До завершения reconcile full readiness не допускается
До завершения reconcile:
- full execution readiness не должна декларироваться
- operator должен видеть соответствующие blockers
- fail-closed semantics сохраняются

### XII-3. Recovery — обязательная часть REAL path
Recovery не является второстепенной функцией.
Если MONTRIX торгует реальными деньгами,
recovery/reconcile/orphan handling являются обязательными.

### XII-4. Orphan positions должны быть surfaced явно
Позиции без корректного ownership/context
не могут считаться “обычной нормой”.

---

## XIII. Manage-only semantics

### XIII-1. Manage-only допустим
Система может находиться в режиме:
- новые входы запрещены
- существующие позиции продолжают сопровождение

### XIII-2. Manage-only особенно важен после STOP
После STOP или strategy disable
manage-only является canonical transition mode для already-open positions.

---

## XIV. Strategy lifecycle in REAL

### XIV-1. Strategy disabled
Если стратегия отключена:
- новые сделки запрещены
- существующие позиции могут сопровождаться до canonical close

### XIV-2. Strategy blocked
Если стратегия временно заблокирована:
- re-entry по соответствующему правилу запрещён
- system must surface why

### XIV-3. Multiple real strategies are not baseline
Для first release baseline:
- одна реальная стратегия
- bounded real trading
- operator-visible semantics

---

## XV. What REAL forbids

Запрещено:
- direct UI-to-exchange execution
- intelligence-to-exchange direct execution
- policy bypass
- risk bypass
- readiness bypass
- hidden second execution pipeline
- silent auto activation
- silent recovery assumptions
- optimistic post-restart execution without reconcile
- position ownership ambiguity as “normal”

---

## XVI. What REAL requires

Обязательно:
- explicit gating
- explainability
- journal/audit trail
- position ownership
- one-position-per-instrument baseline
- exchange readiness awareness
- reconcile/recovery path
- operator-visible blockers
- bounded and explicit mode semantics
- fail-closed handling of uncertainty

---

## XVII. Итог

REAL execution в MONTRIX — это:

- не просто submit order,
- не просто strategy result,
- не просто auto mode,

а строго управляемый, explainable, risk-bounded,
operator-visible и fail-closed path реальной торговли.

Именно в таком виде MONTRIX может выходить в real-money trading,
не разрушая trust и не создавая hidden authority.
