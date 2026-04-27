# SSOT — MONTRIX v0.4.23

Дата фиксации: 2026-04-25
Статус документа: канонический SSOT

---

## Статус

Архитектурное правило: SSOT фиксирует только **текущую активную стадию**,
текущие гарантии системы и ближайший следующий шаг.

Функциональность следующих стадий может упоминаться как контекст,
но не должна подменять собой `## Next`.

- Активная стадия: 🚧 `0.4.x — Intelligence & Signal Foundation`
- Предыдущая стадия: ✅ `0.3.x — Operator Cockpit Foundation`
- Статус проекта: operator cockpit foundation закрыт, активирован первый intelligence/signal stage; Signal Intake Contract v1, Signal Normalization & Freshness v1, Shared Signal Metrics Layer v1, Deterministic Opportunity Scoring v1, Opportunity Candidate Model v1, Signal Fate Model v1, Explanation Inputs Model v1, Intelligence Audit Trail v1 и Ranked Opportunity Read Model v1, Intelligence Diagnostics v1, Diagnostics UI Surface v1, Diagnostics UI Russian-first Validation v1, Journal Diagnostics Russian-first Follow-up v1 и Journal Runtime Events Russian-first Sweep v1 зафиксированы как read-only intelligence foundation; Shell Growth Governance v1 зафиксировал правило роста UI shell без преждевременного расширения top-level navigation
- Режим проекта: **PRODUCT-FIRST**
- Первая целевая биржа: **Binance**
- Основной язык backend/core: **Python**
- Основной язык UI: **TypeScript + React**
- Desktop shell: **Tauri**
- Пользовательский язык интерфейса: **русский**

---

## Гарантии этой версии

На текущей стадии гарантируется следующее:

- MONTRIX зафиксирован как **новый проект**, а не как продолжение старого дерева без переосмысления
- проект строится как **боевой продукт**, а не как учебный прототип
- первая целевая биржа зафиксирована как **Binance**
- приоритет проекта — **как можно более ранний выход в реальную автоматическую торговлю**
- пользовательский интерфейс и все screen-facing элементы по возможности делаются **на русском языке**
- для текущей operator cockpit-линии зафиксирован validation viewport baseline `1535 × 735` как canonical acceptance budget для screen-facing shell
- текущий canonical top-level shell остаётся ограничен 7 вкладками: `Кокпит`, `Рынок`, `Портфель`, `Стратегия`, `Объяснение`, `Журнал`, `Рынки`
- зрелая target-структура shell допускает 11 вкладок: `Кокпит`, `Рынок`, `Рынки`, `Портфель`, `Стратегия`, `Объяснение`, `Журнал`, `Ордера`, `Риск`, `Аналитика`, `Настройки`
- top-level shell раньше времени не расширяется: новые intelligence/read-model/audit/diagnostics surfaces сначала встраиваются в существующие экраны, второй уровень или fixed-height panels
- screen registry, block registry, truth layers, settings layer, layout engine и feature flags разрешены как foundation, но не являются поводом автоматически расширять sidebar
- external reference-pass расширен и закреплён как living market sanity-check: Binance official docs, MoonBot, MoonTrader, TradingView, 3Commas, ATAS, Bookmap, Quantower, Bitsgap, Cryptohopper, Coinrule, HaasOnline, Hummingbot, Freqtrade, GoodCrypto/goodcryptoX, Glassnode, CryptoQuant, Kaiko, Coin Metrics, Nansen, Coinglass, Altrady/Coinigy/TabTrader-style terminals
- для значимых патчей ответ обязан явно писать: что из reference-pass смотрели, что следует, что берём, что запрещено брать, почему безопасно для текущей версии MONTRIX
- future adaptive autonomy разрешена как зрелая цель продукта только в виде explicitly enabled bounded mode: default assistive mode требует confirm, full autonomy включается отдельно, autonomous strategies могут включаться из каталога после gates, менять параметры, перераспределять весь доступный капитал внутри autonomous pool при green gates, действовать без manual confirm, использовать Soft stop / Hard stop и auto-rollback к stable profile
- intelligence diagnostics теперь считается read-only health layer поверх ranked opportunity read model: section counts, visible/suppressed/blocked counts, top blockers/warnings, audit/explain totals и health_status без recommendation/action/submit authority
- diagnostics UI surface прошёл русский-first validation: screen-facing labels/status/helper text во вкладке `Объяснение` не должны показывать raw `GREEN`, `Audit / Explain`, `Priority / Review / Watch`, `Warning`, `backend-owned`, `recommendation`, `submit` или `UI command path` как операторский текст
- journal diagnostics event прошёл русский-first follow-up: screen-facing event title/status/detail должны показывать `Диагностика сигналов`, `НОРМА / ВНИМАНИЕ / БЛОК / НЕТ ДАННЫХ` и `всего / видимые / подавлены / блок`, а не mixed `Диагностика intelligence`, raw `GREEN` или `items / visible / suppressed / blocked`
- journal runtime events Russian-first sweep зафиксирован для всего screen-facing журнала: runtime/market/account/stream/operator event rows должны переводить titles/status/details/source labels на русский operator-facing слой, не меняя backend payload contract, runtime semantics или authority
- compact ranked explain surface теперь выводит read-only `ranked_opportunities` payload во вкладке `Объяснение` как `Очередь внимания` без новой top-level вкладки, page-growth, recommendation, action preview, scanner worker, UI command path, order submit или execution authority
- intelligence runtime surface boundary теперь отделяет backend-owned `ranked_opportunities` и `intelligence_diagnostics` сборку от общего `platform/runtime/service.py` через `platform/runtime/intelligence_surfaces.py`, не меняя runtime API payload shape, UI surface, scanner worker, recommendation, action preview, order submit, UI command path или execution authority
- time sync guard & repair assistant теперь surfaces `clock_offset_ms`, `max_allowed_offset_ms`, `absolute_offset_ms`, `repair_required`, `repair_command` и `repair_hint` для Binance read-only runtime, а `scripts/repair_time_sync_windows.ps1` даёт explicit operator/admin repair path без hidden OS mutation, UI command path, arming, REAL start, order submit или execution authority
- signal source readiness surface теперь surfaces `market_derived`, `strategy_derived`, `indicator_derived`, `operator_research` и `external_reference` как read-only readiness classes с aggregated status `ready / partial / degraded / blocked` без запуска scanner worker, signal ingestion runtime, recommendation, action preview, UI command path или execution authority
- market context layer теперь surfaces `regime`, `liquidity`, `volatility`, `spread`, `24h change` и `context_score` как read-only market context package для future signal sources без scanner worker, signal ingestion runtime, recommendation, action preview, UI command path или execution authority
- signal observation runtime skeleton теперь surfaces canonical observation classes как read-only `signal_observation_runtime` без scanner worker, signal ingestion runtime, recommendation, action preview, UI command path или execution authority
- external intelligence contour foundation теперь surfaces `external_intelligence_contour` как read-only future contour для wallet/profile/user-flow intelligence без final venue selection, execution intent, order submit или execution authority
- future venue registry foundation теперь surfaces `venue_registry` с `binance`, `bybit`, `okx`, `kraken`, `coinbase_advanced`, `hyperliquid` и research-only external venues как read-only foundation без multi-exchange execution authority
- канонический набор документов фиксируется как единственный источник нормативных правил
- архитектурная цель проекта зафиксирована как:
  - modular monolith
  - bounded contexts
  - platform layer
  - separate UI layer
- MONTRIX строится вокруг четырёх осей:
  - control
  - automation
  - intelligence
  - trust
- проект сохраняет fail-closed и explain-first направление
- первая стратегия bounded autotrading зафиксирована как `Rocket + 2 Anchors`
- стартовый real-money path ориентирован на bounded autotrade на небольшом капитале
- базовая валюта первого real path: `USDT`
- валюта комиссии первого real path: `BNB`
- в корне репозитория существует каноническая `runtime_data/` зона для snapshots / events / replays / logs / cache как operational artifact layer
- первый canonical execution gate path теперь существует как runtime-bearing foundation внутри backend-кода
- любое execution-facing действие в baseline path проходит через один явный порядок оценки:
  - policy gate
  - risk gate
  - readiness gate
- unknown / invalid / stale state блокирует execution fail-closed
- baseline risk foundation уже удерживает:
  - positive-quantity rule
  - max-position baseline limit
  - one-position-per-instrument ownership arbitration
- существует baseline risk reason registry с operator-visible blocker codes
- bootstrap больше не является пустым no-op и собирает минимальный application container
- CLI может прогнать канонический preview execution gate без hidden exchange submit
- canonical decision теперь возвращает typed why-not surface с primary blocker / secondary blockers / safe state / degraded state / readiness booleans
- canonical gate теперь дополнительно возвращает Binance-facing precheck truth с exchange capability profile / symbol support / stepSize-minQty-minNotional blocker semantics без direct submit
- readiness truth теперь дополнительно возвращает typed evidence package с checked-at / source / blocker codes / warning codes / remediation semantics
- ownership truth теперь дополнительно возвращает typed reservation state / owner / symbol / reservation_id / release-pending semantics
- execution intent truth теперь дополнительно возвращает typed lifecycle state / intent_id / reservation linkage / confirm-required / terminal semantics
- operator control truth теперь дополнительно возвращает typed armed / release-requested / manual-hold semantics
- controlled confirm skeleton truth теперь дополнительно возвращает typed stage / required / ready / submit-enabled semantics без exchange submit
- Binance connectivity truth теперь дополнительно возвращает typed configured / key-env / health / ping / account-read semantics
- disabled connectivity foundation теперь видна оператору как preview truth и не ломает generic execution gate по умолчанию
- явно включённый connectivity path по-прежнему fail-closed блокируется при отсутствии key-env / health / ping / account-read confirmation
- Binance read-only runtime foundation теперь умеет читать реальные market/account данные через backend path
- time sync with exchange теперь является обязательной частью signed account-read semantics
- UI больше не должен показывать фейковый баланс как нормальный режим
- полный spot symbol catalog теперь должен приходить с биржи как runtime truth
- BNB reserve status теперь является наблюдаемой runtime surface
- local `.env` activation path теперь является каноническим способом первого живого Binance read-only старта
- local `.env` loader не должен перетирать уже экспортированные environment variables
- backend runtime API теперь обязан отдавать operator-readable unavailable payload вместо немого fallback
- UI обязан показывать primary reason даже для degraded/unavailable runtime payload
- canonical live `markets[]` runtime projection теперь существует как отдельная operator-facing truth surface
- shell sidebar больше не должен совмещать navigation и длинный universe-list
- отдельная вкладка `Рынки` теперь является canonical market browser foundation:
  верхняя панель + мини-скринер + таблица + карточка выбранного инструмента
- вкладка `Рынки` теперь дополнительно поддерживает:
  - system presets (`Ликвидные`, `Узкий спред`, `Скальпинг`, `Watchlist`)
  - user saved filters c local persistence
  - mini-screener thresholds для объёма / spread / диапазона 24ч %
  - local watchlist mutation
  - local primary symbol selection
  - operator-facing integration со вкладкой `Рынок`
- canonical shell surface `operatorMarketState` теперь фиксирует:
  - `primarySymbol`
  - `selectedSymbol`
  - `watchSymbols`
  - `source`
- canonical operator market state v2 теперь требует,
  чтобы root shell был единственным владельцем operator market preferences,
  а workspace-страницы читали уже собранное canonical состояние
- локальная shell-синхронизация `watchSymbols / selectedSymbol / primarySymbol` не должна
  порождать бесконечный UI update loop или повторный `setState` без фактического изменения данных
- upper-fold shell и cockpit summary surfaces теперь обязаны сохранять стабильную геометрию
  при переключении между `unavailable / degraded / live` runtime состояниями
- screen-facing metric cards теперь обязаны предпочитать fixed min-height + nowrap/ellipsis,
  а не вертикальный reflow страницы при приходе real runtime truth
- shared workspace primitive layer теперь расширен за пределы одних metric cards:
  `Портфель`, `Стратегия`, `Объяснение` и `Журнал` должны сходиться к общим
  primitives для header block, bullet list, label/value row и reason/action signal box
- visual convergence non-market workspaces теперь должна идти через shared primitive layer,
  а не через дальнейшее размножение локальных inline-style реализаций
- вкладка `Рынки` теперь обязана сохранять один и тот же page-shell contract как в
  `unavailable/degraded`, так и в `live` состоянии: одинаковый header budget, одинаковый
  filter band и одинаковую трёхпанельную геометрию browser-layout
- non-market workspaces (`Портфель`, `Стратегия`, `Объяснение`, `Журнал`) теперь обязаны явно
  показывать единый operator context:
  - `Статус контура`
  - `Primary reason`
  - `Следующее действие`
- все 7 основных вкладок shell (`Кокпит`, `Рынок`, `Портфель`, `Стратегия`, `Объяснение`, `Журнал`, `Рынки`)
  теперь рассматриваются как один terminal-family UI,
  а не как набор экранов разной визуальной природы
- screen-facing shell обязан использовать единый visual-theme contract,
  а не ad hoc набор локальных цветов, фонов и шрифтов по компонентам
- canonical visual direction первой terminal-линии зафиксирован как:
  - dark neon terminal
  - русский operator-first shell
  - плотный cockpit/workspace rhythm
  - chart/table/detail composition
- top strip, sidebar, workspace headers, cards, tables, badges и action surfaces
  обязаны наследовать один общий theme/token layer
- визуальная унификация shell включает:
  - общий фон
  - общую типографику
  - общую систему border/radius/shadow
  - общую систему tone-colors (`good / warn / danger / neutral`)
  - единый ритм отступов и плотности
- viewport acceptance guard теперь дополнительно фиксируется как code-level shell contract:
  - явный viewport lock на root shell
  - явный main workspace overflow clamp
  - явный layout-owned budget для большой таблицы `Рынки`
- shared workspace header lift теперь дополнительно фиксирует общий compact header/summary rhythm
  для всех workspace-вкладок, чтобы visual acceptance не лечился локальной подгонкой одной вкладки
- даже если вкладки различаются по содержанию,
  page-shell и visual chrome должны читаться как части одного терминала
- вкладка `Рынки` не должна визуально выпадать в отдельный “другой продукт”:
  она обязана быть продолжением того же MONTRIX shell
- canonical theme foundation должен сначала появиться как отдельный frontend contract,
  после чего остальные workspace-экраны должны постепенно переводиться на него
- начиная с `v0.3.20-9`, visual normalization получает первый технический foundation-pass:
  - shared theme tokens для typography / spacing / density
  - shared primitive normalization layer
  - дальнейшие workspace patch'и должны сначала переиспользовать этот foundation,
    а не расширять inline-style drift
- direct exchange submit вне canonical path по-прежнему отсутствует
- UI по-прежнему не получает direct execution authority
- canonical runtime API теперь дополнительно может отдавать read-only
  `operator action flow preview` surface, которая связывает explain truth,
  request preview и manual confirm preview без assisted confirm/cancel authority
- shell теперь может показывать отдельный `Путь действия оператора`,
  который отвечает на вопросы:
  - где сейчас находится operator path
  - что разрешено дальше
  - что блокирует путь
  - какой следующий безопасный шаг допустим
- `operator action flow preview` не считается assisted trading flow
  и не переносит `0.5.x` semantics в `0.3.x`
- canonical runtime API теперь дополнительно может отдавать read-only
  `cockpit_projections` surface, в которой backend заранее собирает
  operator-facing summaries для:
  - `operator`
  - `portfolio`
  - `journal`
  - `market`
- `cockpit_projections` остаётся projection layer,
  а не новой business truth или hidden control surface
- главный cockpit screen теперь может читать готовые runtime summaries
  от backend-слоя вместо ad hoc склейки этих summaries в UI
- начиная с `v0.3.24`, cockpit screen должен использовать `cockpit_projections`
  как основной источник compact operator/runtime/portfolio summaries,
  а frontend fallback допустим только как visual safety net
- начиная с `v0.3.27`, runtime journal/events source должен приходить как backend-owned
  `journal_events` surface, а не как скрытая UI-derived demo-норма
- начиная с `v0.3.28`, Binance stream readiness должен приходить как backend-owned
  `stream_readiness` surface без открытия WebSocket runtime или execution authority
- начиная с `v0.3.29`, market data stream runtime skeleton должен приходить как backend-owned
  `market_stream_runtime` surface без открытия WebSocket connection или user data stream
- начиная с `v0.3.30`, market stream snapshot merge policy должен приходить как backend-owned
  `market_snapshot_merge` surface, где REST snapshot remains canonical до отдельного merge gate
- начиная с `v0.3.31`, market stream live transport plan должен приходить как backend-owned
  `market_stream_transport_plan` surface без открытия WebSocket connection или user data stream
- начиная с `v0.3.32`, market stream live runtime boundary должен приходить как backend-owned
  `market_stream_runtime_boundary` surface без запуска worker, WebSocket connection или execution authority
- начиная с `v0.3.33`, market stream snapshot candidate должен приходить как backend-owned
  `market_stream_snapshot_candidate` surface без перезаписи REST snapshot truth, worker или WebSocket connection
- начиная с `v0.3.34`, user data stream readiness должен приходить как backend-owned
  `user_data_stream_readiness` surface без WebSocket API session, subscriptionId, listenKey path или execution authority
- начиная с `v0.3.35`, user data stream runtime skeleton должен приходить как backend-owned
  `user_data_stream_runtime` surface без WebSocket API session, subscription request, subscriptionId или account/order/fill writes
- заимствование идей, паттернов и open-source кода разрешено только:
  - с учётом лицензий
  - без слепого копирования
  - без разрушения собственной архитектуры MONTRIX
- начиная с `v0.2.1` в каноне явно фиксируется reference-product intake policy
- начиная с `v0.2.1` future multi-exchange рассматривается как целевая эволюция продукта
  без отмены Binance-first первой real линии
- начиная с `v0.2.1` 0.2.x получает document-level foundation
  для exchange capability model и official exchange documentation set
- начиная с `v0.2.19` каждый содержательный патч планируется только после
  обязательного triple source-pass:
  - текущий архив / SSOT и канонические документы MONTRIX
  - релевантная официальная документация биржи по теме патча
  - внешние reference-проекты / терминалы / боты как источник идей и sanity-check
- начиная с `v0.2.19` exchange-doc layer и external reference-layer
  должны использоваться системно,
  а не эпизодически,
  когда патч затрагивает execution, биржевую семантику, operator workflow,
  terminal UX, protection, explainability или bounded autotrade
- начиная с `v0.2.19` перед содержательным патчем в ответе обязателен
  явный блок:
  - `Источники, определяющие решение`
  - `Что из них следует`
- начиная с `v0.2.19` в конце ответа на содержательный патч обязателен
  блок:
  - `Source coverage`
  - `Тесты прогона`
- канонически зафиксированы три режима риска:
  - `minimal_risk`
  - `moderate_risk`
  - `risky`
- reference-product и strategy-pattern intake должен классифицироваться по risk-tier suitability
- в рамках `v0.2.1` дополнительно допускается expanded research layer,
  который не входит в канон,
  но используется для дозакрытия weakly covered classes

---

## Назначение SSOT v0.4.23

Эта версия фиксирует **Signal Observation Runtime Skeleton v1**
в рамках стадии `0.4.x — Intelligence & Signal Foundation`.
Внутренний маркер этого шага: `signal observation runtime skeleton v1`.

Этот шаг добавляет backend-owned `signal_observation_runtime`,
`external_intelligence_contour` и `venue_registry` runtime payloads
поверх уже существующей intelligence runtime boundary.

Surfaces показывают compact read-only foundation для future signal/runtime growth:

- `signal_observation_runtime`
- `external_intelligence_contour`
- `venue_registry`

Патч не меняет current trading authority, top-level shell или Binance submit path.
Он не запускает scanner worker, не создаёт live ingestion runtime,
не создаёт recommendation, action preview, order submit, execution authority, UI command path
или automatic REAL start.

Предыдущий **Signal Source Readiness Surface v1**
остаётся зафиксированным в `v0.4.21`.
Внутренний маркер того шага: `signal source readiness surface v1`.

Предыдущий **Journal Diagnostics Russian-first Follow-up v1**
остаётся зафиксированным в `v0.4.16` как screen-facing follow-up к Diagnostics UI Russian-first Validation v1.
Внутренний маркер того шага: `journal diagnostics russian-first follow-up v1`.

Предыдущий **Diagnostics UI Russian-first Validation v1**
остаётся зафиксированным в `v0.4.15` как screen-facing polish/validation patch для Diagnostics UI Surface v1.
Внутренний маркер того шага: `diagnostics ui russian-first validation v1`.

Предыдущий **Diagnostics UI Surface v1**
остаётся зафиксированным в `v0.4.14` как первый screen-facing read-only surface для intelligence diagnostics.
Внутренний маркер того шага: `diagnostics ui surface v1`.

Предыдущий **Intelligence Diagnostics v1**
остаётся зафиксированным в `v0.4.13` как read-only diagnostic summary layer поверх ranked opportunity read model и audit evidence.
Внутренний маркер того шага: `intelligence diagnostics v1`.

Предыдущий **Adaptive Autonomy Future Contract v1**
остаётся зафиксированным в `v0.4.12` как docs/governance patch для зрелой product target-модели MONTRIX.
Внутренний маркер того шага: `adaptive autonomy future contract v1`.

Предыдущий **External Reference Currency Governance v1**
остаётся зафиксированным в `v0.4.11` как docs/governance patch.
Внутренний маркер того шага: `external reference currency governance v1`.

Предыдущий **Shell Growth Governance v1**
остаётся зафиксированным в `v0.4.10` как cross-cutting UI/shell governance patch.
Внутренний маркер того шага: `shell growth governance v1`.

Предыдущий **Ranked Opportunity Read Model v1**
остаётся зафиксированным в `v0.4.9` как первый read-only ranked opportunity surface layer поверх candidate/fate/explanation/audit foundation.
Внутренний маркер того шага: `ranked opportunity read model v1`.

Предыдущий **Intelligence Audit Trail v1**
остаётся зафиксированным в `v0.4.8` как первый read-only audit trail layer поверх signal fate trace и explanation inputs.
Внутренний маркер того шага: `intelligence audit trail v1`.

Предыдущий **Explanation Inputs Model v1**
остаётся зафиксированным в `v0.4.7` как первый read-only explanation-input layer поверх signal fate trace.
Внутренний маркер того шага: `explanation inputs model v1`.

Предыдущий **Signal Fate Model v1**
остаётся зафиксированным в `v0.4.6` как первый read-only trace layer, связывающий observed → normalized → metrics_ready → scored → candidate.
Внутренний маркер того шага: `signal fate model v1`.

Предыдущий **Opportunity Candidate Model v1**
остаётся зафиксированным в `v0.4.5` как первый отдельный read-only candidate layer поверх deterministic score/rank-bucket.
Внутренний маркер того шага: `opportunity candidate model v1`.

Предыдущий **Deterministic Opportunity Scoring v1**
остаётся зафиксированным в `v0.4.4` как первый deterministic no-ML scoring/rank-bucket слой поверх shared signal metrics.
Внутренний маркер того шага: `deterministic opportunity scoring v1`.

Предыдущий **Shared Signal Metrics Layer v1**
остаётся зафиксированным в `v0.4.3` как первый общий read-only metrics layer поверх нормализованных signal observations.
Внутренний маркер того шага: `shared signal metrics layer v1`.

Предыдущий **Signal Normalization & Freshness v1**
остаётся зафиксированным в `v0.4.2` как явный слой нормализации и проверки свежести поверх первого typed read-only signal intake contract.
Внутренний маркер того шага: `signal normalization freshness v1`.

Предыдущий **Signal Intake Contract v1**
остаётся зафиксированным в `v0.4.1` как первый typed read-only contract стадии `0.4.x — Intelligence & Signal Foundation`.
Внутренний маркер того шага: `signal intake contract v1`.

Предыдущий переход **Stage Transition to Intelligence & Signal Foundation v1**
остаётся зафиксированным в `v0.4.0` как честный переход из `0.3.x — Operator Cockpit Foundation`
в `0.4.x — Intelligence & Signal Foundation`.
Внутренний маркер того шага: `stage transition to intelligence signal foundation v1`.

Эта версия не открывает assisted confirm/cancel path, live signal scanner, ML layer, WebSocket worker
и execution authority. Она развивает первый входной contract `0.4.x`:
- `0.3.x` считается закрытой после operator cockpit, market stream readiness и user data stream runtime skeleton acceptance,
- public market stream и user data stream surfaces из `0.3.x` остаются read-only runtime inputs/candidates,
- intelligence/signal layer начинается с typed signal observations, source/freshness/risk-tier/explain inputs и explicit no-authority result,
- signal normalization приводит source/symbol/venue/timeframe/token fields к canonical форме до scoring/recommendation layers,
- signal freshness явно различает `fresh / stale / invalid`, считает lag_seconds и допускает только bounded clock-skew warning без принятия future observations,
- shared signal metrics layer выводит liquidity / volatility / momentum / spread / freshness / confidence / risk_penalty / market_context как explanation-ready evidence до scoring/ranking,
- deterministic opportunity scoring выводит score / rank_bucket / contributions как read-only guidance без recommendation, order submit или UI command path,
- opportunity candidate model превращает score/rank_bucket в visible/suppressed/blocked read-only candidate record без recommendation, action preview, order submit или UI command path,
- signal fate model связывает observed / normalized / metrics_ready / scored / candidate stages в единый read-only trace без recommendation, action preview, order submit или UI command path,
- explanation inputs model собирает explain-ready facts / primary_reason_code / blockers / warnings из fate trace без recommendation, action preview, order submit или UI command path,
- intelligence audit trail собирает audit records / input_summary / output_summary / authority_boundary из fate trace и explanation inputs без recommendation, action preview, order submit или UI command path,
- ranked opportunity read model сортирует visible / suppressed / blocked candidate evidence в read-only operator guidance без recommendation, action preview, order submit или UI command path,
- signal intake может вернуть `accepted / degraded / rejected` fate, но не может создать execution intent, order submit, strategy auto-enable или UI command path,
- intelligence не может bypass policy / risk / readiness / ownership / manual confirm gates,
- первые `0.4.x` patches должны быть deterministic, observable и replay/explain-friendly до любых ML/auto-trading расширений,
- recommendation остаётся context enrichment, а не приказом на сделку.

Эта версия закрепляет:

- сохранение активной стадии `0.4.x — Intelligence & Signal Foundation`
- правило, что все 7 вкладок shell:
  - `Кокпит`
  - `Рынок`
  - `Портфель`
  - `Стратегия`
  - `Объяснение`
  - `Журнал`
  - `Рынки`
  обязаны читаться как один terminal-grade продукт
- правило, что визуальное направление MONTRIX на этой линии — **dark neon terminal**,
  а не нейтральный generic dashboard
- подробную фиксацию visual canon:
  - палитры
  - фоновых слоёв
  - панелификации
  - типографики
  - таблиц
  - графиков
  - brand integration
  - semantic color system
- правило, что layout-convergence и theme-convergence должны идти от общего contract/token слоя,
  а не от разрозненных локальных inline-styles
- правило, что visual canon обязан существовать и в коде как explicit visual-system contract:
  - palette tokens
  - surface tokens
  - semantic status tones
  - typography contract
  - glow / border / shadow contract
  - table / card / chart / signal grammar
- правило, что вкладка `Рынки` остаётся частью того же shell-family,
  даже если у неё свой browser-specific content model
- правило, что MONTRIX может и должен вдохновляться terminal-grade dark neon референсами,
  но не имеет права копировать чужой бренд, authority model или runtime semantics 1:1
- правило, что shell-рефактор должен идти поэтапно:
  1. канон и theme contract
  2. shell chrome foundation
  3. workspace convergence pass
  4. final visual polish
- первый workspace convergence pass включал shared visual primitive
  для workspace metric cards вместо повторяющихся локальных ad hoc реализаций
- второй workspace convergence pass теперь расширяет shared primitive layer
  на `workspace header`, `bullet list`, `label/value row` и `reason/action signal box`
- `Портфель`, `Стратегия`, `Объяснение`, `Журнал`
  теперь должны использовать не только общий token/theme слой,
  но и общие visual primitives для повторяющихся screen-facing блоков
- следующие shell-экраны (`Кокпит`, `Рынок`, затем `Рынки`)
  должны продолжить rollout этого primitive-layer без разрушения их специфической композиции
- `Кокпит` теперь дополнительно должен использовать общий page-shell rhythm:
  - unified header summary columns
  - unified dual-section grid
  - shared note family вместо локального поясняющего style drift
- `Рынок` теперь должен использовать shared workspace primitives
  для header block, market summary cards и screen note block,
  а не держать отдельный ad hoc visual language
- `Портфель` теперь дополнительно должен использовать тот же page-shell rhythm,
  что и `Кокпит`, включая unified summary band, consistent section padding и
  shared note/signal family для operator context
- `Рынки` теперь должны использовать shared workspace primitives
  для browser header, screener summary, selected instrument detail и source/action signal blocks
  при сохранении table/browser-specific layout
- правило, что read-only / explain-first / real-data-first дисциплина остаётся неизменной

---

## Product Formula

**MONTRIX — это русскоязычный Binance-first боевой интеллектуальный торговый терминал,  
который как можно раньше выходит в реальную автоматическую торговлю  
и строится вокруг связки control + automation + intelligence + trust.**

Ключевая operational-формула:

> **MONTRIX должен думать, исполнять, объяснять и защищать.**

---

## Canonical Documents

Канонический набор документов на этой стадии:

- **13 документов всего**
- **1 документ в корне проекта**
- **12 документов в каталоге `docs/`**

1. `README.md`
2. `docs/SSOT.md`
3. `docs/PRODUCT_VISION.md`
4. `docs/INVARIANTS.md`
5. `docs/GOVERNANCE.md`
6. `docs/ARCHITECTURE.md`
7. `docs/PRODUCT_ROADMAP.md`
8. `docs/BINANCE_FIRST.md`
9. `docs/REAL_EXECUTION.md`
10. `docs/INTELLIGENCE_FRAMEWORK.md`
11. `docs/UI_CONTRACT.md`
12. `docs/OBSERVABILITY_AND_DIAGNOSTICS.md`
13. `docs/STRATEGY_CATALOG.md`

---

## 0.2.x Closure Verdict

**Вердикт:** стадия `0.2.x — Execution & Risk Foundation` считается закрытой в `v0.2.18`.

### Что считается закрытым внутри `0.2.x`

- canonical execution gate path существует и остаётся единственным execution-facing входом
- execution deny-path остаётся fail-closed для unknown / invalid / stale state
- policy / risk / readiness truth собраны и не обходятся альтернативным path
- ownership / reservation truth собрана
- execution intent lifecycle truth собрана
- operator arming / release truth собрана
- Binance filter / precheck / capability / symbol-rule foundation собрана
- Binance connectivity truth собрана
- Binance real read-only runtime truth собрана
- typed time-sync truth собрана
- typed BNB reserve status truth собрана
- local `.env` activation path работает как первый канонический runtime-start path
- runtime API умеет отдавать operator-readable unavailable payload
- UI умеет читать degraded/unavailable runtime payload и показывать primary reason
- baseline execution gate уже пригоден как foundation для следующего operator/UI/worker слоя
- controlled confirm skeleton truth собрана без включения exchange submit
- shell/operator layer перестал быть blocker-gap для закрытия execution/risk foundation

### Что формально перенесено дальше

Следующие пункты **не считаются незакрытым долгом `0.2.x`** и формально переносятся:

- explicit operator request surfaces → в `0.3.x — Operator Cockpit Foundation`
- manual confirm presentation surface поверх controlled-confirm truth → в `0.3.x — Operator Cockpit Foundation`
- operator request → review → confirm / cancel flow → в `0.5.x — Assisted Trading`
- первый bounded Binance execution submit / real-money execution path → в `0.6.x+`
- любые execution patches поверх reserve truth (`auto-BNB-rebuy`, assisted/real submit path) → только отдельными стадиями после `0.2.x`

---

## 0.3.x Closure Verdict

**Вердикт:** стадия `0.3.x — Operator Cockpit Foundation` считается закрытой в `v0.3.35`.

### Что считается закрытым внутри `0.3.x`

- operator cockpit entry screen существует как единая read-only точка чтения состояния
- manual confirm presentation surface существует поверх controlled-confirm truth без exchange submit
- operator request surface и operator action flow preview отделены от execution authority
- cockpit/runtime/portfolio/market summaries приходят через backend-owned projections, а не через UI-owned business truth
- journal/events source читает backend-owned runtime events, включая stream-readiness/runtime skeleton evidence
- market stream readiness, transport plan, runtime boundary и snapshot candidate зафиксированы как read-only surfaces
- user data stream readiness и runtime skeleton зафиксированы как signed/account-sensitive read-only surfaces
- все 7 основных вкладок shell сведены к одному terminal-family visual contract
- visual normalization contract для текущей terminal-line считается кодово закрытым на уровне foundation/tests
- screen-facing вкладки используют единый visual contract
- единый typography rhythm
- единые card / row / signal / note / table families
- shared theme tokens для typography / spacing / density
- русский-first screen-facing language, validation viewport baseline `1535 × 735`, локальные scroll-зоны и запрет page-scroll drift подтверждены как acceptance discipline
- viewport acceptance guard `1535 × 735` теперь тоже должен удерживаться как code-level layout/shell contract

### Что формально переносится дальше

Следующие пункты **не считаются незакрытым долгом `0.3.x`** и формально переносятся:

- live WebSocket worker lifecycle / reconnect supervisor → в последующие runtime patches после отдельного merge gate
- live user-data subscription и account/order/fill merge → в отдельные signed-runtime patches после readiness gates
- signal ingestion, normalization, scoring и recommendation contracts → в `0.4.x — Intelligence & Signal Foundation`
- assisted confirm/cancel flow → в `0.5.x — Assisted Trading`
- первый bounded Binance execution submit / real-money execution path → в `0.6.x+`

---

## Next

**Стадия:** 🚧 `0.4.x — Intelligence & Signal Foundation`

### Цель
Построить первый intelligence/signal foundation как наблюдаемый bounded context,
который усиливает понимание рынка и explain, но не становится hidden execution engine.

### Фокус стадии 
Только то, что должно открыть `0.4.x` без authority drift:

- typed signal intake contract для market-derived и strategy-derived observations — ✅ закрыто в `v0.4.1` как Signal Intake Contract v1
- signal normalization и source/freshness semantics — ✅ закрыто в `v0.4.2` как Signal Normalization & Freshness v1
- canonical signal scope normalization для source / symbol / venue / timeframe / direction / risk-tier — ✅ закрыто в `v0.4.2` как часть Signal Normalization & Freshness v1
- shared metrics layer для liquidity / volatility / momentum / spread / market context — ✅ закрыто в `v0.4.3` как Shared Signal Metrics Layer v1
- opportunity candidate model без execution authority — ✅ закрыто в `v0.4.5` как Opportunity Candidate Model v1
- deterministic scoring/ranking foundation до любых ML-слоёв — ✅ закрыто в `v0.4.4` как Deterministic Opportunity Scoring v1
- explanation inputs для рекомендаций: почему сигнал появился, из каких фактов он собран и почему может быть заблокирован — ✅ закрыто в `v0.4.7` как Explanation Inputs Model v1
- signal fate model: observed → normalized → metrics_ready → scored → candidate_visible/candidate_suppressed/candidate_blocked — ✅ закрыто в `v0.4.6` как Signal Fate Model v1
- ranked opportunity surfaces как read-only operator guidance — ✅ закрыто в `v0.4.9` как Ranked Opportunity Read Model v1
- intelligence diagnostics и audit trail без скрытого auto-enable стратегий — ✅ audit trail закрыт в `v0.4.8` как Intelligence Audit Trail v1

### Definition of Done для стадии `0.4.x`
Стадия считается завершённой, если:

- signals и recommendations имеют typed source / freshness / confidence / risk-tier / explanation inputs
- intelligence enriches decisioning, но не bypass policy / risk / readiness / ownership / confirm gates
- recommendation не является приказом и не создаёт direct exchange submit path
- operator может увидеть, откуда взялся opportunity context и почему он пригоден или заблокирован
- signal fate и scoring decisions наблюдаемы в journal/explain surfaces
- первые signal contracts пригодны для replay/audit и будущего bounded autotrade path

### Ближайший следующий шаг
`v0.4.24 — Single-Symbol Live Observation Feed v1

---

## История версий (компактно)

### v0.4.x — Intelligence & Signal Foundation
- `v0.4.23` — выполнен Strategy Catalog Canonical Integration v1 (`strategy catalog canonical integration v1`): `STRATEGY_CATALOG.md` добавлен как 13-й канонический документ; зафиксированы 10 стратегий с детерминированными контрактами, state machines, risk limits и observability без изменения execution authority. Обновлены `README.md`, `SSOT.md`, `ARCHITECTURE.md`, `PRODUCT_ROADMAP.md`, `GOVERNANCE.md`, `REAL_EXECUTION.md` для синхронизации с каталогом.
- `v0.4.23` — выполнен Signal Observation Runtime Skeleton v1 + External Intelligence Contour Foundation v1 + Future Venue Registry Foundation v1 (`signal observation runtime skeleton v1`, `external intelligence contour foundation v1`, `future venue registry foundation v1`): intelligence runtime boundary теперь additionally surfaces backend-owned `signal_observation_runtime`, `external_intelligence_contour` и `venue_registry` как read-only foundation layers для future signal/runtime growth без scanner worker, live ingestion runtime, recommendation, action preview, UI command path, order submit или execution authority; Binance остаётся единственным operational execution venue, а остальные venue остаются foundation/readiness truth.
- `v0.4.22` — выполнен Market Context Layer v1 (`market context layer v1`): intelligence runtime boundary теперь additionally surfaces backend-owned `market_context`, который показывает `regime`, `liquidity`, `volatility`, `spread`, `24h change` и `context_score` как read-only market context package для future signal sources без запуска scanner worker, signal ingestion runtime, recommendation, action preview, UI command path, order submit или execution authority.
- `v0.4.21` — выполнен Signal Source Readiness Surface v1 (`signal source readiness surface v1`): intelligence runtime boundary теперь additionally surfaces backend-owned `signal_source_readiness`, который показывает `market_derived`, `strategy_derived`, `indicator_derived`, `operator_research` и `external_reference` как read-only readiness classes с aggregated status `ready / partial / degraded / blocked` без запуска scanner worker, signal ingestion runtime, recommendation, action preview, UI command path, order submit или execution authority.
- `v0.4.20` — выполнен Time Sync Guard & Repair Assistant v1 (`time sync guard repair assistant v1`): Binance read-only runtime теперь surfaces offset/threshold/repair metadata, UI/runtime summaries показывают repair hint, а `scripts/repair_time_sync_windows.ps1` даёт explicit Windows admin repair path без hidden OS mutation, UI command path, arming, REAL start, order submit или execution authority.
- `v0.4.19` — выполнен Intelligence Runtime Surface Boundary v1 (`intelligence runtime surface boundary v1`): `platform/runtime/intelligence_surfaces.py` теперь собирает backend-owned `ranked_opportunities` и `intelligence_diagnostics`, а `platform/runtime/service.py` подключает их через `payload.update(build_intelligence_runtime_surfaces(payload))` без изменения runtime API payload shape, UI layout, scanner worker, signal ingestion runtime, recommendation, action preview, UI command path, order submit или execution authority.
- `v0.4.18` — выполнен Canonical Markdown Integrity Fix v1 + Ranked Surface Decision / Compact UI Follow-up v1 (`canonical markdown integrity fix v1`, `compact ranked explain surface v1`): `docs/INTELLIGENCE_FRAMEWORK.md` закрывает markdown code fence, canonical docs получают balanced-fence test, а вкладка `Объяснение` получает compact read-only `Очередь внимания` из backend-owned `ranked_opportunities` payload без новой top-level вкладки, page-growth, recommendation, action preview, scanner worker, UI command path, order submit или execution authority.
- `v0.4.17` — выполнен Journal Runtime Events Russian-first Sweep v1 (`journal runtime events russian-first sweep v1`): весь screen-facing журнал runtime/market/account/stream/operator events теперь переводит raw titles/status/details/source labels на русский operator-facing слой без изменения backend payload contract, runtime semantics, scanner worker, stream lifecycle, account/order/fill truth, recommendation, action preview, UI command path, order submit или execution authority.
- `v0.4.16` — выполнен Journal Diagnostics Russian-first Follow-up v1 (`journal diagnostics russian-first follow-up v1`): runtime event диагностики в `Журнале` теперь показывает `Диагностика сигналов`, `НОРМА / ВНИМАНИЕ / БЛОК / НЕТ ДАННЫХ`, русские counters `всего / видимые / подавлены / блок` и label `источник` вместо mixed `Диагностика intelligence`, raw `GREEN` и `items / visible / suppressed / blocked`, без новой UI surface, page-growth, recommendation, action preview, scanner worker, UI command path, order submit или execution authority.
- `v0.4.15` — выполнен Diagnostics UI Russian-first Validation v1 (`diagnostics ui russian-first validation v1`): screen-facing diagnostics panel во вкладке `Объяснение` теперь показывает русский operator-facing статус/labels/helper text (`НОРМА`, `Аудит / Объяснение`, `Приоритет / Обзор / Наблюдение`, `Предупреждение`, `Нет блокеров / предупреждений`) без новой top-level вкладки, page-growth, recommendation, action preview, scanner worker, UI command path, order submit или execution authority.
- `v0.4.14` — выполнен Diagnostics UI Surface v1 (`diagnostics ui surface v1`): вкладка `Объяснение` теперь показывает compact read-only intelligence diagnostics panel из backend-owned `intelligence_diagnostics` payload внутри fixed-height/scroll-contained surface без новой top-level вкладки, page-growth, recommendation, action preview, scanner worker, UI command path, order submit или execution authority.
- `v0.4.13` — выполнен Intelligence Diagnostics v1 (`intelligence diagnostics v1`): `modules/intelligence/explanation` теперь собирает read-only diagnostics из ranked opportunity read model, включая health_status `green / yellow / red`, section counts, visible/suppressed/blocked counts, audit/explanation totals и top blockers/warnings без recommendation, action preview, scanner worker, UI command path, order submit или execution authority.
- `v0.4.12` — выполнен Adaptive Autonomy Future Contract v1 (`adaptive autonomy future contract v1`): канон теперь уточняет, что скрытая автономность запрещена, но зрелая явно включённая bounded adaptive autonomy разрешена как future target с assistive default mode, separate full autonomy enablement, autonomous catalog strategy activation after gates, autonomous parameter mutation, capital reallocation inside autonomous pool, no manual confirm under green gates, Soft stop, Hard stop и stable-profile auto-rollback.
- `v0.4.11` — выполнен External Reference Currency Governance v1 (`external reference currency governance v1`): канон теперь фиксирует расширенный external reference universe как living market sanity-check для значимых патчей и требует явно указывать, что смотрели, что следует, что берём, что запрещено переносить и почему безопасно для текущей версии MONTRIX.
- `v0.4.10` — выполнен Shell Growth Governance v1 (`shell growth governance v1`): канон теперь фиксирует текущий 7-вкладочный shell, зрелую 11-вкладочную target-структуру, второй уровень, внутренние подпространства, registry/settings/layout/feature-flag foundation и правило, что новые intelligence/read-model/audit/diagnostics surfaces не расширяют top-level navigation автоматически и должны укладываться в существующий viewport budget без UI command path.
- `v0.4.9` — выполнен Ranked Opportunity Read Model v1 (`ranked opportunity read model v1`): `modules/intelligence/explanation` теперь собирает read-only ranked opportunity items из candidate/fate/explanation/audit evidence, разделяя priority/review/watch/suppressed/blocked sections без recommendation, action preview, scanner worker, UI command path, order submit или execution authority.
- `v0.4.8` — выполнен Intelligence Audit Trail v1 (`intelligence audit trail v1`): `modules/intelligence/explanation` теперь собирает read-only audit records из signal fate trace и explanation inputs, включая fate_trace, explanation_inputs и authority_boundary records с input_summary/output_summary/primary_reason_code без recommendation, action preview, scanner worker, UI command path, order submit или execution authority.
- `v0.4.7` — выполнен Explanation Inputs Model v1 (`explanation inputs model v1`): `modules/intelligence/explanation` теперь собирает read-only explanation-input facts из signal fate trace, включая identity, final_state, stage, score, candidate, blocker и warning facts с `primary_reason_code` без recommendation, action preview, scanner worker, UI command path, order submit или execution authority.
- `v0.4.6` — выполнен Signal Fate Model v1 (`signal fate model v1`): `modules/intelligence/explanation` теперь связывает read-only pipeline observed → normalized → metrics_ready → scored → candidate в единый fate trace с final_state `candidate_visible / candidate_suppressed / candidate_blocked / signal_rejected / incomplete` без recommendation, action preview, scanner worker, UI command path, order submit или execution authority.
- `v0.4.5` — выполнен Opportunity Candidate Model v1 (`opportunity candidate model v1`): `modules/intelligence/scoring` теперь создаёт read-only visible/suppressed/blocked opportunity candidate result из deterministic score/rank bucket без recommendation, action preview, scanner worker, UI command path, order submit или execution authority.
- `v0.4.4` — выполнен Deterministic Opportunity Scoring v1 (`deterministic opportunity scoring v1`): `modules/intelligence/scoring` теперь выводит read-only deterministic `score`, `rank_bucket` и metric contributions из shared metrics без ML, recommendation, opportunity candidate, scanner worker, UI command path или execution authority.
- `v0.4.3` — выполнен Shared Signal Metrics Layer v1 (`shared signal metrics layer v1`): `modules/intelligence` теперь выводит read-only metric vector из accepted normalized signals: liquidity, volatility, momentum, spread, freshness, confidence, risk_penalty и market_context как explanation-ready evidence без score/rank, ML, scanner worker, UI command path или execution authority.
- `v0.4.2` — выполнен Signal Normalization & Freshness v1 (`signal normalization freshness v1`): `modules/signals` теперь явно нормализует source/symbol/venue/timeframe/tokens, возвращает normalization evidence, считает `lag_seconds`, различает `fresh / stale / invalid`, допускает bounded clock-skew warning и блокирует future/invalid observations без scanner worker, ML, UI command path или execution authority.
- `v0.4.1` — выполнен Signal Intake Contract v1 (`signal intake contract v1`): `modules/signals` теперь содержит typed read-only signal observation contract, deterministic intake result `accepted / degraded / rejected`, source/freshness/risk-tier/explain inputs и explicit `authority = none` / `execution_authority = none` semantics без scanner worker, ML, UI command path, strategy auto-enable, order submit или execution intent creation.
- `v0.4.0` — выполнен Stage Transition to Intelligence & Signal Foundation v1 (`stage transition to intelligence signal foundation v1`): `SSOT` формально закрывает `0.3.x`, активирует `0.4.x`, фиксирует 0.3 cockpit/stream-readiness/user-data skeleton guarantees как завершённые и открывает следующий этап для typed signal intake, normalization, scoring, explanation inputs и signal fate без hidden execution authority.

### v0.3.x — Operator Cockpit Foundation
- `v0.3.35` — выполнен User Data Stream Runtime Skeleton v1 (`user data stream runtime skeleton v1`): platform-owned runtime assembly теперь отдаёт read-only `user_data_stream_runtime`, который фиксирует WebSocket API endpoint, worker owner, session/auth/subscription sequence, subscription limits, stop conditions и запрет session/subscription/account-order-fills writes/execution authority до отдельного live worker и merge gates.
- `v0.3.34` — выполнен User Data Stream Readiness v1 (`user data stream readiness v1`): platform-owned runtime assembly теперь отдаёт read-only `user_data_stream_readiness`, который фиксирует WebSocket API подписку как signed/account-sensitive readiness layer с API-key/signature requirements, subscriptionId semantics, accepted account/order events и запретом listenKey path / subscription / account-order-fills writes / execution authority.
- `v0.3.33` — выполнен Market Stream Snapshot Candidate v1 (`market stream snapshot candidate v1`): platform-owned runtime assembly теперь отдаёт read-only `market_stream_snapshot_candidate`, который фиксирует accepted public market stream events, event-time/receive-time policy, freshness gates и запрет candidate writes / REST overwrite / merge без запуска worker, WebSocket connection, user data stream или execution authority.
- `v0.3.32` — выполнен Market Stream Live Runtime Boundary v1 (`market stream live runtime boundary v1`): platform-owned runtime assembly теперь отдаёт read-only `market_stream_runtime_boundary`, который отделяет будущий worker/process lifecycle от API route и фиксирует worker states, transitions, authority boundary, input/output contract и stop conditions без запуска worker, WebSocket connection, user data stream или execution authority.
- `v0.3.31` — выполнен Market Stream Live Transport Plan v1 (`market stream live transport plan v1`): platform-owned runtime assembly теперь отдаёт read-only `market_stream_transport_plan` с endpoint, planned streams, ping/pong policy, message budget, reconnect/backoff, stale/lag thresholds и operator-visible failure semantics без открытия WebSocket connection, user data stream или execution authority.
- `v0.3.30` — выполнен Market Stream Snapshot Merge v1 (`market stream snapshot merge v1`): platform-owned runtime assembly теперь отдаёт read-only `market_snapshot_merge` policy, где `rest_snapshot` остаётся единственным canonical market source, а `market_stream_runtime` считается только candidate source будущего public stream merge без WebSocket runtime, user data stream или execution authority.
- `v0.3.29` — выполнен Market Data Stream Runtime Skeleton v1 (`market data stream runtime skeleton v1`): platform-owned runtime assembly теперь отдаёт read-only `market_stream_runtime` skeleton для будущего Binance public market WebSocket слоя с planned `bookTicker / trade / kline_1m` streams, official-limit context и journal evidence без открытия WebSocket connection, user data stream или execution authority.
- `v0.3.28` — выполнен Binance Stream Readiness Foundation v1 (`binance stream readiness foundation v1`): platform-owned runtime assembly теперь отдаёт read-only `stream_readiness` для будущих Binance market/user streams с official-limit context, lag/reconnect placeholders и operator-facing status без открытия WebSocket runtime, deprecated listenKey path или execution authority.
- `v0.3.27` — выполнен Runtime Journal / Events Honest Source v1: platform-owned runtime assembly теперь отдаёт read-only `journal_events` поверх runtime truth, а `Журнал` и `События стратегии` читают эти события как honest runtime source без превращения их в ledger/replay/trade-history и без изменения execution authority.
- `v0.3.26` — выполнен Platform Runtime Projection Assembly v1 (`runtime assembly decomposition v1`): `apps/api/main.py` разгружен до HTTP boundary, а read-only runtime assembly (`manual_confirm`, `operator_request`, `operator_action_flow`, `cockpit_projections`, unavailable payload) перенесён в platform-owned read model layer `platform/runtime/service.py` без изменения runtime API shape и execution authority.
- `v0.3.25` — выполнен Shared Workspace Header Lift v1 (`shared workspace header lift v1`): общий header/summary rhythm всех workspace-вкладок уплотнён через shared primitives (`WorkspaceHeaderBlock`, `WorkspaceMetricCard`, `WorkspaceBulletList`, `WorkspaceValueRow`) и code-level marker `shared_workspace_header_lift_v1`, чтобы visual acceptance baseline `1535 × 735` не лечился локальной подгонкой одного `Кокпита` без изменения runtime semantics.
- `v0.3.24` — выполнен Cockpit Runtime Projections v2: backend runtime API теперь собирает более operator-readable `cockpit_projections`, а `Кокпит` заметно прямее читает operator/runtime/portfolio summaries из backend-owned projection layer вместо повторной ad hoc склейки тех же фактов из `strategyWorkspace` и `systemStatusRail` без изменения runtime semantics.
- `v0.3.23` — выполнен Canonical Operator Market State v2: root shell теперь собирает единое canonical operator market state поверх runtime default и local operator preferences, `buildShellViewModel()` больше не переписывает `operatorMarketState`, а `MarketsWorkspace` перестаёт владеть дублирующими local copies `watchlist / primary / selected`, оставаясь потребителем canonical shell state без изменения runtime semantics.
- `v0.3.22` — выполнен Viewport Acceptance Guard v1: validation baseline `1535 × 735` теперь дополнительно зафиксирован как code-level shell/layout guard; root shell удерживает `100vh` + hidden page overflow, main workspace shell явно clamp'ит overflow, а budget высоты большой таблицы `Рынки` читает общий layout contract вместо ad hoc local magic-number без изменения runtime semantics.
- `v0.3.20-12` — выполнен Visual Normalization Patch 4/4: закрыт финальный visual drift cleanup и русский-first cleanup по основным screen-facing вкладкам; `Рынки` доведены по верхнему page rhythm, `Стратегия` закрывает последний локальный card-block на старых `padding/gap`, а helper/note language по ключевым вкладкам дополнительно очищен в сторону русского-first UX без изменения runtime semantics.
- `v0.3.20-11` — выполнен Visual Normalization Patch 3/4 для `Стратегия / Объяснение / Журнал / Рынки`: remaining screen-facing вкладки переведены на общий page-shell rhythm через `TERMINAL_THEME` и `UNIFIED_WORKSPACE_PAGE_SHELL`, получили shared `WorkspaceNoteBlock`, а `Рынки` дополнительно нормализованы по aside/summary family при сохранении допустимого локального table-scroll и без изменения runtime semantics.
- `v0.3.20-10` — выполнен Visual Normalization Patch 2/4 для `Кокпит / Рынок / Портфель`: три главные screen-facing вкладки сведены к одному typography / spacing rhythm, получают общий page-shell usage через `UNIFIED_WORKSPACE_PAGE_SHELL`, общий `WorkspaceNoteBlock` для viewport/context notes и дополнительную русский-first зачистку screen-facing helper текста без изменения runtime semantics.
- `v0.3.20` — выполнен Server Time Offset Account Read v1: signed `/api/v3/account` больше не блокируется только из-за degraded local time-sync gate, если backend уже вычислил Binance server-time offset; account-read может восстановиться при честном сохранении time-sync degraded observability.
- `v0.3.19` — выполнен Runtime Transport Hardening v1: read-only Binance runtime path получил retry для transport GET-запросов, account-read failure перестал ронять весь snapshot целиком, а transport reset теперь нормализуется в operator-safe code вместо сырого сетевого текста.
- `v0.3.18` — выполнен Cockpit Runtime Projections v1: backend runtime API теперь дополнительно отдаёт read-only surface `cockpit_projections` с четырьмя compact operator-facing sections (`operator / portfolio / journal / market`), а cockpit screen читает их как готовые runtime summaries без hidden authority, без assisted confirm/cancel path и без UI-owned business truth.
- `v0.3.17` — выполнен Operator Action Flow Preview v1: backend runtime payload теперь дополнительно проецирует отдельную read-only surface `operator_action_flow`, которая связывает explain truth, request preview и manual confirm preview; shell получает отдельный блок `Путь действия оператора` со `stage / route / next allowed action / primary reason / blockers / next steps` без assisted confirm/cancel path и без direct UI execution authority.
- `v0.3.16` — выполнен Dark Neon Visual System Pass v2: visual canon дополнительно формализован как code-level contract — theme layer получает единые dark neon palette/surface/status tokens, semantic tones `good / warn / danger / neutral / info`, а базовые screen-facing widgets и primitives переводятся на общий glow / border / shadow / control / table grammar без изменения runtime semantics.
- `v0.3.15` — выполнен Market + Markets Canonical Convergence Pass v1: `Рынок` и `Рынки` переведены на shared workspace primitives (`WorkspaceHeaderBlock`, `WorkspaceMetricCard`, `WorkspaceSignalBox`, `WorkspaceValueRow`) там, где это не ломает browser/table-specific layout; visual drift между market-facing и non-market workspaces дополнительно уменьшен без изменения runtime semantics.
- `v0.3.14` — выполнен Workspace Visual Convergence Pass v2: shared workspace primitive layer расширен за пределы одних metric cards — в `Портфель`, `Стратегия`, `Объяснение` и `Журнал` введены общие primitives для `WorkspaceHeaderBlock`, `WorkspaceBulletList`, `WorkspaceValueRow` и `WorkspaceSignalBox`, что уменьшает visual drift между non-market workspaces без изменения runtime semantics.
- `v0.3.13` — выполнен Workspace Visual Convergence Pass v1: для workspace-слоя введён первый shared visual primitive `WorkspaceMetricCard`, а `Портфель`, `Стратегия`, `Объяснение` и `Журнал` перестают держать дубли локальных metric-card реализаций; convergence к общему theme/token layer начат на уровне кода без изменения runtime semantics.
- `v0.3.12` — выполнен Visual Canon Completion Pass v1: в каноне подробно закреплены dark neon palette, layered backgrounds, panel grammar, typography hierarchy, semantic status colors, table/chart rules, brand integration и запрет на visual drift между вкладками; `v0.3.11` теперь честно рассматривается как foundation-pass, а не как полное закрытие visual canon темы.
- `v0.3.11` — выполнен Unified Dark Neon Visual Contract v1: в каноне зафиксирован единый visual-theme contract для всех 7 вкладок shell, dark neon terminal direction, общий screen-facing style layer и поэтапный порядок theme/layout convergence; в frontend добавлен стартовый theme contract как база для следующих workspace refactor patches.
- `v0.3.10` — выполнен Markets Viewport Scroll Lock v1: вкладка `Рынки` больше не должна сдвигать page viewport при появлении live payload или синхронизации selected row; пассивная автопрокрутка через `scrollIntoView` удалена, ручная прокрутка удерживается только внутри table-scroll container, а live filter band выровнен по тому же `min-height` contract, что unavailable/degraded shell.
- `v0.3.9` — выполнен Markets Geometry Stabilization v1: unavailable/degraded ветка `Рынки` переведена на честный browser-shell baseline и приближена к live-геометрии, но viewport-jump defect при появлении реальных данных остался частично незакрыт и был добит только в `v0.3.10`.
- `v0.3.8` — выполнен Upper-Fold Layout Stabilization v1: верхний shell и cockpit upper-fold теперь удерживают стабильную геометрию при переходе `unavailable / degraded / live`; top-strip metric cards, cockpit summary cards и explain-блоки переведены на fixed min-height + nowrap/ellipsis contract, чтобы real runtime data не уводили страницу вверх.
- `v0.3.7` — выполнен Markets State Loop Fix + Honest Browser Stabilization v1: локальная shell-синхронизация `watchlist / selected / primary` во вкладке `Рынки` стабилизирована, callback-обновления operator market state больше не должны вызывать повторный `setState` без фактического изменения данных, а browser сохраняет read-only contract без `Maximum update depth exceeded`.
- `v0.3.6` — выполнен Russian Cockpit Finalization Pass v1: screen-facing cockpit UI и market-browser controls дополнительно русифицированы, а mixed operator/dev wording и остаточный английский в правом rail, `Кокпите`, `Журнале` и `Рынках` заметно сокращены без hidden execution authority.
- `v0.3.5` — выполнен Main Operator Cockpit Entry Screen v1: shell получает отдельный экран `Кокпит` как единую operator-facing точку чтения состояния, где в одном месте собираются статус контура, главная причина, следующее действие, краткий market context, surfaces запроса оператора и ручного подтверждения, а также позиции и journal highlights без hidden execution authority.
- `v0.3.4` — выполнен Fallback Minimization Pass v1: bootstrap shell по возможности стартует от canonical unavailable/read-only state, а operator request / manual confirm surfaces при отсутствии runtime truth больше не откатываются в псевдо-боевую demo-норму.
- `v0.3.3` — выполнен Real-Data + Russian UI Completion Pass v2: screen-facing UI в `Портфель`, `Объяснение`, `Журнал` и runtime/fallback слоях стал заметно более русскоязычным, а mixed dev/operator формулировки и остаточные pseudo-demo labels дополнительно сокращены без hidden execution authority.
- `v0.3.2` — выполнен UI Real-Data + Russian Cleanup Pass v1: shell переводит strategy summary, позиции и journal/trades/events surfaces с demo-нормы на real-data-first / honest unavailable projection, а screen-facing labels во вкладке стратегии и fallback-shell заметно русифицированы без hidden execution authority.
- `v0.3.1` — выполнен Canonical Operator Request Surface v1: API runtime payload теперь дополнительно проецирует canonical operator request preview поверх backend request diagnostics; shell получает отдельный operator-facing request/review блок со `action / symbol / strategy / qty / requested_by / review_status / primary reason / blockers / next steps` без exchange submit и без direct UI execution authority.
- `v0.3.0` — выполнен Manual Confirm Presentation Surface v1: API runtime payload теперь дополнительно проецирует canonical manual confirm preview surface поверх controlled-confirm truth; shell получает отдельный operator-facing manual confirm блок со `stage / required / ready / submit disabled / primary reason / blockers / next steps` без exchange submit и без direct UI execution authority.

### v0.2.x — Execution & Risk Foundation
- `v0.2.18` — выполнен 0.2.x Closure Audit + Stage Exit Decision v1: `SSOT` формально закрывает `0.2.x`, фиксирует, что execution/risk foundation уже достаточно собран, переносит operator request / manual confirm presentation в `0.3.x`, assisted confirm/cancel flow в `0.5.x`, bounded Binance execution submit в `0.6.x+` и активирует `0.3.x` в допустимом semver-окне.
- `v0.2.17` — выполнен Controlled Confirm Skeleton Truth v1: canonical execution gate теперь дополнительно возвращает typed controlled-confirm surface (`stage / required / ready / submit_enabled`) без exchange submit; `CREATED / RESERVED + armed + no blockers` видны как `controlled_confirm_ready`, а `AWAITING_CONFIRM` остаётся отдельным typed stage.
- `v0.2.16` — выполнен Shell Operator Consistency Pass v1: `Портфель`, `Стратегия`, `Объяснение` и `Журнал` теперь показывают единый operator-context слой с `Статусом контура`, `Primary reason` и `Следующим действием`, чтобы shell читался как одна система, а не как набор экранов разной зрелости.
- `v0.2.15` — выполнен Canonical Operator State Surface v1: shell теперь получает отдельный canonical `operatorMarketState` surface для `primarySymbol / selectedSymbol / watchSymbols / source`; вкладки `Рынки` и `Рынок` связываются через этот contract, а operator market context перестаёт быть только скрытым local UI wiring.
- `v0.2.14` — выполнен Markets Watch / Primary / Integration / Polish v1: вкладка `Рынки` теперь поддерживает local watchlist, local primary symbol selection, рабочую watchlist-only фильтрацию, переход primary-symbol в `Рынок / Workspace`, watch-toggle в таблице и карточке, а также compact polish без hidden trading authority.
- `v0.2.13` — выполнен Markets Filters / Screener / Presets v1: вкладка `Рынки` теперь получает верхний filter-toolbar, mini-screener thresholds, четыре системных пресета (`Ликвидные`, `Узкий спред`, `Скальпинг`, `Watchlist`) и user saved filters с local persistence, оставаясь полностью read-only и без hidden trading authority.
- `v0.2.12` — выполнен Markets Live-State Honesty + Selection UX v1: вкладка `Рынки` теперь явно показывает источник данных и время последнего обновления, различает `LIVE / DEGRADED / OFFLINE`, поддерживает автопрокрутку к выбранному инструменту и кнопку `Показать выбранный в таблице`, а при пустом payload обязана оставаться честной и не подменять live-состояние demo-строками.
- `v0.2.11` — выполнен Markets Runtime Projection + Markets Tab Foundation v1: backend теперь отдаёт отдельный canonical `markets[]` live read-only projection для operator-facing market browser; sidebar очищен до navigation-only, а shell получает 6-ю вкладку `Рынки` с верхней панелью, мини-скринером, таблицей и карточкой выбранного инструмента без hidden trading authority.
- `v0.2.10` — выполняется Live Binance Read-Only Activation v1: local `.env` становится каноническим activation path для первого живого Binance runtime; backend runtime API отдаёт operator-readable unavailable payload, а UI читает degraded/unavailable runtime truth без молчаливого игнорирования.
- `v0.2.9` — выполняется Binance Real Read-Only Data Foundation v1: backend начинает читать реальные Binance ping / time sync / полный spot symbol catalog / public tickers / signed balances и проецировать их в operator-facing UI/API без order submit и без direct UI->Binance authority; отдельно появляется BNB reserve status truth как подготовка к будущей controlled auto-BNB-rebuy feature.
- `v0.2.8` — выполнен Connectivity Preview Repair v1: slot-safe blocker propagation исправлена для `BinanceConnectivityTruth`; disabled connectivity foundation теперь остаётся operator-visible preview truth без поломки generic happy-path, а явно включённый connectivity path по-прежнему fail-closed блокируется на missing credentials / health / ping / account-read.
- `v0.2.7` — выполнен Binance Connectivity Foundation v1: canonical execution gate теперь удерживает typed Binance connectivity truth с configured / key-env / health / ping / account-read semantics без direct submit; CLI preview и shell surfaces показывают connectivity summary и fail-closed primary reasons.
- `v0.2.6` — выполнен Operator Arming / Release Semantics v1: canonical execution gate теперь удерживает typed operator control truth с armed / not-armed, release-requested и manual-hold semantics; CLI preview и shell surfaces показывают operator control summary.
- `v0.2.5` — выполнен Execution Intent Lifecycle v1: canonical execution gate теперь удерживает typed execution intent lifecycle truth с состояниями `NONE / CREATED / RESERVED / AWAITING_CONFIRM / CANCELLED / EXPIRED`, intent_id / reservation linkage, confirm-required semantics и terminal lifecycle semantics; CLI preview показывает intent summary.
- `v0.2.4` — выполнен Ownership / Reservation Foundation v1: canonical execution gate теперь удерживает typed ownership / reservation truth с reservation state, owner / symbol / reservation_id, release-pending semantics и ownership-aware deny codes; CLI preview показывает ownership summary.
- `v0.2.3` — выполнен Readiness Evidence Package v1: canonical readiness truth теперь отдаёт typed evidence package с checked-at, source, blocker codes, warning codes, evidence items и remediation/next-action semantics; CLI preview показывает readiness evidence summary.
- `v0.2.2` — выполнен Binance Precheck / Filters Foundation v1: canonical execution gate теперь получает baseline Binance-facing precheck с exchange capability profile, symbol support truth и fail-closed `minQty / stepSize / minNotional` blocker semantics без direct submit; CLI preview показывает exchange precheck status.
- `v0.2.1` — выполнен Safe / Degraded State + Why-Not Surface Foundation v1: canonical execution gate теперь возвращает typed why-not surface с primary blocker, secondary blockers, safe-state truth, degraded-state truth и readiness booleans; CLI preview научился печатать why-not summary. Дополнительно в каноне явно зафиксированы reference-product synthesis policy, official exchange documentation set, future multi-exchange capability direction, вложенная risk-tier модель `minimal_risk ⊂ moderate_risk ⊂ risky` и non-canonical expanded research layer для weakly covered classes без отмены Binance-first первого real path.
- `v0.2.0` — выполнен Canonical Execution Gate v1: проект переведён на стадию `0.2.x`, `SSOT.md` полностью переписан под новую активную стадию, добавлены baseline execution/risk/readiness models и canonical gate service, введён risk reason registry, bootstrap перестал быть no-op, CLI получил preview canonical gate path без hidden exchange submit.

### v0.1.x — Foundation & Canon
- `v0.1.14` — выполнен Runtime Data Foundation v1: в проект добавлена каноническая `runtime_data/` зона с базовыми подкаталогами `snapshots / events / replays / logs / cache`, что выровняло структуру проекта с `docs/ARCHITECTURE.md` и зафиксировало operational artifact layer без нового source of truth.
- `v0.1.13` — выполнен Workspace Composition Unification v1: `WorkspacePageView` стал каноническим page-composition слоем shell-а, а `App.tsx` остался top-level shell chrome / layout / wiring без разрастания page-selection логики.
- `v0.1.12` — выполнен Journal Workspace v1.
- `v0.1.11` — выполнен Explain Workspace v1.
- `v0.1.10` — выполнен Portfolio Workspace v1.
- `v0.1.9` — выполнен Strategy Workspace v1.
- `v0.1.8` — выполнен Sidebar Page Navigation v1.
- `v0.1.7` — выполнен Cockpit Layout Contract v1.
- `v0.1.6` — выполнен Operator Attention & Next Action Panels v1.
- `v0.1.5` — выполнен Explain Summary & Facts Rail v1.
- `v0.1.4` — выполнен Journal Compact Table Readability v1.
- `v0.1.3` — выполнен Shell ViewModel Layer v1.
- `v0.1.2` — выполнен Shell Surface Contracts v1.
- `v0.1.1` — выполнен UI Shell Component Decomposition v1.
- `v0.1.0` — зафиксирован новый проект MONTRIX, канон, архитектурный стиль и стартовая product formula.