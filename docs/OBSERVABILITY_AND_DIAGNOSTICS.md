# MONTRIX — Observability and Diagnostics

## Статус документа
- Статус: CANONICAL
- Тип: нормативный
- Область: наблюдаемость, диагностика, аудит, replay, explainability surfaces
- Уровень: изменяемый только через Governance Decision

---

## Назначение документа

Этот документ определяет:

- как MONTRIX должен наблюдаться
- какие диагностические поверхности обязательны
- как система делает своё поведение проверяемым
- как оператор получает объяснимую и пригодную для расследования картину происходящего
- какие replay / journal / audit свойства обязательны для боевого продукта

Документ **не описывает**:
- общую архитектуру системы (см. `ARCHITECTURE.md`)
- абсолютные инварианты (см. `INVARIANTS.md`)
- UI visual contract (см. `UI_CONTRACT.md`)
- полный REAL execution contract (см. `REAL_EXECUTION.md`)

---

## Базовый принцип наблюдаемости

> **Если поведение нельзя увидеть, зафиксировать, объяснить и воспроизвести —  
> считается, что система работает некорректно.**

Наблюдаемость важнее удобной “магии”.  
Диагностика важнее ощущения, что “вроде всё работает”.

---

## I. Что обязана обеспечивать наблюдаемость MONTRIX

MONTRIX обязан делать наблюдаемыми:

- текущее состояние системы
- режимы системы
- readiness / degraded / blocked truth
- policy / risk / readiness решения
- execution outcomes
- отказы и блокировки
- signal fate
- strategy state and ownership
- portfolio-facing truth
- operator actions
- restart / recovery / reconcile state
- explain surfaces
- replay surfaces

---

## II. Уровни наблюдаемости

### II-1. System State
Система обязана публиковать operator-readable текущее состояние:
- mode
- readiness
- blockers
- degraded truth
- freshness
- current operational context

### II-2. Decisions and Reasons
Каждое важное решение системы должно иметь:
- decision verdict
- primary reason
- полный известный набор причин
- context
- timestamp
- пригодность к explain и post-mortem

### II-3. Actions and Outcomes
Должны быть наблюдаемы:
- выполненные действия
- запрещённые действия
- неисполненные возможности
- exchange rejections
- operator requests
- confirmed / cancelled actions

### II-4. Historical Trace
Должен существовать след:
- journal
- event spine
- replay artifacts
- timeline reconstruction surfaces

---

## III. Canonical observability surfaces

### III-1. Status / Snapshot surfaces
Обязателен слой агрегированных read surfaces, из которых оператор может понять:
- что происходит сейчас
- можно ли торговать
- почему нельзя
- насколько свежа истина
- какие блокировки активны

### III-2. Event spine
Должен существовать единый наблюдаемый поток событий,
пригодный для:
- journal
- explain
- replay
- incident analysis
- diagnostics

### III-3. Diagnostics surfaces
Отдельные derived surfaces допустимы и обязательны,
если они:
- read-only
- explain-oriented
- не меняют execution authority
- не делают runtime writes сами по себе

### III-3-A. Exchange capability diagnostics
Начиная с current foundation MONTRIX должен быть документно готов
к будущим exchange-comparison и venue-specific diagnostics.

Это означает необходимость наблюдаемых surfaces для:

- active exchange / venue identity
- exchange-specific readiness
- exchange-specific blockers
- exchange truth freshness
- local truth vs exchange truth mismatch
- capability parity / non-parity explanation between exchanges

Даже если в текущем real path поддерживается только Binance,
эти диагностические классы не должны проектироваться как Binance-only навсегда.

### III-3-B. External intelligence и venue registry diagnostics
Начиная с `v0.4.23`, diagnostics layer может additionally surfaced:

- `signal_observation_runtime`
- `external_intelligence_contour`
- `venue_registry`

Эти surfaces обязаны оставаться:

- read-only
- explain-oriented
- без recommendation
- без action preview
- без order submit
- без execution authority

Их задача — честно показывать foundation / skeleton / future readiness truth,
а не маскироваться под live multi-exchange runtime.

### III-4. Replay surfaces
Система обязана предоставлять surfaces,
которые позволяют воспроизводить и расследовать поведение постфактум.

---

## IV. Reason codes and reason registry

### IV-1. Причина обязательна
Каждое важное решение должно иметь reason code или эквивалентный explainable reason surface.

### IV-2. Primary reason обязателен
Для operator-facing UX и быстрого explain path
обязателен primary reason.

### IV-3. Полный известный набор причин обязателен для observability
Для исполнения может быть достаточно primary blocking reason.  
Для observability должен сохраняться весь известный набор причин.

### IV-4. Незарегистрированные execution-facing reason codes запрещены
Если execution-facing reason code неизвестен,  
это должно считаться диагностической ошибкой и блокировать доверие к execution path.

---

## V. Explainability as diagnostics contract

### V-1. Explain — не декоративный слой
Explain не является “красивым текстом”.  
Explain — это диагностический и операторский контракт.

### V-2. Explain обязан отвечать на вопросы:
- почему действие разрешено
- почему действие запрещено
- почему система в SAFE / degraded / blocked состоянии
- почему сигнал принят или отклонён
- почему auto path не готов
- почему позиция не открыта / закрыта / заблокирована
- почему recovery ещё не завершён

### V-3. Explain должен опираться на canonical system truth
Explain не может быть произвольной UI-интерпретацией.

Начиная с `v0.2.9`, operator-facing explain обязан дополнительно показывать:

- runtime_market_data_ok
- runtime_account_read_enabled
- runtime_account_read_ok
- runtime_ping_ok
- runtime_ping_latency_ms
- runtime_server_time_ms
- runtime_clock_offset_ms
- runtime_time_sync_ok
- runtime_symbols_count
- runtime_balances_count
- runtime_bnb_balance
- runtime_bnb_reserve_enabled
- runtime_bnb_reserve_needed
- runtime_primary_reason

Это нужно, чтобы оператор различал:
- live market data ready
- signed account-read ready
- time sync confirmed
- BNB reserve low / OK
- no-live-data / degraded runtime state

---

## VI. Observable outcomes

### VI-1. Success так же важен, как failure
Наблюдаемы должны быть не только успешные execution outcomes,
но и:
- rejected
- blocked
- expired
- ignored
- degraded
- incompatible
- timeout
- reconcile required

### VI-2. Signal fate обязан быть видим
Каждый relevant signal должен иметь наблюдаемую судьбу.

### VI-3. Opportunity non-execution тоже важен
Если opportunity не была исполнена,
это должно быть наблюдаемо и explainable.

---

## VII. Freshness and staleness

### VII-1. Свежесть состояния обязательна
Operator должен видеть:
- насколько актуально наблюдаемое состояние
- насколько актуальны explanation-driving surfaces
- насколько актуален exchange-facing context

### VII-2. Stale truth нельзя маскировать под normal
Если данные устарели,
система обязана показать stale / degraded / blocked status явно.

### VII-3. Freshness должна быть machine-readable и operator-readable
Необходимы как минимум:
- timestamp / freshness metadata
- operator-facing short summary

### VII-4. Time Sync Guard Diagnostics v1

Начиная с `v0.4.20`, Binance runtime time-sync diagnostics обязаны показывать:

- фактический offset
- допустимый threshold
- source server time
- local time
- checked/synced timestamp
- repair_required
- repair_hint
- explicit repair command, если repair поддержан

Диагностика времени не должна превращаться в скрытую системную мутацию.
Если repair требует administrator privileges, это должно быть видно оператору.

### VII-5. Signal Source Readiness Diagnostics v1

Начиная с `v0.4.21`, MONTRIX обязан диагностировать readiness будущих signal sources
через отдельный read-only surface.

Минимально required diagnostics:

- total sources
- ready / waiting / blocked / research_only counts
- per-source primary reason
- aggregated status
- next action truth для оператора

Этот diagnostic surface не равен signal runtime
и не считается recommendation / action surface.

### VII-6. Market Context Layer Diagnostics v1

Начиная с `v0.4.22`, MONTRIX обязан диагностировать market context
через отдельный read-only surface.

Минимально required diagnostics:

- regime
- liquidity band
- volatility band
- spread
- 24h change
- context score
- primary reason
- aggregated status
- next action truth для оператора

Этот diagnostic surface не равен scanner runtime,
signal ingestion runtime или execution-facing action surface.

### VII-7. Primary Market Live Candles Diagnostics v1

Начиная с `v0.4.24`, diagnostics layer обязан показывать candles truth
для вкладки `Рынок` как отдельный read-only market visualization surface.

Минимально required diagnostics:

- selected symbol
- active timeframe
- candles status
- candle count
- source `binance_rest_ui_klines`
- degraded/empty/disabled blocker reason
- explicit `authority = none` / `execution_authority = none`

Запрещено скрывать WebSocket worker, signed user data stream, BUY/SELL,
recommendation, action preview, UI command path, order submit или execution authority
за этим chart surface.

### VII-8. Cockpit Open Instruments Diagnostics v1

Начиная с `v0.4.25`, diagnostics layer обязан отличать открытые инструменты
в `Кокпите` от позиций, сигналов и торговых намерений.

Минимально required diagnostics:

- active symbol
- open symbols count
- primary symbol marker
- source `canonical operator market state`
- explicit `workspace-state only`
- explicit `authority = none` / `execution_authority = none`

Запрещено скрывать recommendation, action preview, UI command path,
order submit или execution authority за этим cockpit strip.

### VII-9. Market Chart Observation Diagnostics v1

Начиная с `v0.4.26`, diagnostics/explain layer обязан отличать
chart observation от signal observation и торгового намерения.

Минимально required diagnostics:

- active symbol
- active timeframe
- candles status
- candle count
- last close/range/volume
- freshness/source label
- explicit `observation only`
- explicit `authority = none` / `execution_authority = none`

Запрещено скрывать scanner worker, signal ingestion runtime, recommendation,
action preview, UI command path, order submit или execution authority
за этим chart observation binding.

### VII-10. Signal Observation Intake Diagnostics v1

Начиная с `v0.4.27`, diagnostics/explain layer обязан показывать
accepted/rejected fate для bounded market-derived observation intake.

Минимально required diagnostics:

- primary symbol
- intake status
- accepted/rejected counters
- current intake status
- freshness status
- blockers / warnings
- explicit `SignalIntakeService`
- explicit `authority = none` / `execution_authority = none`

Запрещено скрывать scanner worker, market-wide ingestion runtime, recommendation,
action preview, UI command path, order submit или execution authority
за этим signal intake binding.

### VII-11. Recommendation Contracts Diagnostics v1

Начиная с `v0.4.28`, diagnostics/explain layer обязан показывать
recommendation context contract как read-only contract surface.

Минимально required diagnostics:

- contract status
- context kind
- allowed inputs count
- forbidden outputs count
- rule count
- explicit `recommendation context ≠ order submit`
- explicit `authority = none` / `execution_authority = none`

Запрещено скрывать action preview, UI command path, order submit или execution authority
за этим recommendation contract.

### VII-12. Assisted Trading Foundation Diagnostics v1

Начиная с `v0.5.0`, diagnostics/explain layer обязан показывать
assisted trading foundation contract как read-only stage-entry surface.

Минимально required diagnostics:

- contract status
- active assisted stage
- mode
- state-machine count
- forbidden outputs count
- rule count
- explicit `confirm/cancel/submit unavailable`
- explicit `authority = none` / `execution_authority = none`

Запрещено скрывать confirm/cancel commands, execution intent, UI command path,
order submit или execution authority за этим assisted foundation contract.

---

## VIII. Degraded / blocked / incompatible diagnostics

### VIII-1. Любая деградация должна быть surfaced явно
MONTRIX не имеет права silently degrade.

### VIII-2. Incompatible artifacts должны быть отличимы от обычной ошибки
Если:
- snapshot incompatible
- state incompatible
- schema future/incompatible
- replay path broken
- reconcile impossible

это должно подниматься как отдельный явный диагностический класс.

### VIII-3. Degraded truth должна быть пригодна для explain и operator action
Система должна уметь показать:
- severity
- primary reason
- blockers
- recommended operator action

---

## IX. Execution diagnostics

### IX-1. Execution path обязан быть наблюдаем
Нужно наблюдать:
- intent/request existence
- gate results
- risk verdict
- readiness verdict
- execution attempt
- exchange submit outcome
- post-submit status

### IX-2. Unknown execution state — это диагностика, а не норма
Если execution outcome unclear,
система должна поднимать соответствующий diagnostic surface.

### IX-3. Exchange rejection обязан быть surfaced явно
Exchange reject не может оставаться “где-то в логах”.

---

## X. Operator-facing diagnostics

### X-1. Operator-visible blockers обязательны
Если система не готова к торговле,
оператор должен видеть:
- blockers
- primary blocker
- действия, которые он может предпринять
- какие blockers системные, а какие operator-actionable

### X-2. Operator guidance допустим
Допустимы derived read-only surfaces, которые помогают оператору понять:
- что делать дальше
- что мешает readiness
- где смотреть причины

### X-3. Guidance не должен подменять truth
Guidance — это слой интерпретации поверх truth,
но не самостоятельный источник истины.

Начиная с `v0.2.7`, operator-facing explain обязан дополнительно показывать:

- connectivity_configured
- connectivity_api_key_present
- connectivity_api_secret_present
- connectivity_enabled
- connectivity_health_status
- connectivity_ping_ok
- connectivity_ping_latency_ms
- connectivity_account_read_allowed
- connectivity_account_type
- connectivity_checked_at
- connectivity_source
- connectivity_primary_reason

Это нужно для того, чтобы переход к Binance-first controlled path был видимым,
explainable и fail-closed уже до появления submit semantics.

---

## XI. Journal

### XI-1. Journal обязателен
MONTRIX обязан хранить journal-срез для operator-facing и post-mortem задач.

### XI-2. Journal должен включать:
- system events
- decisions
- operator actions
- execution outcomes
- key transitions
- safety / stop / degraded events

### XI-3. Journal append-only по смыслу
История не должна silently переписываться так,
чтобы исчезал операторски важный след поведения.

---

## XII. Replay

### XII-1. Replay обязателен для trust
Если продукт работает с реальными деньгами,
replay и incident reconstruction обязательны.

### XII-2. Replay нужен для:
- расследования инцидентов
- post-mortem
- проверки explain consistency
- operator trust
- regression analysis

### XII-3. Replay не должен зависеть от UI magic
Replay truth должна собираться из canonical artifacts и event/read surfaces.

---

## XIII. Recovery / reconcile diagnostics

### XIII-1. Recovery state обязателен к наблюдению
Если после рестарта есть recovery/reconcile work,
это должно быть видно оператору.

### XIII-2. Orphans / ownership mismatch должны быть surfaced
Orphan positions, ownership ambiguity и exchange mismatch
не могут быть скрыты в “технических деталях”.

### XIII-3. Recovery blockers важны так же, как trade blockers
Если recovery не завершён,
это должно быть operator-visible gate fact.

---

## XIV. Portfolio and risk diagnostics

### XIV-1. Portfolio truth обязана быть operator-visible
Operator должен видеть достаточно,
чтобы понимать:
- капитал
- доступность средств
- концентрацию
- экспозицию
- основные рисковые ограничения

### XIV-2. Risk blockers обязаны быть surfaced явно
Risk denial должен быть:
- machine-readable
- explainable
- operator-visible

### XIV-3. “Недостаточно капитала” и подобные условия — это не второстепенный шум
Это полноценные operator-facing diagnostics.

---

## XV. UI and diagnostics relationship

### XV-1. UI отображает diagnostics, но не изобретает их
Diagnostics surfaces должны формироваться системой,
а не фронтендом “из головы”.

### XV-2. UI не должен скрывать плохие новости
Degraded / blocked / stale / incompatible состояния
не должны маскироваться ради красивого UX.

### XV-3. UI обязан помогать расследованию
Explain, Journal, Replay, Blockers и operator summaries
должны быть first-class UI capabilities.

---

## XVI. Logging principles

### XVI-1. Логи должны быть структурированными
Логи должны быть:
- краткими
- однозначными
- пригодными для машинного и человеческого чтения

### XVI-2. Логи без смысла запрещены
“Красивые”, но пустые или неинтерпретируемые логи не считаются достаточной наблюдаемостью.

### XVI-3. Error hiding запрещён
Ошибки, blockers и reject reasons не должны прятаться за vague log messages.

---

## XVII. Derived diagnostic surfaces

### XVII-1. Derived read-only surfaces допустимы
Система может строить derived surfaces, если они:
- read-only
- deterministic enough for operator trust
- не влияют на execution authority
- строятся из canonical truth layers

### XVII-2. Derived surfaces должны улучшать понимание, а не запутывать
Каждый derived surface должен иметь:
- ясную цель
- ясную роль
- понятный scope
- явный operator-facing смысл

---

## XVIII. What observability forbids

Запрещено:

- silent decisions
- silent degradation
- silent exchange mismatch
- silent stale state
- explainless execution
- hidden auto activation
- UI-only pseudo-truth
- replayless real-money path
- journal gaps for critical operator/execution behavior

---

## XIX. What observability requires

Обязательно:

- status/snapshot visibility
- event spine
- reason codes / reasons
- operator-visible blockers
- freshness/staleness truth
- execution diagnostics
- signal fate visibility
- journal
- replay
- recovery/reconcile diagnostics
- explain surfaces
- no-silent-behavior discipline

---

## XX. Итог

MONTRIX обязан быть не только умной и боевой системой,
но и системой, которой можно доверять.

Это возможно только если:

- поведение видно
- причины видны
- отказы видны
- деградации видны
- история видна
- последствия действий видны
- replay возможен
- explain не врёт

Именно поэтому observability и diagnostics
являются не дополнением к MONTRIX,
а одной из его базовых осей: **trust**.