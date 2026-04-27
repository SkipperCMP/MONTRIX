# MONTRIX — Binance-First Policy

## Статус документа
- Статус: CANONICAL
- Тип: operational / exchange policy
- Область: первая целевая биржа и её ограничения
- Уровень: изменяемый только через Governance Decision

---

## Назначение документа

Этот документ фиксирует:

- почему первой целевой биржей MONTRIX является Binance
- что означает Binance-first для архитектуры и продукта
- какие operational truths проект обязан учитывать с первого дня
- какие ограничения и правила обязательны для первого real-money path

Документ **не описывает**:
- общую архитектуру системы (см. `ARCHITECTURE.md`)
- абсолютные инварианты (см. `INVARIANTS.md`)
- полный execution contract (см. `REAL_EXECUTION.md`)
- product roadmap в целом (см. `PRODUCT_ROADMAP.md`)

---

## Базовый принцип

> **Первая реальная money-path линия MONTRIX строится под Binance.**

Это означает не просто наличие адаптера Binance,  
а построение первого боевого продукта с учётом именно Binance как operational truth.

---

## I. Почему Binance

Binance фиксируется как первая целевая биржа, потому что:

- это выбранная основная practical target exchange проекта
- это позволяет не распылять архитектуру на много exchange semantics сразу
- это ускоряет путь к первому реальному запуску
- это позволяет сфокусировать:
  - execution
  - risk
  - reconciliation
  - diagnostics
  - operator UX
  - fee/asset behavior
  на одной реальной operational модели

---

## II. Что означает Binance-first

### II-1. Binance-first не означает Binance-only навсегда
Политика Binance-first означает:
- первая реальная линия проектируется под Binance
- первый боевой релиз обязан быть согласован именно с Binance semantics
- другие биржи допустимы только позже и без разрушения первого stable path

### II-1-A. Binance-first не равен Binance-shaped dead end
Начиная с `v0.2.1` Binance-first трактуется так:

- первая operational truth фиксируется на Binance
- первый устойчивый release доводится именно на Binance
- будущая multi-exchange эволюция допускается документно уже сейчас
- внутренние контракты не должны проектироваться так,
  чтобы выход за пределы Binance требовал архитектурного слома

### II-1-B. Official exchange documentation set
Для будущего multi-exchange направления MONTRIX обязан поддерживать
явный reference set официальной документации бирж.

Минимальный reference set:

- Binance — https://developers.binance.com/docs/binance-spot-api-docs/rest-api
- OKX — https://www.okx.com/docs-v5/en/
- Bybit — https://bybit-exchange.github.io/docs/v5/intro
- Kraken — https://docs.kraken.com/api/
- Coinbase Exchange — https://docs.cdp.coinbase.com/exchange/docs/welcome

Этот набор нужен для:

- capability comparison
- precheck / filters awareness
- order / balance / account semantics comparison
- venue-specific diagnostics
- future connector planning

### II-1-C. Future venue registry не ломает Binance-first
Начиная с `v0.4.23`, проект может держать read-only future venue registry
для `bybit`, `okx`, `kraken`, `coinbase_advanced` и `hyperliquid`,
но это не меняет первое operational truth правило:

- Binance остаётся первым реальным execution path
- остальные venue появляются как foundation / readiness / capability truth
- registry не открывает multi-exchange execution authority
- registry не разрешает ранний spot/perp/arbitrage path

Следовательно, future venue registry совместим с Binance-first,
если он остаётся read-only foundation, а не hidden second execution path.

### II-1-D. Primary Market Live Candles Surface v1

Начиная с `v0.4.24`, первый боевой график MONTRIX строится от Binance Spot
public market data endpoint `GET /api/v3/uiKlines`.

Правила:

- `uiKlines` используется только как read-only market-data source
- UI запрашивает свечи только через MONTRIX backend endpoint
- поддерживаемые ранние интервалы: `1m / 5m / 15m / 1h / 3h`
- REST candles не считаются WebSocket stream candidate
- REST candles не создают execution intent, order submit или exchange submit authority

Следовательно, Binance-first график приближает продукт к реальному терминалу,
но не расширяет торговую власть.

### II-2. Binance-first означает product priority
Если есть конфликт приоритета между:
- абстрактной многобиржевостью
- и готовностью первого реального релиза,

приоритет у первого устойчивого Binance path.

---

## III. Первая боевая область — Binance Spot

### III-1. Первая боевая execution model
Первая real-money линия MONTRIX фиксируется как **Binance Spot-first**.

### III-2. Что это означает practically
Система обязана учитывать:
- spot order semantics
- spot balances
- spot asset ownership
- spot filters
- fee model
- execution readiness
- exchange truth reconciliation

### III-3. Futures / margin не являются обязательной частью first release
Они допустимы только как post-first-release расширение,
если не ломают first stable release discipline.

---

## IV. Exchange truth

### IV-1. Exchange truth важнее локальных догадок
Если локальное состояние MONTRIX расходится с фактическим состоянием Binance,
система обязана:
- не оптимистично продолжать торговлю
- поднять reconcile / diagnostics
- fail-closed обработать ситуацию

### IV-2. Snapshot не имеет права лгать про exchange state
Operator-facing snapshot/status surfaces должны максимально честно отражать:
- подтверждённое exchange truth
- или явно показывать, что truth не подтверждён

### IV-3. Unknown exchange state блокирует execution-facing optimism
Если:
- связь нестабильна
- биржа недоступна
- данные устарели
- reconcile не завершён

то система не имеет права вести себя так,
как будто состояние полностью известно.

---

## V. Binance constraints обязательны

### V-1. Binance filters — часть canonical real path
Первый боевой путь обязан учитывать exchange-level constraints, включая:
- precision
- step size
- minQty
- minNotional
- lot size
- order validity constraints

### V-2. Нельзя полагаться на “биржа сама отклонит”
Если система уже знает, что заявка невалидна по Binance constraints,
она обязана блокировать или корректно отклонять её до destructive execution path.

### V-3. Exchange rejection must be explainable
Если Binance отклоняет заявку,
это должно становиться наблюдаемым и explainable событием.

---

## VI. BNB fee context обязателен

### VI-1. BNB — не декоративный актив
Для Binance-first path BNB является operationally relevant asset,
так как влияет на комиссии и trading continuity.

### VI-2. Недостаток BNB должен быть операторски видим
Если BNB balance влияет на возможность нормального боевого режима,
это должно быть surfaced:
- в diagnostics
- в readiness
- в operator-facing blockers
- в explain / notifications

### VI-3. Fee-asset logic не может быть скрытой магией
Любые auto-topup / fee-related действия:
- не должны быть скрытыми
- должны быть явно разрешены каноном соответствующей стадии
- должны быть explainable и journaled

---

## VII. Exchange readiness

### VII-1. Binance connectivity — часть readiness model
Готовность к real execution должна учитывать:
- доступность Binance API
- корректность конфигурации
- подтверждённость режима
- свежесть данных
- готовность exchange-side context

На стадии `v0.2.7` эта идея должна впервые материализоваться в runtime-bearing typed truth,
которая входит в canonical execution gate даже до появления submit path.

Минимально required surfaces:
- key/env presence
- connectivity enabled flag
- health status
- ping truth
- account-read capability
- operator-visible blocker reason

Начиная с `v0.2.9`, Binance-first линия должна перестать показывать hardcoded pseudo-live values
в тех местах, где оператор ожидает реальные данные.

Следовательно:
- баланс должен идти из signed backend path
- BNB balance должен быть отдельной operator-visible surface
- spot-пары должны идти из полного live catalog, а не из ручного whitelist
- ping и time sync должны быть отдельными operator-visible surfaces
- отсутствие live data должно отображаться как `NO LIVE DATA`, а не как подставной demo balance
- auto-BNB-rebuy допускается только как отдельная controlled execution feature поверх уже готового reserve status layer

### VII-1-A. Time Sync Guard & Repair Assistant v1

Начиная с `v0.4.20`, Binance-first runtime обязан surfaced не только итоговый
`time_sync_ok`, но и explainable time-sync guard package:

- `server_time_ms`
- `local_time_ms`
- `clock_offset_ms`
- `max_allowed_offset_ms`
- `absolute_offset_ms`
- `repair_required`
- `repair_supported`
- `repair_requires_admin`
- `repair_command`
- `repair_hint`

Если offset превышает допустимый порог, MONTRIX обязан сохранять fail-closed readiness semantics
и показывать operator-visible repair path.

Repair path не является hidden automation:

- UI не запускает repair command
- repair требует явного действия оператора
- Windows repair требует administrator privileges
- после repair MONTRIX обязан повторно проверить Binance server time
- successful repair не включает REAL / arming / trading автоматически

### VII-2. Connectivity degradation должна быть surfaced явно
Degraded / unavailable exchange state должна быть:
- видна оператору
- участвовать в readiness
- участвовать в execution gate

### VII-3. Exchange unavailable не должен порождать silent chaos
Если Binance недоступен:
- новые сделки не должны открываться
- существующие позиции должны обрабатываться по канонической emergency/degraded semantics
- состояние должно быть operator-visible

---

## VIII. Reconciliation

### VIII-1. Reconciliation обязательна для Binance-first line
MONTRIX обязан уметь сопоставлять:
- local truth
- exchange truth
- persisted truth
- operator-visible truth

### VIII-2. После рестарта без reconcile нельзя считать систему fully ready
Если есть открытые позиции или неясный exchange state,
до reconcile система не имеет права изображать полную готовность к новой торговле.

### VIII-3. Reconcile failure must fail closed
Если reconcile не удалось:
- safe/degraded mode должен сохраняться
- execution authority не расширяется
- operator получает явные причины и действия

---

## IX. Балансы и активы

### IX-1. Балансы Binance — часть operator truth
Operator должен видеть:
- доступный капитал
- relevant asset balances
- operational fee context
- portfolio-facing balances

### IX-2. UI не делает network calls напрямую к Binance
Все пользовательские balance/portfolio surfaces должны идти через canonical backend/runtime path.

### IX-3. Balance display обязан быть snapshot-backed
Любой UI-facing balance badge / portfolio strip / summary
должен строиться из canonical system surfaces,
а не из локальной UI-магии.

## IX-A. Start Capital and Fee Asset

### IX-A-1. Базовая валюта первого real path
Для первой боевой линии MONTRIX базовой валютой капитала фиксируется:

- `USDT`

Это означает, что:
- стартовый капитал first real path измеряется в USDT
- первые sizing / allocation / readiness semantics строятся вокруг USDT truth
- operator-facing capital summaries по умолчанию должны быть ориентированы на USDT

### IX-A-2. Валюта комиссии первого real path
Для первой боевой линии MONTRIX валютой комиссии фиксируется:

- `BNB`

### IX-A-3. BNB является обязательным operational asset
BNB в first real path не является второстепенной деталью.
Недостаток BNB должен считаться operator-visible operational condition,
влияющей на readiness и fee continuity.

### IX-A-4. Малый стартовый капитал допустим как canonical first-release path
First real release допускает bounded autotrade на небольшом капитале,
если:
- соблюдены policy / risk / readiness gates
- sizing остаётся консервативным
- explain / diagnostics / journal path сохраняются
- operator видит реальную capital truth

---

## X. Rate limits и retry

### X-1. Binance-first путь обязан быть rate-limit-aware
Execution и monitoring path должны учитывать, что exchange API не бесконечен.

### X-2. Retry не может превращаться в скрытую неконтролируемую автоматику
Повторные попытки:
- должны быть ограничены
- должны быть explainable
- не должны порождать hidden execution semantics

### X-3. Rate-limit pressure — это diagnostics surface
Если система упирается в rate limits,
это должно быть visible operator-facing condition.

---

## XI. Binance-specific логика должна быть локализована

### XI-1. Binance semantics не должны расползаться по всей системе
Binance-specific behavior должен жить:
- в integrations
- в exchange-facing runtime semantics
- в readiness / reconcile / diagnostics surfaces

### XI-2. Product semantics MONTRIX не должны становиться “один большой Binance adapter”
MONTRIX остаётся собственным продуктом с собственной моделью:
- operator
- intelligence
- trust
- replay
- explain
- risk
- portfolio

Binance-first определяет первый operational path, а не весь смысл проекта.

---

## XII. Что Binance-first запрещает на первом пути

Запрещено:

- размывать первый релиз на много бирж сразу
- строить multi-exchange abstraction ценой потери first real path quality
- игнорировать Binance execution constraints
- игнорировать exchange truth mismatches
- выдавать optimistic UI без reconcile/readiness truth
- прятать exchange blockers от оператора

---

## XIII. Что Binance-first требует на первом пути

Обязательно:

- Binance Spot-first execution semantics
- filter/precheck awareness
- BNB fee awareness
- readiness diagnostics
- exchange truth reconciliation
- operator-visible degraded states
- explainable exchange-side failures
- snapshot/status consistency with real exchange state

---

## XIV. Итог

Binance-first в MONTRIX означает:

- первый боевой путь делается под Binance
- первая реальная execution truth согласуется с Binance realities
- архитектура и UX не распыляются раньше времени
- first release строится не вокруг абстракции “когда-нибудь много бирж”,
  а вокруг одной честной и устойчивой exchange reality

Это правило существует для того,
чтобы MONTRIX как можно раньше стал реальным продуктом,
а не бесконечной многобиржевой заготовкой.