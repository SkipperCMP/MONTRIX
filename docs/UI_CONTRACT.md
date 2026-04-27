# MONTRIX — UI Contract

## Статус документа
- Статус: CANONICAL
- Тип: нормативный
- Область: пользовательский интерфейс и взаимодействие оператора с системой
- Уровень: изменяемый только через Governance Decision

---

## Назначение документа

Этот документ определяет:

- роль UI в системе MONTRIX
- что интерфейс может делать
- что интерфейс делать не может
- как UI получает данные
- как UI участвует в operator workflow
- как устроен безопасный command/query boundary
- почему пользовательский слой MONTRIX должен быть русскоязычным

Документ **не описывает**:
- архитектурный скелет системы целиком (см. `ARCHITECTURE.md`)
- абсолютные инварианты (см. `INVARIANTS.md`)
- детальные REAL execution semantics (см. `REAL_EXECUTION.md`)
- полный observability contract (см. `OBSERVABILITY_AND_DIAGNOSTICS.md`)

---

## Базовый принцип UI

> **UI в MONTRIX — это operator cockpit с безопасной командной поверхностью,  
> но не источник торговой власти и не источник истины.**

UI должен:
- помогать видеть
- помогать понимать
- помогать подтверждать допустимые действия
- помогать расследовать и объяснять

UI не должен:
- скрыто исполнять
- подменять policy/risk/execution logic
- создавать второй authority path

---

## I. Роль UI в системе

UI предназначен для:

- отображения состояния системы
- отображения Binance / readiness / safe / degraded truth
- визуализации причин блокировок и разрешений
- operator-facing command flow
- ручного подтверждения разрешённых действий
- анализа истории и journal
- просмотра replay / diagnostics / incident context
- контроля operator workflow
- просмотра portfolio / positions / trades / strategies / market context

UI не предназначен для:
- обхода policy
- обхода risk
- прямого exchange submit
- hidden execution dispatch
- silent settings-driven control

---

## II. UI data model

### II-1. UI читает только через canonical read surfaces
Все данные UI должны приходить через:
- snapshots
- status surfaces
- projections
- view models
- diagnostics surfaces
- replay/journal read models

Начиная с `v0.2.9`, если UI показывает balance / ping / pairs / bid-ask как runtime data,
то эти значения обязаны приходить из backend Binance read-only runtime projection.

Запрещено:
- маскировать demo balance под operator balance
- маскировать отсутствие account-read под “примерное значение”
- показывать pseudo-live connectivity вместо честного `NO LIVE DATA`

Дополнительно:
- BNB balance должен быть отдельной верхней surface рядом с USDT
- universe symbols должны строиться из live symbol catalog
- UI обязан уметь читать runtime unavailable/degraded payload и показывать primary reason
- UI не имеет права молча игнорировать non-OK runtime response, если payload всё равно содержит operator-readable truth

### II-2. UI не владеет бизнес-истиной
UI:
- не исправляет данные
- не агрегирует собственную истину
- не “досчитывает” authority-sensitive значения из воздуха
- не делает optimistic assumptions, если truth не подтверждён

### II-3. Если truth неполон, UI показывает неполноту
Если состояние:
- stale
- degraded
- incompatible
- unknown
- not confirmed

то UI обязан показать это явно.

### II-4. Screen-facing demo truth не должна маскироваться под runtime truth
Для MONTRIX приоритетом является real backend/runtime truth first.

Если screen-facing surface уже может быть построена от:
- реального backend diagnostics
- реального runtime payload
- реального degraded / unavailable state

то UI обязан использовать именно этот источник,
а не выдуманную demo-заглушку.

Demo / fallback допустимы только как временный технический слой,
если без них нельзя собрать development path или shell contract.

Обязательные правила:
- demo/fallback не должны маскироваться под реальную business truth
- demo/fallback не должны выглядеть как нормальный рабочий режим боевого продукта
- unavailable/degraded state предпочтительнее, чем выдуманная "готовая" картинка
- bootstrap shell по возможности должен стартовать от canonical unavailable/read-only state, а не от псевдо-боевой demo-картины
- как только реальная backend/runtime truth доступна, screen-facing surface должна быть переведена на неё
- UI не должен удерживать параллельную demo-реальность рядом с canonical runtime truth

---

## III. Query / Command boundary

### III-1. Query side
UI получает состояние через read-only path:
- status
- snapshots
- projections
- view contracts
- replay/journal surfaces

### III-2. Command side
UI может инициировать действия только через явный command/request path:
- operator request
- command handler
- application service
- explicit confirm/cancel path
- execution-side orchestration

### III-3. UI не имеет direct execution authority
UI не может:
- напрямую отправлять ордера на биржу
- напрямую мутировать canonical runtime state
- напрямую bypass policy/risk/readiness gates

### III-4. Request не равен execution
То, что UI сформировал request,
не означает, что действие автоматически разрешено.

### III-5. Manual confirm surface не равен submit authority
Начиная с `v0.3.0`, UI может показывать отдельную manual confirm presentation surface,
но это не означает наличие direct execution authority.

Обязательные свойства такого слоя:
- он explain-first, а не submit-first
- он показывает `stage / required / ready / submit disabled`
- он показывает primary reason, blockers и next steps
- он не открывает hidden exchange submit
- он не создаёт второй источник истины рядом с canonical gate truth

### III-6. Operator request surface не равен confirm и не равен submit
Начиная с `v0.3.1`, UI может показывать отдельную operator request presentation surface,
но это не означает ни automatic confirm, ни direct exchange submit.

Обязательные свойства такого слоя:
- он показывает request как отдельный operator-facing объект
- он показывает `action / symbol / strategy / qty / requested_by / review_status`
- он показывает blockers и next steps для review path
- он не исполняет request сам по себе
- он не открывает hidden trading authority
- он не подменяет canonical command path

### III-7. Operator action flow preview не равен assisted-flow
Начиная с `v0.3.17`, UI может показывать отдельную
`operator action flow preview surface`, которая связывает:

- explain / why-not
- request preview
- manual confirm preview

Но это не означает, что UI получил:
- assisted confirm/cancel flow
- hidden control authority
- direct exchange submit

Обязательные свойства такого слоя:
- он показывает текущую стадию пути действия
- он показывает разрешённый следующий шаг
- он показывает blockers и next steps
- он остаётся read-only preview
- он не подменяет стадию `0.5.x — Assisted Trading`
- он не прячет ограничение `submit_enabled = false`

### III-8. Cockpit runtime projections остаются read-only summaries

Начиная с `v0.3.18`, UI может читать отдельную
`cockpit_projections` surface,
в которой backend заранее собирает compact runtime summaries для:

- operator
- portfolio
- journal/runtime
- market

Но это не означает, что UI получил:

- новый command-path
- hidden settings/control path
- direct exchange submit
- assisted confirm/cancel flow

Обязательные свойства такого слоя:

- он собирается backend-слоем, а не экраном
- он остаётся read-only summary поверх canonical truth
- он не подменяет полноценные ledger / journal / replay surfaces
- он нужен для explain-first cockpit,
  а не для обхода command/query separation
- при отсутствии runtime truth UI обязан показывать honest degraded/unavailable projection
- начиная с `v0.3.24`, cockpit screen должен читать operator/runtime/portfolio summaries
  преимущественно из backend-owned `cockpit_projections`,
  а не пересобирать те же факты заново из `strategyWorkspace` и `systemStatusRail`
- frontend допустимо использовать fallback-значения только как visual safety net,
  но не как второй источник истины для cockpit summary sections

### III-9. API route не должен владеть runtime read-model assembly

Начиная с `v0.3.26`, HTTP API route остаётся transport boundary.
Он не должен быть местом, где напрямую собираются:

- unavailable runtime payload
- manual confirm preview
- operator request preview
- operator action flow preview
- cockpit projections

Эти read-only surfaces должны собираться platform-owned read model layer,
а API route должен только вызвать assembler и вернуть JSON response.

Обязательные правила:

- runtime assembly decomposition v1 не меняет runtime API payload shape
- platform runtime assembly не создаёт execution authority
- unavailable/degraded response остаётся operator-readable
- frontend продолжает читать те же canonical read surfaces

### III-10. Runtime journal/events source не должен быть demo-нормой

Marker: `runtime journal/events source`

Начиная с `v0.3.27`, runtime API может отдавать `journal_events` как честный
read-only event stream поверх уже собранной runtime truth. Этот stream:

- собирается backend/platform read-model layer, а не UI-компонентом
- не является ledger, replay stream или execution audit trail
- не придумывает сделки и не маскирует отсутствие trade history
- может содержать runtime / market / account / operator / strategy события,
  если эти факты уже присутствуют в canonical runtime payload
- используется вкладкой `Журнал` и таблицей `События стратегии` как honest runtime source
- сохраняет unavailable/degraded semantics, если runtime truth неполная

### III-11. Binance stream readiness не открывает WebSocket

Начиная с `v0.3.28`, runtime API может отдавать `stream_readiness` как честный
readiness-only surface под будущие Binance streams. Этот surface:

- фиксирует marker `binance stream readiness foundation v1`
- описывает market data stream / user data stream / execution reports readiness
- не открывает WebSocket connection
- не использует deprecated listenKey path как product norm
- не создаёт execution authority или exchange submit
- показывает operator-facing status, primary reason, lag/reconnect placeholders и official-limit context
- может использоваться frontend как read-only explanation surface, но не как command/control layer

Обязательные правила:

- stream readiness не открывает WebSocket
- stream readiness не подменяет REST snapshot truth
- stream readiness не является stream runtime skeleton
- future market stream должен появиться раньше user data stream
- future user data stream должен оставаться signed/account-sensitive layer

### III-12. Market data stream skeleton остаётся public/read-only

Начиная с `v0.3.29`, runtime API может отдавать `market_stream_runtime`
как skeleton-only surface для будущего Binance public market WebSocket слоя. Этот surface:

- фиксирует marker `market data stream runtime skeleton v1`
- описывает planned public market streams для основного символа
- не открывает WebSocket connection
- не подписывается на user data stream
- не использует signed/account-sensitive поток
- не создаёт execution authority или exchange submit
- оставляет REST snapshot canonical truth до отдельного stream snapshot merge patch
- может surfaced через journal/events как read-only operator evidence

Обязательные правила:

- market stream skeleton не открывает WebSocket
- market stream skeleton не подменяет REST snapshot truth
- market stream skeleton не является user data stream
- market stream skeleton не читает account/order/fill events
- future user data stream должен идти отдельным signed/account-sensitive patch после public market stream foundation

### III-13. Market stream snapshot merge не подменяет REST snapshot truth

Начиная с `v0.3.30`, runtime API может отдавать `market_snapshot_merge`
как policy-only surface для будущего слияния REST snapshot truth и Binance public market stream truth. Этот surface:

- фиксирует marker `market stream snapshot merge v1`
- оставляет `rest_snapshot` единственным canonical source текущей стадии
- описывает `market_stream_runtime` только как candidate source
- запрещает stream candidate overwrite до отдельного explicit merge gate
- не открывает WebSocket connection
- не подключает user data stream, account events, order events или fills
- не меняет market rows, cockpit summaries или execution authority
- может surfaced через journal/events как read-only operator evidence

Обязательные правила:

- REST snapshot remains canonical
- stream candidate не должен перезаписывать REST snapshot truth
- stream merge требует отдельный future gate с freshness/lag/event-time checks
- user data stream не участвует в market snapshot merge
- execution reports не участвуют в market snapshot merge

### III-14. Market stream live transport plan не открывает WebSocket

Начиная с `v0.3.31`, runtime API может отдавать `market_stream_transport_plan`
как transport-plan-only surface для будущего Binance public market WebSocket runtime. Этот surface:

- фиксирует marker `market stream live transport plan v1`
- описывает endpoint, planned streams и process boundary будущего public market stream worker
- фиксирует ping/pong policy, connection TTL, message budget и reconnect/backoff policy
- фиксирует stale/lag thresholds и operator-visible failure semantics
- не открывает WebSocket connection
- не создаёт runtime worker
- не подключает user data stream, account events, order events или fills
- не меняет REST snapshot canonical truth или execution authority
- может surfaced через journal/events как read-only operator evidence

Обязательные правила:

- transport plan не открывает WebSocket
- transport plan не является market stream runtime boundary
- transport plan не подменяет REST snapshot truth
- UI может читать transport plan только как evidence surface
- future runtime boundary должен явно отделить worker/process lifecycle от API route
- future user data stream должен идти отдельным signed/account-sensitive patch после public market runtime boundary

### III-15. Market stream live runtime boundary не запускает worker

Начиная с `v0.3.32`, runtime API может отдавать `market_stream_runtime_boundary`
как runtime-boundary-only surface для будущего Binance public market WebSocket worker. Этот surface:

- фиксирует marker `market stream live runtime boundary v1`
- отделяет будущий worker/process lifecycle от API route
- фиксирует worker owner, worker states, allowed transitions и stop conditions
- фиксирует authority boundary: UI read-only, API route read-only snapshot, execution authority none
- фиксирует input/output contract будущего worker без записи в REST snapshot, account state, order state или fills
- не открывает WebSocket connection
- не запускает worker или supervisor
- не подключает user data stream, account events, order events или fills
- не меняет REST snapshot canonical truth или execution authority
- может surfaced через journal/events как read-only operator evidence

Обязательные правила:

- runtime boundary не запускает worker
- runtime boundary не открывает WebSocket
- API route не должен владеть WebSocket lifecycle
- UI не должен управлять start/stop/reconnect
- runtime boundary не подменяет REST snapshot truth
- future snapshot candidate должен идти отдельным patch после boundary

### III-16. Market stream snapshot candidate не перезаписывает REST snapshot truth

Начиная с `v0.3.33`, runtime API может отдавать `market_stream_snapshot_candidate`
как snapshot-candidate-contract-only surface для будущего Binance public market stream data. Этот surface:

- фиксирует marker `market stream snapshot candidate v1`
- описывает backend-owned candidate layer поверх будущего public market stream worker
- оставляет `rest_snapshot` единственным canonical market source текущей стадии
- фиксирует accepted streams/event types для `bookTicker`, `trade` и `kline`
- фиксирует event-time/receive-time policy для будущих stream events
- запрещает candidate writes, REST overwrite и merge без отдельного explicit gate
- не открывает WebSocket connection
- не запускает worker или supervisor
- не подключает user data stream, account events, order events или fills
- не меняет REST snapshot canonical truth или execution authority
- может surfaced через journal/events как read-only operator evidence

Обязательные правила:

- snapshot candidate не перезаписывает REST snapshot truth
- snapshot candidate не открывает WebSocket
- snapshot candidate не запускает worker
- snapshot candidate не является merge gate
- bookTicker candidate обязан использовать receive-time freshness, потому что Spot bookTicker payload не несёт event time field
- trade/kline candidate обязан сохранять event-time/trade-time/kline-time fields перед future merge
- future user data stream должен идти отдельным signed/account-sensitive patch после public market candidate chain

### III-17. User data stream readiness не открывает WebSocket API session

Начиная с `v0.3.34`, runtime API может отдавать `user_data_stream_readiness`
как signed-readiness-only surface для будущего Binance Spot User Data Stream. Этот surface:

- фиксирует marker `user data stream readiness v1`
- описывает WebSocket API подписку как signed/account-sensitive слой
- фиксирует API-key/signature requirements, subscriptionId и лимиты user-data subscriptions
- фиксирует accepted account/order events: `outboundAccountPosition`, `balanceUpdate`, `executionReport`, `listStatus`, `eventStreamTerminated`, `externalLockUpdate`
- не открывает WebSocket API session
- не запускает user data stream worker или subscription
- не использует deprecated listenKey path на `wss://stream.binance.com`
- не записывает account/order/fill truth в canonical state
- не создаёт exchange submit authority или execution authority
- может surfaced через journal/events как read-only operator evidence

Обязательные правила:

- user data stream readiness не открывает WebSocket API session
- user data stream readiness не создаёт subscriptionId
- listenKey path не является продуктовой нормой
- `executionReport` в этом слое является read-only event candidate, а не правом отправлять ордера
- account/order/fill events не должны менять canonical state до отдельного runtime skeleton и merge gate
- future user data stream runtime skeleton должен идти отдельным patch после readiness

### III-18. User data stream runtime skeleton не подписывается и не пишет account/order/fill truth

Начиная с `v0.3.35`, runtime API может отдавать `user_data_stream_runtime`
как runtime-skeleton-only surface для будущего Binance Spot User Data Stream. Этот surface:

- фиксирует marker `user data stream runtime skeleton v1`
- описывает будущий WebSocket API session lifecycle без открытия session
- фиксирует endpoint `wss://ws-api.binance.com:443/ws-api/v3` и testnet endpoint
- фиксирует worker owner `platform.runtime.user_data_stream_worker`, но оставляет worker в `NOT_STARTED`
- фиксирует `session.logon`, `session.status`, `userDataStream.subscribe`, `userDataStream.subscribe.signature`, `session.subscriptions` и `userDataStream.unsubscribe` как будущую sequence
- фиксирует ping/pong/TTL/subscription limits как runtime skeleton constraints
- не открывает WebSocket API session
- не делает `session.logon`
- не отправляет `userDataStream.subscribe` или `userDataStream.subscribe.signature`
- не создаёт `subscriptionId`
- не использует deprecated listenKey path на `wss://stream.binance.com`
- не пишет balances/orders/fills/account locks в canonical state
- не создаёт exchange submit authority или execution authority
- может surfaced через journal/events как read-only operator evidence

Обязательные правила:

- user data stream runtime skeleton не открывает WebSocket API session
- user data stream runtime skeleton не отправляет subscription request
- user data stream runtime skeleton не создаёт subscriptionId
- user data stream runtime skeleton не пишет account/order/fill truth
- `executionReport` остаётся read-only event input, а не правом отправлять или менять ордера
- UI не может стартовать/останавливать/reconnect user data stream worker
- future `0.4.x` переход должен отдельно решить, когда skeleton превращается в live worker и какие merge gates требуются

---

## IV. Русский язык интерфейса

### IV-1. Screen-facing UI — русский по умолчанию
Все screen-facing элементы, видимые оператору, должны по умолчанию быть на русском языке.

Это правило распространяется на:
- названия экранов
- вкладки
- кнопки
- статусы
- подписи
- explain blocks
- why-not surfaces
- journal/replay labels
- alerts / notifications
- operator summaries
- названия панелей
- empty states
- unavailable/degraded markers
- next steps / operator guidance

Смешанный русский/английский UI не считается нормой
и должен целенаправленно устраняться в screen-facing слоях.

### IV-2. Честный unavailable/degraded экран лучше demo-нормы
Если реальная operator-facing surface ещё не готова полностью,
UI должен предпочесть честный экран вида:
- unavailable
- degraded
- not ready
- runtime truth missing

вместо визуально законченной demo-подмены.

Для боевого MONTRIX это обязательно, потому что:
- operator cockpit не должен приучать к выдуманной operational truth
- explainability требует показывать, чего именно сейчас не хватает
- fail-closed discipline требует честно показывать отсутствие готового path

### IV-3. Английский в screen-facing UI допустим только по явному основанию
В screen-facing UI английский допустим только для:
- exchange-specific символов и market pairs
- общепринятых рыночных сокращений
- технических reason / blocker / status codes, если их перевод ухудшает точность
- иных случаев, где перевод делает operator-facing смысл хуже, а не лучше

Английские screen-facing labels не должны оставаться просто потому,
что они пришли из внутреннего контракта, кода или dev-заглушки.

### IV-4. Технические имена могут оставаться английскими
Код, contracts, module names, class names и internal schemas
могут оставаться английскими.

### IV-5. Критические operator-facing тексты должны быть особенно понятны
Особое внимание на русском языке должно уделяться:
- stop / hard stop
- blockers
- trade allowed / trade blocked
- explain / why-not
- safe / degraded / incompatible
- recovery / reconcile warnings
- confirm / cancel semantics
- operator request / review / next action
- unavailable / not ready / runtime truth missing

---

## V. Explain-first UI

### V-1. UI обязан сначала объяснять, а не подталкивать к действию
Оператор должен сначала видеть:
- текущее состояние
- blockers
- почему действие разрешено или запрещено
- readiness
- risk context
- explain summary

а уже потом action surface.

### V-2. WHY NOT — first-class UI object
`WHY NOT` / blockers / reasons / primary reason code
обязаны быть частью главного operator experience.

### V-3. UI не “украшает” причины
UI отображает причины так, как они зафиксированы системой,
не подменяя их произвольной интерпретацией.

---

## VI. Canonical operator screens

Канонический набор основных экранов MONTRIX должен эволюционно включать:

### VI-1. Main / Operator Overview
Главный операторский экран:
- состояние системы
- режим
- blockers
- why-not
- readiness
- safe/degraded truth
- последние критические сигналы и уведомления

### VI-2. Market / Workspace
Экран рынка и рабочего пространства:
- chart-first layout
- плотный terminal/scalping-style composition
- market context
- selected symbol/timeframe
- overlays / indicators / market truth
- operator-facing market diagnostics
- быстрый доступ к связанным positions / orders / strategy state / explain context

### VI-2-A. Markets / Browser
Начиная с `v0.2.11` shell должен различать:
- навигационный sidebar
- отдельный operator-facing экран `Рынки`

Экран `Рынки` предназначен для:
- быстрого поиска инструмента
- фильтрации live markets
- сортировки market universe
- выбора основного рабочего инструмента
- перехода в `Рынок / Workspace`

Контракт экрана `Рынки`:
- источник данных только live read-only runtime projection
- layout: верхняя панель + мини-скринер + таблица + карточка
- экран остаётся строго read-only
- экран не получает hidden trading authority
- длинный live universe-list не должен жить в sidebar
- экран обязан явно показывать источник данных (`LIVE / DEGRADED / OFFLINE`)
- экран обязан показывать последнее обновление market payload
- при пустом runtime payload экран не должен подменять live-state demo-таблицей
- выбранный инструмент должен быть легко находим в таблице
- автоматическая синхронизация выбранного инструмента не должна прокручивать page viewport браузера
- допустим только локальный scroll внутри таблицы / market-list pane
- верхняя панель должна поддерживать:
  - search
  - quote filter
  - only TRADING
  - only watchlist
  - sorting
  - system presets
  - saved filters
- mini-screener должен поддерживать:
  - min 24h volume
  - max spread
  - диапазон 24ч %
  - liquid-only toggle
- user saved filters допустимо хранить в frontend local persistence до backend user-settings stage
- watchlist mutation на этой стадии допустимо хранить в frontend local persistence
- primary symbol selection на этой стадии допустимо хранить в frontend local persistence
- даже при local persistence эти значения должны быть подняты до canonical shell surface, а не оставаться скрытым ad hoc component-state
- начиная с `v0.3.23`, root shell обязан быть единственным владельцем canonical operator market state; `MarketsWorkspace` не должен хранить дублирующие local copies `watchlist / primary / selected` как вторую truth-line
- экран `Рынки` должен позволять:
  - добавить / убрать инструмент из watchlist
  - сделать инструмент основным
  - открыть основной или выбранный инструмент во вкладке `Рынок`
- shell обязан иметь отдельный operator market context contract для:
  - primary symbol
  - selected symbol
  - watch symbols
- non-market workspaces (`Портфель`, `Стратегия`, `Объяснение`, `Журнал`) должны показывать
  единый operator-context слой:
  - `Статус контура`
  - `Primary reason`
  - `Следующее действие`
  чтобы operator shell читался консистентно между вкладками
- начиная с `v0.3.5`, shell может иметь отдельный экран `Кокпит`
  как главную operator-facing точку входа,
  если он:
  - не создаёт новую business truth
  - не добавляет hidden authority
  - собирает уже существующие canonical surfaces
  - оставляет остальные вкладки как детализацию, а не удаляет их

### VI-3. Portfolio
Экран капитала и портфеля:
- balances
- total
- exposure
- allocation
- PnL
- concentration/risk visibility

### VI-4. Positions / Trades
Экран позиций и сделок:
- active positions
- ownership
- trade history
- execution outcomes
- lifecycle state

### VI-5. Strategies
Экран стратегий:
- список стратегий
- strategy status
- strategy explain/ownership/capacity context
- lifecycle / block / mode visibility

### VI-6. Explain
Экран explainability:
- why-not
- latest decision context
- gate results
- risk blockers
- intelligence/recommendation context
- operator-facing reasoning summary

### VI-7. Journal
Экран истории:
- system events
- decision events
- operator actions
- execution events
- filters / timeline

### VI-8. Replay / Incident
Экран replay и расследования:
- incident summary
- reconstruction
- replay context
- post-mortem visibility

### VI-8-A. Exchange / Venue visibility
В эволюционном multi-exchange направлении UI должен быть готов показывать:

- текущую активную биржу / venue
- exchange readiness
- exchange-specific blockers
- exchange-specific constraints
- exchange truth freshness
- venue-scoped balances / positions / orders

Но такие surfaces остаются read-oriented и не дают UI direct execution authority.

### VI-9. Settings
Экран настроек и политик:
- inspection-first
- visible modes
- visible policies/limits
- visible environment/release context

Settings не должны быть скрытым control-surface execution semantics.

---

## VII. Action surfaces

### VII-1. UI может содержать actions, но только как безопасные operator actions
Разрешены только такие action surfaces, которые:
- явно оформлены как request/command
- имеют понятный scope
- проходят через canonical backend command path
- не обходят gates
- журналируются

### VII-2. Manual confirm surface допустим
UI может показывать:
- proposed action
- параметры
- risk/explain context
- confirm / cancel

### VII-3. Hidden-action UX запрещён
Запрещены:
- действия, замаскированные под “настройки”
- действия без explain context
- действия без clear scope
- multi-meaning buttons, неочевидные для оператора

---

## VIII. What UI forbids

Запрещено:

- direct BUY / SELL authority из UI в обход execution path
- direct exchange calls from UI
- UI-owned policy changes that instantly mutate execution semantics
- panic semantics as undocumented shortcut
- settings as hidden execution control
- strategy as button-with-authority
- hidden auto-enablement from UI
- UI-local business truth that conflicts with canonical runtime truth

---

## IX. Legacy / external UI references

### IX-1. External products are reference-only
MoonTrader, MoonBot, старые прототипы и другие терминалы
могут использоваться только как UX/reference sources.

### IX-2. Что можно заимствовать
Допустимо заимствовать:
- плотные таблицы
- filters / sorting
- list → detail layouts
- chart-first workspace patterns
- compact cockpit summaries
- terminal-grade visual ergonomics
- scalping-style workspace composition
- fast terminal navigation patterns
- плотный visual rhythm, характерный для сильных crypto terminals
- strategy packaging patterns, характерные для сильных bot platforms
- signal/operator flow patterns
- smart-trade-like order composition patterns
- portfolio / allocation visibility patterns
- reaction/event strategy operator visibility patterns

Для первой UI-линии MONTRIX целевое визуальное направление:
- плотный trading terminal
- scalping-style ergonomics
- по ощущению ближе к MoonTrader-class терминалам,
  но без копирования чужой authority model или бренда

### IX-2-A. Unified dark neon terminal identity

Для текущей shell-линии MONTRIX screen-facing visual direction фиксируется как:

- dark neon terminal
- глубокий тёмный фон
- холодные сине-циановые базовые акценты
- зелёные positive/readiness акценты
- янтарные warn/operator-attention акценты
- малиново-красные danger/blocker акценты
- плотный terminal rhythm без “воздушного SaaS-dashboard” ощущения

Это означает:

- все основные вкладки shell обязаны использовать один visual family
- вкладка `Рынки` не может иметь отдельный визуальный язык
- `Кокпит`, `Рынок`, `Портфель`, `Стратегия`, `Объяснение`, `Журнал`, `Рынки`
  должны восприниматься как части одного терминала
- допустимы различия по composition,
  но не по фундаментальному visual identity

Нормативное следствие для design references:

- допустимо использовать сильные terminal-grade dark neon references
- допустимо использовать chart/candle/cyber-control-room mood references
- недопустимо копировать чужой продуктовый brand look 1:1
- недопустимо превращать MONTRIX в imitation skin другого терминала
- reference layer помогает выбрать лучшее,
  но каноном остаётся только зафиксированный MONTRIX visual contract

#### Палитра и атмосфера

Базовая visual atmosphere MONTRIX:

- почти чёрный / navy-black фон
- холодный сине-неоновый undertone
- cyan / electric blue как primary accent
- neon green как positive/live accent
- amber / orange как warning/manual-attention accent
- red / red-orange как blocker/risk accent

Семантика цветов:

- `good / ready / live / allow / synced` → green-cyan family
- `selected / focused / primary / control emphasis` → blue-cyan family
- `warn / degraded / manual attention / partial truth` → amber family
- `danger / blocked / denied / critical risk` → red family
- `secondary / unavailable metadata / passive chrome` → muted blue-gray family

#### Фоновые слои и глубина

MONTRIX обязан использовать layered dark-shell модель:

- Layer 0 — global background
- Layer 1 — shell chrome background
- Layer 2 — cards / tables / workspace panels
- Layer 3 — active / selected / highlighted surfaces

Допустимо:

- мягкий radial glow
- слабая market-tech texture
- faint grid/trace atmosphere
- controlled neon edge emphasis

Запрещено:

- шумные фоны под текстом
- яркие декоративные картинки под данными
- случайные светлые surface-blocks
- consumer-like white/gray cards

#### Панели и surface grammar

Все screen-facing panels обязаны строиться из одного terminal-family surface grammar:

- тёмный panel background
- тонкий холодный border
- controlled glow только для focus/primary/highlight состояний
- одинаковая логика header/body/summary/action surface

Типы панелей shell:

- status panel
- summary panel
- explain panel
- table panel
- rail panel
- selected-instrument / detail panel

#### Типографика

Типографика shell обязана быть единой по всем вкладкам.

Обязательные текстовые роли:

- screen title
- section title
- panel label
- primary value
- secondary metadata
- technical/runtime code text

Правила:

- screen-facing русский текст должен быть главным языком интерфейса
- важные значения должны быть визуально сильнее labels
- вторичный текст обязан быть приглушён,
  но не превращаться в малоконтрастный шум
- technical/runtime identifiers допустимо визуально отличать,
  но они не должны захватывать весь visual hierarchy

#### Таблицы

Таблицы MONTRIX обязаны жить по одному terminal table contract.

Едиными должны быть:

- высота строк
- padding ячеек
- стиль header row
- selected row behavior
- hover behavior
- empty/unavailable behavior
- visual density
- cell typography

Визуальная система таблиц обязана быть semantic-first,
а не декоративной.

#### Графики

Chart surfaces должны быть согласованы с shell theme.

Базовые правила:

- тёмный chart background
- тонкая спокойная grid
- читаемые свечи
- controlled glow, а не декоративная засветка
- overlays и indicators ограничиваются операторской читаемостью

Рост/позитив:
- green-cyan family

Падение/негатив:
- red-orange family

#### Brand integration

MONTRIX visual canon обязан быть согласован с текущим brand-layer:

- логотип и иконка задают характер visual identity
- shell theme не должен жить отдельно от brand direction
- brand usage допустим в shell chrome,
  но без перегруза экрана большими декоративными блоками

Референсная формула visual direction:

- бренд и иконка: текущий MONTRIX logo layer
- shell/cockpit atmosphere: terminal-grade dark neon workspace
- market energy: candle / grid / chart references
- neon mood references — только как mood layer,
  а не как право превращать продукт в poster-like cyberpunk UI
  
Обязательные элементы единого visual contract:

- единая типографика shell
- единая палитра базовых поверхностей
- единый border language
- единая система radius/shadow/glow
- единая scale-сетка плотности
- единые tone mappings для good / warn / danger / neutral
- единый стиль table/card/header/control surfaces

#### Code-level visual system contract

Начиная с `v0.3.16` зафиксированный visual canon обязан жить не только в документах,
но и в явном code-level contract слое frontend-а.

Минимальный обязательный состав такого слоя:

- единая палитра `dark neon terminal`
- единые surface tokens для:
  - shell chrome
  - cards / panels
  - controls
  - tables
  - selected / active surfaces
- единые semantic tones:
  - `good`
  - `warn`
  - `danger`
  - `neutral`
  - `info`
- единая terminal-family typography contract
- единые glow / border / shadow rules
- единые правила для `table / card / chart / signal` surfaces
- явная привязка к MONTRIX brand-style, а не отдельная ad hoc тема

Нормативные следствия:

- screen-facing palette не должна разъезжаться по локальным inline-решениям
- status-colored surfaces должны строиться от общих semantic tokens
- таблицы, карточки, control surfaces и signal boxes должны брать базовую grammar
  из общего visual-system слоя
- brand look `MONTRIX` должен быть согласован с shell chrome, а не существовать отдельно
- добавление новой вкладки или нового screen-facing блока должно сначала расширять общий visual contract,
  а не вводить новый локальный visual dialect

#### Палитра и атмосфера

Базовая visual atmosphere MONTRIX:

- почти чёрный / navy-black фон
- холодный сине-неоновый undertone
- cyan / electric blue как primary accent
- neon green как positive/live accent
- amber / orange как warning/manual-attention accent
- red / red-orange как blocker/risk accent

Семантика цветов:

- `good / ready / live / allow / synced` → green-cyan family
- `selected / focused / primary / control emphasis` → blue-cyan family
- `warn / degraded / manual attention / partial truth` → amber family
- `danger / blocked / denied / critical risk` → red family
- `secondary / unavailable metadata / passive chrome` → muted blue-gray family

#### Фоновые слои и глубина

MONTRIX обязан использовать layered dark-shell модель:

- Layer 0 — global background
- Layer 1 — shell chrome background
- Layer 2 — cards / tables / workspace panels
- Layer 3 — active / selected / highlighted surfaces

Допустимо:

- мягкий radial glow
- слабая market-tech texture
- faint grid/trace atmosphere
- controlled neon edge emphasis

Запрещено:

- шумные фоны под текстом
- яркие декоративные картинки под данными
- случайные светлые surface-blocks
- consumer-like white/gray cards

#### Панели и surface grammar

Все screen-facing panels обязаны строиться из одного terminal-family surface grammar:

- тёмный panel background
- тонкий холодный border
- controlled glow только для focus/primary/highlight состояний
- одинаковая логика header/body/summary/action surface

Типы панелей shell:

- status panel
- summary panel
- explain panel
- table panel
- rail panel
- selected-instrument / detail panel

#### Типографика

Типографика shell обязана быть единой по всем вкладкам.

Обязательные текстовые роли:

- screen title
- section title
- panel label
- primary value
- secondary metadata
- technical/runtime code text

Правила:

- screen-facing русский текст должен быть главным языком интерфейса
- важные значения должны быть визуально сильнее labels
- вторичный текст обязан быть приглушён,
  но не превращаться в малоконтрастный шум
- technical/runtime identifiers допустимо визуально отличать,
  но они не должны захватывать весь visual hierarchy

#### Таблицы

Таблицы MONTRIX обязаны жить по одному terminal table contract.

Едиными должны быть:

- высота строк
- padding ячеек
- стиль header row
- selected row behavior
- hover behavior
- empty/unavailable behavior
- visual density
- cell typography

Визуальная система таблиц обязана быть semantic-first,
а не декоративной.

#### Графики

Chart surfaces должны быть согласованы с shell theme.

Базовые правила:

- тёмный chart background
- тонкая спокойная grid
- читаемые свечи
- controlled glow, а не декоративная засветка
- overlays и indicators ограничиваются операторской читаемостью

Рост/позитив:
- green-cyan family

Падение/негатив:
- red-orange family

#### Brand integration

MONTRIX visual canon обязан быть согласован с текущим brand-layer:

- логотип и иконка задают характер visual identity
- shell theme не должен жить отдельно от brand direction
- brand usage допустим в shell chrome,
  но без перегруза экрана большими декоративными блоками

Референсная формула visual direction:

- бренд и иконка: текущий MONTRIX logo layer
- shell/cockpit atmosphere: terminal-grade dark neon workspace
- market energy: candle / grid / chart references
- neon mood references — только как mood layer,
  а не как право превращать продукт в poster-like cyberpunk UI

Запрещено:

- чтобы одна вкладка выглядела как terminal,
  а другая как generic admin dashboard
- держать screen-facing palette и typography в ad hoc inline-стилях
- вводить новый visual language локально внутри одного workspace без общего contract
- дрейфовать в светлый, плоский, consumer-like интерфейс
- превращать MONTRIX в декоративный sci-fi poster вместо operator terminal

### IX-3. Что нельзя переносить как authority model
Запрещено переносить:
- UI-driven execution authority
- risk-as-button model
- hidden settings-driven trading control
- strategy-as-direct-action semantics
- panic/action chaos UX

---

## X. Desktop shell

### X-1. Desktop shell допустим как основная operator surface
MONTRIX допускает desktop shell как canonical operator terminal.

### X-2. Desktop shell не отменяет authority boundaries
Даже если интерфейс выглядит как полноценный trading terminal,
он не получает hidden direct execution authority.

### X-3. Desktop shell должен поддерживать cockpit-grade UX
Допустимы:
- chart-first layout
- multi-panel layout
- compact top strip
- portfolio summary badges
- strategy summaries
- market/universe browser
- operator command surfaces
- Russian-first labeling
- stable upper-fold geometry across `unavailable / degraded / live`
- fixed-height metric cards before any page-level vertical reflow

При этом:
- real runtime values не должны визуально “поднимать” или “просаживать” shell
- top strip, cockpit summary cards и compact market context обязаны сохранять одинаковый
  vertical budget во всех честных runtime состояниях
- screen-facing metric values сначала подчиняются `nowrap / overflow-hidden / ellipsis`,
  и только потом допускается пересборка layout
- market browser во вкладке `Рынки` обязан использовать один и тот же page-shell contract
  в `unavailable / degraded / live`: одинаковый header-stack, одинаковую высоту filter band
  и одинаковую трёхпанельную геометрию (`summary / table / selected instrument`)
- смена `selected row`, появление live payload и восстановление runtime после offline/unavailable
  не должны визуально уводить вкладку `Рынки` вверх или вниз через page-level scroll

### X-3-A. Единый page-shell contract для всех основных вкладок

Все основные workspace-вкладки MONTRIX обязаны подчиняться единому page-shell contract.

К этому набору относятся:

- `Кокпит`
- `Рынок`
- `Портфель`
- `Стратегия`
- `Объяснение`
- `Журнал`
- `Рынки`

Это не означает,
что каждая вкладка обязана иметь одинаковый content layout.

Это означает,
что каждая вкладка обязана иметь один и тот же уровень shell-родства:

- общий верхний chrome
- единый visual header-budget
- единый padding/rhythm
- единый card/table language
- единый operator-context language
- единый font/palette/background contract

Следовательно:

- page-shell должен быть общим,
  а workspace-content — специализированным
- `Рынки` могут иметь browser-layout,
  но не должны выпадать из общего shell-style
- `Кокпит` может быть summary-first,
  но не должен иметь отдельный visual grammar
- `Портфель`, `Стратегия`, `Объяснение`, `Журнал`
  не должны дрейфовать в разные визуальные семейства

Нормативное правило:
сначала строится единый shell/theme/layout contract,
и только затем поверх него различаются конкретные workspace-композиции.

Дополнительный visual-invariant:

- unavailable / degraded / live состояния не имеют права менять базовую геометрию вкладки
- page-shell должен оставаться тем же,
  даже если content-state внутри panels меняется
- visual parity между вкладками важнее локальной ad hoc удобности одного экрана

### X-3-B. Shared workspace primitive layer

Для convergence shell недостаточно только общего theme-файла.

MONTRIX обязан постепенно собирать **shared workspace primitive layer**
для повторяющихся visual blocks, чтобы близкие по роли экраны
не расходились в локальные ad hoc стили.

К таким shared primitives относятся как минимум:

- workspace header block
- metric card
- label/value row
- bullet list
- reason / action signal box

Нормативные правила:

- `Портфель`, `Стратегия`, `Объяснение`, `Журнал`
  не должны держать независимые локальные реализации
  одних и тех же header/list/signal/value-row паттернов
- если visual block повторяется минимум на двух основных вкладках,
  он должен рассматриваться как кандидат в shared primitive
- refactor должен идти через primitive-layer,
  а не через копирование ещё одного inline-style блока
- layout-специфика вкладки может отличаться,
  но visual grammar примитивов должна совпадать

Это особенно важно для:

- заголовка workspace
- explain bullet lists
- rows вида `label -> value`
- attention / reason / next-action boxes

Допускается поэтапный rollout:

- сначала non-market workspaces
- затем cockpit / market
- затем browser-specific convergence для вкладки `Рынки`

### X-4. Viewport-first shell и политика локального scroll

MONTRIX проектируется от **доступного viewport браузера**,
а не от номинального разрешения монитора.

Для screen-facing shell это означает:

- источник layout-истины — доступные ширина и высота viewport браузера
- aspect ratio (`4:3`, `16:9`, `16:10` и т.д.) влияет на reflow,
  но не является отдельным источником истины сам по себе
- browser chrome, zoom, OS scaling и windowed/fullscreen режим
  считаются нормальной средой исполнения UI,
  а не дефектом пользователя
- фиксированные пиксельные размеры не должны быть главной моделью shell-layout
- shell должен строиться от доступного пространства браузера,
  а не от номинального размера физического экрана

Нормативные правила shell:

- глобальный scroll страницы запрещён
- shell должен по возможности помещаться в доступный viewport целиком
- глобальный горизонтальный scroll запрещён
- при нехватке места shell обязан переходить в compact / reflow layout,
  а не выталкивать страницу в page overflow
- top strip, sidebar, main workspace и right rail
  не должны требовать глобального scroll страницы как нормального режима
- shell не должен проектироваться как один фиксированный pixel-perfect desktop
- размеры panel/layout-зон должны задаваться в первую очередь
  относительными величинами и диапазонами,
  а не жёсткими абсолютными пиксельными значениями

Размерный контракт shell:

- ширины и высоты shell-зон должны задаваться преимущественно
  через relative sizing, flexible tracks и диапазоны
- допустимы percent-based, fraction-based и viewport-based размеры
- обязательны нижние и верхние границы через min/max-подход
- layout должен использовать reflow по диапазонам viewport,
  а не по одному "эталонному" разрешению
- для shell важны не только диапазоны ширины,
  но и диапазоны доступной высоты viewport
- допустимо вводить режимы `wide`, `desktop`, `tight`,
  `compact-height` и аналогичные им shell-state режимы
- pixel-значения допустимы как guardrail / clamp / minimum / maximum,
  но не как единственная модель компоновки
  
Локальный scroll на текущей cockpit-линии допускается только:

- внутри панели рыночного списка / таблицы

Это означает:

- `Рынки` / market browser могут иметь собственный local scroll container
- data-heavy market table может скроллиться внутри своей панели
- внутри этой панели допустим только вертикальный scroll
- горизонтальный scroll внутри рыночной панели недопустим
- это исключение не распространяется автоматически на остальные части UI
- остальные screen-facing панели должны ужиматься,
  менять плотность и перестраиваться,
  а не переводить весь shell в page scroll

Для текущей operator UI-линии MONTRIX правило фиксируется жёстко:

> **Внешний scroll страницы не является нормой.  
> Допустимый scroll-контейнер текущей shell-линии — только панель рыночного списка / таблицы.  
> Внутри неё допустим только вертикальный scroll.  
> Горизонтальный scroll недопустим как на уровне страницы, так и внутри рыночной панели.**

Acceptance для shell:

- страница не должна требовать глобального horizontal scroll
- критичный operator-facing контур должен оставаться видимым в рамках shell
- если рыночных строк много, vertical scroll должен жить внутри market table panel,
  а не у всей страницы
- рыночная панель не должна требовать horizontal scroll

### X-4-A. Validation viewport baseline для текущей cockpit-линии

Для текущей активной cockpit-линии MONTRIX
фиксируется operator-facing validation viewport baseline:

- ширина: `1535 px`
- высота: `735 px`

Назначение этого baseline:

- это не "единственно правильное разрешение"
- это не отменяет viewport-first и adaptive/reflow подход
- это не запрещает поддерживать другие размеры окна
- это canonical validation budget для acceptance-проверки текущей shell-линии

Нормативные правила для этого baseline:

- основные screen-facing вкладки должны проходить visual sanity-check
  на viewport `1535 × 735`
- на этом viewport page-level vertical scroll не считается нормой
- на этом viewport page-level horizontal scroll запрещён
- допустимый local vertical scroll для текущей линии
  сохраняется только внутри market table panel во вкладке `Рынки`
- top strip, sidebar, main workspace shell и right-side context panels
  должны проектироваться так, чтобы не ломать этот baseline
- добавление новых screen-facing инструментов, карточек, фильтров,
  explain-блоков и action-panels не должно автоматически расширять shell
  за пределы этого viewport budget

Следствия для дальнейших patch'ей:

- новый UI-контент обязан сначала ужиматься,
  менять density и перестраивать локальную композицию
- только после исчерпания этого пути допустим пересмотр shell contract
- любое расширение screen-facing surface,
  которое ломает baseline `1535 × 735`,
  должно считаться regression-risk и сопровождаться отдельным обоснованием

Минимальный acceptance-check для этой линии:

- `Кокпит`
- `Рынок`
- `Портфель`
- `Стратегия`
- `Объяснение`
- `Журнал`
- `Рынки`

должны сохранять operator-usable geometry на viewport `1535 × 735`,
а вкладка `Рынки` дополнительно обязана удерживать local vertical table scroll
как единственный допустимый scroll-container текущей shell-линии.

### X-4-B. Code-level viewport acceptance guard для текущей shell-линии

Начиная с `v0.3.22`, validation viewport baseline `1535 × 735`
должен существовать не только как документное правило,
но и как явный code-level guard в shell/layout contracts.

Минимальный обязательный guard-layer:

- layout contract обязан фиксировать viewport lock contract
  для текущей cockpit-линии
- корневой shell обязан явно удерживать viewport height `100vh`
  и запрещать page-level `overflowX / overflowY` как нормальный режим
- main workspace shell обязан использовать `minHeight: 0` + `overflow: hidden`,
  чтобы page scroll не становился скрытым способом вместить новый screen-facing контент
- вкладка `Рынки` обязана читать budget большой таблицы от общего layout contract,
  а не от ad hoc локального magic-number без contract-обоснования
- допустимый local scroll container по-прежнему один:
  `data-markets-table-scroll="true"` внутри market table panel

Acceptance-маркеры для этого guard-layer:

- layout contract содержит `shellViewportGuardVersion`
- `App.tsx` содержит явный `data-shell-viewport-lock="true"`
- `App.tsx` удерживает `height/minHeight = 100vh` и `overflowX/overflowY = hidden`
- `App.tsx` удерживает `data-shell-main-viewport="true"` для main workspace shell
- `MarketsWorkspace.tsx` содержит `data-markets-viewport-budget="true"`
- budget высоты большой таблицы во вкладке `Рынки`
  читается через `OPERATOR_COCKPIT_LAYOUT.marketsTableViewportOffset`

### X-4-C. Shared workspace header lift для visual acceptance

Начиная с `v0.3.25`, если общий верхний блок вкладок
начинает съедать viewport budget, исправление должно идти через shared
workspace primitives, а не через локальную подгонку одной вкладки.

Обязательный contract для этой линии:

- `WorkspaceHeaderBlock` должен быть compact viewport-aware block
  с nowrap/ellipsis для heading / lead / note
- `WorkspaceMetricCard` должен использовать общий reduced min-height
  из `UNIFIED_WORKSPACE_PAGE_SHELL.metricCardMinHeight`
- `WorkspaceBulletList` и `WorkspaceValueRow` должны сохранять плотный terminal rhythm,
  чтобы cockpit summaries не раздували высоту страницы
- `UNIFIED_WORKSPACE_PAGE_SHELL.workspaceSummaryLiftVersion`
  фиксирует текущий code-level marker этого lift-pass
- этот lift-pass применяется ко всем workspace-вкладкам через shared primitives,
  а не через локальный visual dialect `Кокпита`

### X-5. Shell growth governance и nested surface rule

Начиная с `v0.4.10`, рост экранной структуры MONTRIX фиксируется как отдельный
shell governance contract.

Текущий canonical top-level shell состоит из 7 вкладок:

1. `Кокпит`
2. `Рынок`
3. `Портфель`
4. `Стратегия`
5. `Объяснение`
6. `Журнал`
7. `Рынки`

На ближайшей линии это правильная рамка. Новые backend/read-model/intelligence surfaces
не создают новую top-level вкладку автоматически.

Зрелая target-структура допускает 11 top-level вкладок:

1. `Кокпит`
2. `Рынок`
3. `Рынки`
4. `Портфель`
5. `Стратегия`
6. `Объяснение`
7. `Журнал`
8. `Ордера`
9. `Риск`
10. `Аналитика`
11. `Настройки`

Но эти вкладки добавляются только поэтапно, когда каждая из них имеет самостоятельную
operator value и не может быть честно размещена внутри существующих 7 вкладок.
Пустые, слабые или преждевременные top-level вкладки запрещены.

Второй уровень не считается top-level shell:

- `Исполнение`
- `Replay`
- `Контроль`
- `Уведомления`
- `Скринер`
- `Аккаунт`

Внутренние подпространства также не считаются top-level shell:

- `Позиции`
- `Сделки`
- `Сигналы`
- `Безопасность`
- `Готовность`
- `Политики`
- `Подключения`
- `Интеграции`
- `Данные`
- `Архив`
- `Отчёты`
- `Рабочие пространства`

Фундамент под рост shell закладывается заранее через:

- `screen registry`
- `block registry`
- `truth layers`
- `settings layer`
- `layout engine`
- `feature flags`

Но наличие foundation-layer не означает, что вкладка уже должна появиться в sidebar.
Top-level shell раньше времени не расширяется.

Ranked opportunities, intelligence diagnostics, signal fate, explanation inputs и audit trail
должны сначала размещаться как read-only блоки внутри существующих экранов:

- `Кокпит` — только компактная summary-строка или мини-карточка без роста shell
- `Объяснение` — основной read-only блок внутри фиксированной панели
- `Журнал` — audit/fate/explain события, но не новый большой ranked-list layout
- `Стратегия` — strategy-context surfaces без trading authority

Для data-heavy блоков действует правило viewport budget:

- новый блок нельзя просто добавлять вниз как вертикальное расширение страницы
- full ranked/diagnostic list должен жить внутри fixed-height panel
- допустим только локальный vertical scroll внутри такой панели
- внешний page-scroll и horizontal scroll остаются regression-risk
- baseline `1535 × 735` сохраняется как acceptance budget

Truth layers должны оставаться разделёнными:

- `Market truth`
- `Account truth`
- `Execution truth`
- `Strategy truth`
- `Risk / policy truth`
- `Operator state`
- `Workspace settings`
- `Snapshot / replay history`

Settings нельзя смешивать с runtime truth:

- `show_right_rail` — settings
- `selected_symbol` — operator state
- `safe_mode` — runtime/system truth
- `account_balance` — account truth
- `order_status_unknown` — execution truth

Будущая вкладка `Настройки` допускается только после появления достаточного объёма
настоящих workspace/layout/chart/table/watchlist/notification/operator UX settings.
До этого settings foundation может существовать без отдельной top-level вкладки.

### X-6. Diagnostics UI Surface v1

Начиная с `v0.4.14`, diagnostics UI surface появляется как вложенный read-only блок
во вкладке `Объяснение`, а не как новая top-level вкладка.

Обязательные свойства surface:

- читает backend-owned `intelligence_diagnostics` payload
- показывает `health_status`, visible/suppressed/blocked counts, audit/explain totals
  и top blockers/warnings
- использует fixed-height / scroll-contained panel
- не добавляет page-growth
- не создаёт horizontal scroll
- не открывает recommendation, action preview, order submit или UI command path
- при отсутствии payload показывает honest unavailable state, а не фейковую норму

`Кокпит` может получить только compact summary позже; полный diagnostics list должен
оставаться внутри `Объяснение` или второго уровня, пока не появится самостоятельная
operator value для отдельной mature analytics surface.

### X-7. Diagnostics UI Russian-first validation v1

Начиная с `v0.4.15`, screen-facing diagnostics surface дополнительно проходит
русский-first validation.

Для вкладки `Объяснение` это означает:

- статус diagnostics показывается оператору как `НОРМА / ВНИМАНИЕ / БЛОК / НЕТ ДАННЫХ`,
  а не как raw `GREEN / YELLOW / RED`
- `Audit / Explain` заменяется на `Аудит / Объяснение`
- `Priority / Review / Watch` заменяется на `Приоритет / Обзор / Наблюдение`
- `Warning` заменяется на `Предупреждение`
- empty-state говорит `Нет блокеров / предупреждений`, а не mixed English label
- helper text не должен говорить `backend-owned`, `ranked opportunity diagnostics`,
  `recommendation`, `submit` или `UI command path` как screen-facing операторский текст

Технические contract names и payload keys могут оставаться английскими в коде,
но экранный слой обязан переводить их в русский operator-facing язык.

### X-8. Journal diagnostics Russian-first follow-up v1

Начиная с `v0.4.16`, runtime event для diagnostics также обязан проходить
русский-first validation в `Журнале`.

Для события диагностики это означает:

- title показывается как `Диагностика сигналов`, а не mixed `Диагностика intelligence`
- status показывается как `НОРМА / ВНИМАНИЕ / БЛОК / НЕТ ДАННЫХ`,
  а не raw `GREEN / YELLOW / RED`
- detail показывает `всего / видимые / подавлены / блок`, а не
  `items / visible / suppressed / blocked`
- journal row использует screen-facing label `источник`, а не `source`

Этот follow-up не меняет backend payload contract и не добавляет новую UI surface.
Он только переводит уже существующий journal-visible diagnostics event в русский
operator-facing язык.

### X-9. Journal Runtime Events Russian-first Sweep v1

Начиная с `v0.4.17`, русский-first validation применяется не к одному diagnostics event,
а ко всему screen-facing runtime/event-журналу.

Обязательные правила:

- journal event title не должен показывать raw `Market runtime truth`, `Account read truth`,
  `Binance stream readiness`, `Market data stream skeleton`, `Market stream snapshot merge policy`,
  `Market stream live transport plan`, `Market stream live runtime boundary`,
  `Market stream snapshot candidate`, `User data stream readiness`,
  `User data stream runtime skeleton`
- journal event status не должен показывать raw `DEGRADED`, `NOT_CONFIGURED`,
  `SKELETON_READY`, `REST_SNAPSHOT_CANONICAL`, `PLAN_READY`, `BOUNDARY_READY`,
  `CANDIDATE_GATE_READY`, `READINESS_READY`, `WAITING_FOR_*` как операторский текст
- journal event detail не должен показывать raw `Ping`, `Clock offset`,
  `market data confirmed`, `Signed account-read confirmed`, `STREAM_*`,
  `MARKET_STREAM_*`, `USER_DATA_STREAM_*` как операторский текст
- journal source label должен показывать русский source label, например
  `серверная модель состояния`, `каркас рыночного потока`,
  `план транспорта рыночного потока`, `готовность пользовательского потока`,
  а не raw `platform.runtime.*`

Backend payload contract и machine-readable внутренние коды могут оставаться английскими.
Перевод выполняется на journal-facing boundary и не меняет runtime semantics,
execution authority, scanner worker, stream lifecycle, account/order/fill truth или UI command path.

### X-10. Compact Ranked Explain Surface v1

Начиная с `v0.4.18`, вкладка `Объяснение` может показывать compact ranked opportunities panel
как read-only очередь внимания поверх backend-owned `ranked_opportunities` payload.

Обязательные свойства surface:

- показывает `Очередь внимания`, а не raw `ranked opportunities` как screen-facing title
- читает backend-owned ranked read model через runtime payload
- показывает section counts и первые ranked items внутри fixed-height / scroll-contained panel
- при отсутствии ranked payload показывает honest unavailable/empty state
- не добавляет новую top-level вкладку
- не расширяет page height как отдельный большой list layout
- не создаёт horizontal scroll
- не открывает recommendation, action preview, order submit или UI command path
- не запускает scanner worker и не создаёт signal ingestion runtime

Screen-facing labels surface должны оставаться русскими. Technical payload keys могут оставаться
английскими в TypeScript/Python contracts, если они не выводятся оператору как raw text.

### X-11. Intelligence Runtime Surface Boundary v1

Начиная с `v0.4.19`, UI продолжает читать backend-owned runtime keys
`ranked_opportunities`, `intelligence_diagnostics`, `signal_source_readiness` и `market_context`,
но их backend-сборка должна проходить через отдельный intelligence runtime surface boundary.

Для UI это означает:

- runtime API payload shape не меняется
- screen-facing panels не получают новые полномочия
- `Очередь внимания` и `Диагностика сигналов` остаются read-only surfaces
- отсутствует recommendation, action preview, order submit или UI command path
- empty/unavailable state остаётся честным операторским состоянием

UI не должен знать, находится ли сборка intelligence surfaces внутри общего runtime assembler
или в отдельном platform boundary module. UI обязан зависеть от runtime payload contract,
а не от внутреннего места сборки surface.

### X-12. Time Sync Guard & Repair Assistant v1

Начиная с `v0.4.20`, UI обязан показывать time-sync guard как operator-visible
readiness truth, если backend runtime payload содержит repair metadata.

UI может показывать:

- clock offset
- max allowed offset
- repair hint
- repair command as copyable/read-only text in future surfaces
- requirement for administrator privileges

UI не может:

- запускать repair command скрыто
- менять системное время
- считать repair успешным без нового backend time-sync check
- включать arming / REAL / trading после repair
- превращать repair assistant в command path для execution

### X-13. Signal Source Readiness Surface v1

Начиная с `v0.4.21`, UI может показывать compact read-only
`signal_source_readiness` surface внутри вкладки `Объяснение`
или другой существующей operator-facing intelligence surface.

UI может показывать:

- aggregated readiness status
- ready / waiting / blocked / research_only counts
- per-source compact summary
- next action truth для оператора

UI не может:

- запускать scanner worker
- запускать signal ingestion runtime
- превращать readiness surface в recommendation
- превращать readiness surface в action preview
- создавать UI command path
- создавать execution authority

Surface должен укладываться в существующий shell
без новой top-level вкладки и без page-growth как отдельного большого signal manager.

### X-14. Market Context Layer v1

Начиная с `v0.4.22`, UI может показывать compact read-only
`market_context` surface внутри вкладки `Объяснение`
или другой существующей operator-facing intelligence surface.

UI может показывать:

- regime / liquidity / volatility labels
- spread / 24h change
- compact context summary
- next action truth для оператора

UI не может:

- запускать scanner worker
- запускать signal ingestion runtime
- превращать context surface в recommendation
- превращать context surface в action preview
- создавать UI command path
- создавать execution authority

Surface должен оставаться compact context package,
а не большим signal manager / analytics dashboard новой top-level вкладки.

### X-15. Signal Observation Runtime / External Contour / Venue Registry Foundation v1

Начиная с `v0.4.23`, UI может показывать compact read-only surfaces:

- `signal_observation_runtime`
- `external_intelligence_contour`
- `venue_registry`

Все три surface:

- живут внутри существующей вкладки `Объяснение`
- не создают новую top-level вкладку
- не запускают scanner worker / live ingestion runtime
- не создают recommendation, action preview, order submit или UI command path
- не создают execution authority

`venue_registry` может показывать future venues и их роли,
но не может маскироваться под live multi-exchange trading panel.
`external_intelligence_contour` может показывать future source families,
но не может становиться hidden second brain.

### X-16. Primary Market Live Candles Surface v1

Начиная с `v0.4.24`, вкладка `Рынок` обязана использовать реальный
read-only candles surface вместо декоративного псевдографика, если backend
вернул Binance REST `uiKlines` candles.

UI может:

- показывать OHLCV candles выбранного инструмента
- переключать локальный chart timeframe в пределах supported set
- показывать degraded/empty/disabled reason
- показывать last close / range / candle volume

UI не может:

- ходить в Binance напрямую
- открывать WebSocket или user-data stream
- показывать BUY/SELL или click-to-trade controls
- создавать recommendation, action preview, order submit или UI command path
- создавать execution authority

Если candles недоступны, UI обязан показать degraded/empty state,
а не возвращаться к псевдографику как будто он является live market truth.

### X-17. Cockpit Open Instruments Strip v1

Начиная с `v0.4.25`, `Кокпит` обязан показывать открытые/активные инструменты
компактно и не занимать крупный экранный блок одним дефолтным символом.

UI может:

- показывать список `openSymbols`
- подсвечивать active symbol
- отмечать primary symbol
- показывать last price / 24h change / spread / volume
- давать переход `Открыть график`

UI не может трактовать open instrument как:

- открытую позицию
- торговый сигнал
- recommendation
- action preview
- order submit
- UI command path
- execution authority

Если open symbols отсутствуют, UI обязан безопасно fallback к active/primary symbol
и не создавать фиктивные позиции или торговые намерения.

### X-18. Market Chart → Observation Explain Binding v1

Начиная с `v0.4.26`, вкладка `Объяснение` может показывать compact read-only
binding активного графика из вкладки `Рынок`.

UI может показывать:

- symbol / timeframe активного графика
- candles status
- candle count
- last close
- candle range
- candle volume
- freshness/source label
- authority = `ТОЛЬКО ЧТЕНИЕ`

UI не может трактовать chart observation как:

- торговый сигнал
- recommendation
- action preview
- order submit
- UI command path
- execution authority

Если график ещё не загружен или degraded, Explain обязан показывать это как truth,
а не подменять optimistic signal status.

### X-19. Signal Observation Intake Binding v1

Начиная с `v0.4.27`, UI может показывать `signal_observation_runtime`
как bounded signal intake fate для одного active/primary market-derived observation.

UI может показывать:

- intake status
- accepted/rejected counters
- current intake summary
- blockers / warnings
- authority = `ТОЛЬКО ЧТЕНИЕ`

UI не может трактовать accepted intake как:

- recommendation
- action preview
- order submit
- UI command path
- permission to trade
- execution authority

Если intake rejected/degraded/waiting, UI обязан показывать причину,
а не подменять её optimistic signal status.

### X-20. Recommendation Contracts & 0.4.x Closure v1

Начиная с `v0.4.28`, UI может показывать recommendation context contract
как read-only explain/audit surface.

UI может показывать:

- context kind
- allowed inputs count
- forbidden outputs count
- rules count
- authority = `ТОЛЬКО ЧТЕНИЕ`

UI не может трактовать recommendation context как:

- приказ
- action preview
- execution intent
- order submit
- UI command path
- permission to trade
- execution authority

Если contract unavailable, UI обязан показывать unavailable state,
а не optimistic recommendation status.

### X-21. Assisted Trading Foundation Contract v1

Начиная с `v0.5.0`, UI может показывать assisted trading foundation contract
как read-only stage-entry surface.

UI может показывать:

- active assisted stage
- contract mode
- state-machine count
- forbidden outputs count
- rule count
- authority = `ТОЛЬКО ЧТЕНИЕ`

UI не может трактовать assisted foundation contract как:

- confirm command
- cancel command
- action execution
- execution intent
- order submit
- UI command path
- permission to trade
- execution authority

Если assisted contract unavailable, UI обязан показывать unavailable state,
а не optimistic confirm/submit availability.

---

## XI. UI and observability

### XI-1. UI обязан показывать не только успехи, но и блокировки
Блокировки, degraded states, stale data и incompatibilities
так же важны, как и “всё хорошо”.

### XI-2. UI должен быть пригоден для operator trust
Если UI скрывает причину или вводит оператора в заблуждение,
это считается дефектом продукта.

### XI-3. Replay / Journal / Explain обязательны как UI capability
UI MONTRIX не может быть только “красивым execution shell”.
Он обязан давать trust surfaces.

---

## XII. Visual direction

### XII-1. MONTRIX — terminal-grade product
UI должен ощущаться как:
- серьёзный trading terminal
- operator cockpit
- плотный scalping-style workspace
- продукт для реальных money-decisions, а не toy dashboard

Для первой версии MONTRIX приоритет у:
- плотного terminal layout
- chart-first composition
- быстрого доступа к позициям / сделкам / балансу / стратегиям
- компактного operator summary strip
- высокой информационной плотности без потери explainability

### XII-2. Visual normalization contract для screen-facing cockpit-линии

Начиная с `v0.3.21`, для активной operator cockpit-линии
фиксируется обязательный visual normalization contract.

Его цель:

- убрать локально-случайный visual drift между вкладками
- свести экранные surface'ы к единому terminal-grade языку
- исключить ситуацию, когда каждая вкладка визуально живёт по собственным правилам
- сделать screen-facing shell одним продуктом, а не набором похожих экранов

Этот контракт обязателен для:

- `Кокпит`
- `Рынок`
- `Портфель`
- `Стратегия`
- `Объяснение`
- `Журнал`
- `Рынки`
- и всех очтальных
---

### XII-2-A. Typography contract

Screen-facing UI обязан использовать единый typography rhythm.

Нормативные роли текста:

- page heading
- page subtitle
- section eyebrow
- section title
- field label
- field value
- helper / note text
- table header
- table primary cell text
- table secondary cell text
- button text

Обязательные правила:

- одинаковая текстовая роль не должна визуально отличаться от вкладки к вкладке
- screen-facing title/subtitle не должны самопроизвольно менять визуальную иерархию
- helper text не должен выглядеть как случайный developer memo
- labels и values не должны жить в разных визуальных шкалах на разных экранах
- английские слова в screen-facing typography допускаются только там,
  где это действительно runtime/code-level truth,
  а не UI naming

---

### XII-2-B. Spacing and density contract

Screen-facing UI обязан использовать единый spacing / density rhythm.

Нормативные сущности:

- page inner padding
- section gap
- card padding
- compact card padding
- row height
- table row height
- button height
- inspector spacing
- rail spacing

Обязательные правила:

- одинаковые по роли блоки должны иметь одинаковую плотность
- shell не должен выглядеть как смесь terminal-density и document-density
- card-to-card расстояния не должны меняться без явной причины
- большие пустые зоны внутри screen-facing контейнеров не считаются нормой,
  если они не являются осознанным layout reserve

---

### XII-2-C. Unified component families

Следующие visual families считаются canonical и должны использоваться консистентно:

- header block
- metric card
- value row
- signal box
- table card
- inspector card
- status rail item
- note block
- action button tiers

Обязательные правила:

- одинаковая business role не должна отображаться разными visual families
  без явного обоснования
- если данные по сути являются value rows,
  их нельзя на одном экране показывать как table-like rows,
  а на другом как произвольные free-form cards
- signal/accent surfaces должны использоваться экономно и семантически,
  а не как декоративная заливка

---

### XII-2-D. Russian-first visual rule

Для screen-facing UI русский язык остаётся правилом по умолчанию
не только на уровне текста, но и на уровне naming consistency.

Обязательные правила:

- названия вкладок, экранов, секций, подсказок и note-block'ов
  должны быть screen-facing по-русски
- смешанный русский/английский title вида
  `Workspace`, `Explain`, `Viewport-first note`, `Operator market state`
  не считается зрелой нормой продукта
- английский допустим для:
  - тикеров
  - runtime status/code truth
  - protocol-level identifiers
  - exchange/native market labels, если они уже являются частью truth payload

---

### XII-2-E. Visual drift запрещён как нормальное состояние

Visual drift считается дефектом shell-линии,
если при сравнении вкладок видно, что:

- плавают размеры шрифта
- плавают отступы от border
- плавает плотность карточек
- одинаковые сущности отображаются по-разному
- helper/note surfaces выглядят как временные patch memo
- sidebar, right rail, inspector и main cards живут в разных visual системах

Начиная с этой фиксации,
новые screen-facing patch'и обязаны:

- усиливать единый visual contract
- уменьшать визуальный разброс между вкладками
- переиспользовать canonical primitives,
  а не создавать локальный стиль под одну страницу

---

### XII-2-F. Acceptance правило для дальнейших UI patch'ей

При visual review следующих patch'ей обязательно проверяется:

- typography consistency
- spacing consistency
- border/radius consistency
- button family consistency
- card family consistency
- русский-first consistency
- отсутствие визуального drift между вкладками

Если новая вкладка или новый экранный блок
ломает эти принципы,
это должно считаться regression-risk
и не должно приниматься как “допустимое локальное исключение”
без отдельного решения уровня contract.

### XII-2-G. Technical normalization path

Начиная с `v0.3.20-9`, visual normalization обязана идти
не через разрозненные inline-style patch'и,
а через общий technical foundation layer.

Минимальный состав такого слоя:

- shared theme tokens
- shared typography scale
- shared spacing / density scale
- shared card / row / signal primitives
- shared note / helper text semantics
- shared button height / radius / font rules

Обязательные правила:

- новые screen-facing workspace patch'и должны сначала использовать
  shared primitives и theme tokens
- локальное inline-style решение допустимо только как временный bridge,
  а не как конечная норма
- одинаковая visual role не должна вручную собираться заново
  на каждой вкладке
- drift в typography / spacing / density
  должен гаситься централизованно,
  а не косметически по месту

### XII-3. Красота не важнее truth
Нельзя жертвовать truth, explainability или clarity ради красивого интерфейса.

---

## XIII. Итог

UI MONTRIX — это:

- русскоязычный operator cockpit
- chart/workspace-first terminal layer
- explain-first interface
- safe command surface
- query/command separated system
- trusted visualization layer для control + automation + intelligence + trust

UI должен помогать оператору:
- видеть
- понимать
- принимать решение
- подтверждать допустимое действие
- расследовать поведение системы

Но UI не должен становиться скрытым execution engine.