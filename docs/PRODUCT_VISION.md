# MONTRIX — Product Vision

## Статус документа
- Статус: CANONICAL
- Тип: продуктовый
- Область: смысл проекта и продуктовая цель
- Уровень: изменяемый только через Governance Decision

---

## Назначение документа

Этот документ отвечает на вопросы:

- зачем существует MONTRIX
- какой продукт мы строим
- чем MONTRIX отличается от обычного бота, терминала или аналитической платформы
- какой именно класс системы должен получиться в результате

Документ **не описывает**:
- архитектурный скелет системы (см. `ARCHITECTURE.md`)
- абсолютные законы системы (см. `INVARIANTS.md`)
- процесс изменения проекта (см. `GOVERNANCE.md`)
- конкретные правила реального исполнения (см. `REAL_EXECUTION.md`)
- UI-контракт (см. `UI_CONTRACT.md`)

---

## Что такое MONTRIX

**MONTRIX** — это **русскоязычный Binance-first боевой интеллектуальный торговый терминал**,  
который как можно раньше выходит в реальную автоматическую торговлю  
и строится вокруг связки:

- **control**
- **automation**
- **intelligence**
- **trust**

MONTRIX — это не просто интерфейс для отправки ордеров.  
MONTRIX — это не просто торговый бот.  
MONTRIX — это не просто набор стратегий.

MONTRIX — это **единая торговая операционная система**, которая помогает:

- понимать рынок,
- принимать решения,
- исполнять сделки,
- сопровождать позиции,
- контролировать риск,
- объяснять свои действия,
- восстанавливать картину происходящего постфактум.

---

## Самая короткая формула проекта

> **MONTRIX должен думать, исполнять, объяснять и защищать.**

---

## Зрелая автономность как продуктовая цель

MONTRIX не должен навсегда оставаться только ассистентом.
Зрелая цель продукта включает явно включаемую adaptive autonomy.

По умолчанию MONTRIX работает в assistive mode:

- система предлагает действия
- execution-facing действие требует confirm
- operator остаётся в confirm-loop

Full autonomy включается отдельно.
В таком режиме MONTRIX в зрелой версии может:

- сам включать и отключать стратегии из каталога после gates
- сам менять параметры стратегий, находящихся в autonomous mode
- сам перераспределять весь доступный капитал между autonomous strategies при green gates
- действовать без manual confirm внутри canonical autonomy authority
- автоматически откатываться к последнему stable profile при нарушении условий

Эта цель не означает скрытую торговую власть.
Скрытая автономность запрещена.
Разрешена только явно включённая bounded adaptive autonomy с risk / policy / readiness gates,
audit trail, explain trail, operator-visible state, Soft stop, Hard stop и rollback profile.

---

## Почему MONTRIX создаётся

Большинство существующих продуктов рынка сильны только в части задачи:

- терминалы сильны в ручном контроле
- боты сильны в автоматизации
- algo-системы сильны в стратегии и тестировании
- signal platforms сильны в идеях и alerts
- portfolio systems сильны в обзорности капитала
- аналитические и AI-продукты сильны в интерпретации данных

Но обычно они не дают в одной системе одновременно:

- реальный operator cockpit
- объяснимое решение
- безопасное исполнение
- portfolio-aware trading
- replay / audit / journal
- связный intelligence layer
- доверяемый real-money workflow

MONTRIX создаётся именно для закрытия этого разрыва.

---

## Класс системы, который мы строим

MONTRIX объединяет в одной системе следующие роли:

1. **Terminal**  
   Ручное наблюдение, контроль, быстрый операторский интерфейс

2. **Automation Platform**  
   Assisted / semi-auto / bounded auto trading

3. **Strategy System**  
   Детерминированные стратегии, lifecycle, selection, ownership

4. **Portfolio Command Center**  
   Баланс, экспозиция, аллокация, PnL, концентрация риска

5. **Signal & Opportunity Layer**  
   Сигналы, ranking, normalization, opportunity selection

6. **Execution Core**  
   Policy / risk / readiness / execution pipeline

7. **Explainability & Replay Layer**  
   Explain, journal, diagnostics, replay, post-mortem

8. **Intelligence Layer**  
   Context, scoring, recommendation, reasoning, market understanding

---

## Какой продуктовый синтез делает MONTRIX

MONTRIX не должен быть копией одного продукта рынка.

MONTRIX должен собрать в одну каноническую систему лучшее из нескольких рыночных классов:

- от terminal products — плотный operator cockpit, быстрый контроль, chart/workspace-first UX
- от bot platforms — упаковку стратегий, assisted/semi-auto/bounded-auto режимы, signal plumbing
- от execution products — precheck discipline, staged execution, slippage/filter awareness, operator safety
- от portfolio products — capital overview, allocation visibility, concentration awareness
- от intelligence / analytics products — scoring, context enrichment, explain-friendly recommendations
- от event/reactive products — impulse/liquidation/pump/snapback opportunity classes
- от exchange-native tooling — exchange truth awareness, filters, reconciliation, fee/constraint awareness

Этот синтез обязан происходить:

- без слепого копирования чужого продукта
- без потери собственной product semantics
- без hidden authority drift
- без превращения MONTRIX в Frankenstein из фич

---

## Binance-first и future multi-exchange target

MONTRIX по-прежнему строится как **Binance-first** продукт на первом real path.

Но целевой класс системы — не “однобиржевой Binance-инструмент навсегда”,
а **multi-exchange-capable operator platform**,
которая сначала честно закрепляет одну operational truth,
а затем расширяется на другие биржи без архитектурного слома.

Следовательно:

- Binance-first = первая operational reality
- future multi-exchange = целевая эволюция продукта
- exchange expansion = только после устойчивого Binance-first foundation

---

## Каноническая сегментация по режимам риска

Начиная с `v0.2.1` MONTRIX обязан поддерживать три канонических product/risk режима:

- `minimal_risk`
- `moderate_risk`
- `risky`

Эти режимы определяют:

- допустимый universe стратегий
- допустимый universe инструментов
- допустимую агрессию execution
- глубину automation
- строгость blockers и deny-paths
- требования к operator confirmation / arming
- explain / observability semantics

Risk tiers образуют вложенную иерархию допуска:

- `minimal_risk`
- `moderate_risk`
- `risky`

Правило допуска монотонно:

- `moderate_risk` может использовать всё, что допустимо для `minimal_risk`
- `risky` может использовать всё, что допустимо для `moderate_risk` и `minimal_risk`
- обратное наследование запрещено

Следовательно, каждый strategy / signal / instrument / execution pattern
должен иметь `minimum_allowed_tier`.

Текущий режим может использовать только те элементы,
для которых `minimum_allowed_tier` не выше активного risk tier.

Режим `risky` не означает отключение canonical governance.

Даже в `risky` режиме MONTRIX обязан сохранять:

- fail-closed discipline
- reason visibility
- kill-switch precedence
- recovery / reconciliation discipline
- operator-visible risk truth

---

## Канонический reference-product set

Начиная с `v0.2.1` MONTRIX разрешает использовать как product reference set
следующие рыночные классы и продукты.

Начиная с `v0.4.11`, этот set также считается minimum external reference universe
для значимых architectural/source-pass решений:

- Binance official docs
- MoonBot
- MoonTrader
- TradingView
- 3Commas
- ATAS
- Bookmap
- Quantower
- Bitsgap
- Cryptohopper
- Coinrule
- HaasOnline
- Hummingbot
- Freqtrade
- GoodCrypto / goodcryptoX
- Glassnode
- CryptoQuant
- Kaiko
- Coin Metrics
- Nansen
- Coinglass
- Altrady / Coinigy / TabTrader-style terminals

Исторически также допустимы как reference-family:

- Pionex
- OKX bot / execution family
- OctoBot-class framework patterns

Эти продукты используются не как канон,
а как наблюдаемые источники сильных product patterns.

---

## Expanded research layer (не входит в канон)

Начиная с `v0.2.1` MONTRIX также разрешает поддерживать
расширенный research layer,
который не входит в канон,
но используется для закрытия направлений,
которые либо слабо представлены в canonical reference-product set,
либо покрываются на рынке не ботами в узком смысле,
а research / analytics / infra tooling.

Expanded research layer используется для:

- DEX / Telegram / launch / sniper patterns
- MEV / searcher / on-chain liquidation patterns
- scanners / screeners / wallet-monitoring patterns
- AI / operator-assistant patterns
- tax / reporting / reconciliation patterns
- compliance / treasury-adjacent patterns
- narrow market classes,
  которые пока закрыты в MONTRIX только общими паттернами

Expanded research layer:

- не является каноном
- не создаёт runtime authority
- не делает все перечисленные продукты обязательными к копированию
- служит источником дальнейшего controlled intake

---

## Expanded research set по слабозакрытым направлениям

### DEX / Telegram / launch / sniper
- Maestro
- BONKbot
- BullX
- GMGN
- Trojan
- Banana Gun
- Autosnipe.ai
- FluxBot
- Shuriken
- Snorter Bot

### MEV / searcher / on-chain liquidation
- Flashbots
- searcher / bundle workflows
- liquidation searcher patterns
- mempool monitoring patterns
- private orderflow / auction patterns

### Scanner / screener / on-chain discovery
- DexScreener
- Birdeye
- Nansen
- Arkham
- Coinalyze
- Coinglass
- Altfins
- Dyor.net

### Wallet tracking / smart-money monitoring
- Wallet Finder.ai
- Nansen
- Arkham
- Birdeye wallet-style flows
- smart-money alert tooling

### AI / operator-assistant / research-assistant
- Kaito
- Moralis
- AI-assisted alerting products
- operator copilot patterns
- summarization / prioritization workflows

### Tax / reporting / reconciliation
- CoinLedger
- Koinly
- tax / reconciliation suite patterns

### Compliance / treasury-adjacent / institutional control
- compliance stack products
- transaction monitoring products
- custody / treasury orchestration patterns
- institutional policy tooling
- Fireblocks-class infrastructure patterns

---

## Что именно берём из reference-продуктов

### External reference currency rule

Начиная с `v0.4.11`, reference-product set должен использоваться не как разовый список,
а как living market sanity-check.

Для значимых патчей нужно явно различать:

- terminal density и cockpit ergonomics
- signal / alert / webhook ecosystem
- bot safety / strategy lifecycle
- portfolio / multi-exchange UX
- market data quality
- on-chain / derivatives / market intelligence
- replay / backtest / paper-trading discipline
- auditability / explainability

Запрещено переносить напрямую:

- one-click buy/sell как UI authority path
- webhook signal → order submit без MONTRIX gates
- strategy auto-enable
- hidden bot action loop
- чужой UI целиком
- proprietary scoring / AI logic
- copy trading как early feature
- cloud-managed execution authority
- модель `AI decided → bot executed`

MoonBot и MoonTrader всегда рассматриваются как action-heavy sanity-check:
если патч затрагивает signals, operator workflow, terminal UI, strategy lifecycle или execution-adjacent semantics,
нужно явно написать, что из MoonBot/MoonTrader берём как идею и что запрещено переносить.

## Что expanded research layer помогает дозакрывать

Expanded research layer нужен не для раздувания канона,
а для controlled closure следующих зон,
которые в canonical reference set покрыты неполно
или закрыты в основном общими паттернами:

- DEX / Telegram / sniper / launch
- MEV / searcher / on-chain liquidation
- scanner / screener / wallet-monitoring
- AI / operator-assistant
- tax / reporting / reconciliation
- compliance / treasury-adjacent
- часть narrow market classes:
  - microstructure
  - order-flow
  - inventory-control
  - capital-efficiency
  - allocator / treasury routing
  - deep-learning / quant-specific product classes

Следовательно, product strategy MONTRIX должна различать:

- **canonical reference set** — компактный и load-bearing
- **expanded research layer** — широкий, but non-canonical

### 3Commas
Берём:
- SmartTrade-подход
- signal/webhook bridge
- presets
- journal/history
- multi-exchange operator abstraction

Берём ограниченно:
- copy/signal-подход
- template/preset sharing
- AI как вспомогательный слой, не как runtime authority

Не берём:
- зависимость от marketplace как основы продукта
- retail-over-automation без жёсткого explain/risk слоя

Минимальный допуск:
- `minimal_risk`

### Cryptohopper
Берём:
- visual strategy builder
- indicator/candlestick composition
- backtesting mindset
- strategy templates

Берём ограниченно:
- copy/mirror patterns
- shared strategy library
- designer UX

Не берём:
- зависимость от внешних signal sellers
- marketplace-first мышление как ядро продукта

Минимальный допуск:
- `moderate_risk`

### Pionex
Берём:
- простую упаковку bot modes
- grid / DCA / rebalancing product clarity
- fast-start UX

Берём ограниченно:
- recurring buy / auto-invest
- rebalancing
- futures grid как позднее расширение

Не берём:
- чрезмерное retail-упрощение операторского контура
- упор на “бот-кнопки” без explain/replay discipline

Минимальный допуск:
- `minimal_risk`

### MoonTrader
Берём:
- terminal-first UX
- manual + automation в одной оболочке
- triggers & actions
- risk controls
- dense pro-operator workflow

Берём ограниченно:
- HFT/scalping UX
- trigger/action chains
- advanced order/risk controls
- multi-exchange terminal ergonomics

Не берём:
- терминальную логику как замену архитектурной дисциплине
- всё, что требует UI-обхода canonical backend path

Минимальный допуск:
- `moderate_risk`

### MoonBot
Берём:
- reactive-event family
- DropDetection
- PumpsDetection
- MoonShot
- MoonHook
- MoonStrike
- Liquidations
- Combo

Берём ограниченно:
- pump/liquidation/snapback/hook strategies
- только в bounded-autotrade и с жёсткими risk gates

Не берём:
- “магические” event-пресеты без reason trace
- агрессивные event-strategies как default mode

Минимальный допуск:
- `risky`

### OKX bot / execution family
Берём:
- TWAP
- Iceberg
- Smart Portfolio
- exchange-native bot segmentation
- REST/WebSocket/API-first discipline

Берём ограниченно:
- execution algos
- smart portfolio
- exchange-native automation patterns

Не берём:
- распыление продукта на разрозненные bot-modes без единого explain слоя

Минимальный допуск:
- `moderate_risk`

### Hummingbot-class framework patterns
Берём:
- modular connector architecture
- strategy/execution separation
- framework mindset

Берём ограниченно:
- internal engineering patterns
- connector abstractions
- market-making/execution modules как reference

Не берём:
- framework UX как внешний продуктовый стандарт для MONTRIX

Минимальный допуск:
- `moderate_risk`

### OctoBot / Freqtrade-class framework patterns
Берём:
- strategy-as-code mindset
- separation of concerns
- research/backtest engineering patterns

Берём ограниченно:
- internal framework patterns
- research tooling ideas

Не берём:
- developer-first UX как эталон operator product

Минимальный допуск:
- `moderate_risk`

---

## Главный продуктовый смысл

MONTRIX нужен не для того, чтобы просто торговать быстрее.

MONTRIX нужен для того, чтобы торговать:

- **умнее**
- **безопаснее**
- **осознаннее**
- **более контролируемо**
- **с возможностью объяснить и воспроизвести поведение**

---

## Четыре главные оси MONTRIX

### 1. Control
MONTRIX должен быть сильным операторским терминалом.

Он должен давать:
- ясное текущее состояние
- понятные режимы
- быстрый доступ к статусу торговли
- ясный контроль действий
- видимость рисков и блокировок
- operator cockpit, а не просто dashboard

### 2. Automation
MONTRIX должен поддерживать:
- assisted trading
- semi-auto flows
- bounded autotrading
- signal-driven execution
- smart trade workflows

Автоматизация должна быть управляемой, а не неконтролируемой.

### 3. Intelligence
MONTRIX должен иметь собственный интеллект-слой, который:
- анализирует рынок
- ранжирует возможности
- даёт контекст
- помогает выбирать лучшие действия
- объясняет, почему возможность хорошая или плохая

Интеллект не должен быть “чатиком сбоку”.  
Он должен быть встроен в рабочий торговый контур.

### 4. Trust
MONTRIX должен быть доверяемой системой.

Это означает:
- explainability
- auditability
- replay
- journal
- no silent decisions
- operator-visible blockers
- ясные причины ALLOW / VETO / PAUSE / STOP

---

## Продуктовая философия MONTRIX

### Product-first
MONTRIX строится как **продукт**, а не как набор экспериментальных модулей.

### Real-first
MONTRIX строится сразу как **боевой продукт**, а не как песочница ради песочницы.

### Safety-first
MONTRIX не имеет права жертвовать safety ради скорости фич.

### Explain-first
Если поведение нельзя объяснить, значит оно недостаточно хорошо спроектировано.

### Operator-first
MONTRIX должен помогать оператору, а не скрывать от него важную логику.

---

## Почему первая биржа — Binance

Первая целевая биржа фиксируется как **Binance** по следующим причинам:

- это основной практический целевой рынок первого запуска
- это даёт жёсткий фокус и не распыляет архитектуру
- это позволяет раньше выйти в реальную торговлю
- это позволяет строить execution/risk/reconciliation path под конкретную operational truth

MONTRIX не строится как “сразу всё для всех бирж”.  
MONTRIX строится как **Binance-first**, с возможностью расширения позже.

---

## Почему интерфейс должен быть на русском

MONTRIX должен быть русскоязычным на пользовательском уровне, потому что:

- оператору должно быть быстрее и понятнее работать в реальном money-path
- explain, risk, stop, why-not, alerts и replay должны быть максимально читаемыми
- боевой продукт не должен создавать языковое трение в критическом интерфейсе

Технические имена модулей и кода могут оставаться английскими.  
Но всё, что пользователь видит на экране, по возможности должно быть на русском.

---

## Что MONTRIX не должен делать

MONTRIX не должен превращаться в:

- Frankenstein из чужих фич
- giant-core монолит
- скрытый автотрейдинг без explainability
- красивый UI без реальной execution-discipline
- execution engine без operator-friendly product layer
- AI-слой без аудируемых границ
- систему, где UI secretly получает торговую власть

---

## Что MONTRIX обязан унаследовать из прошлого опыта

MONTRIX обязан взять лучшее из предыдущих проектов:

- governance discipline
- invariants-first thinking
- SIM / REAL separation lessons
- operator workflow semantics
- hard stop / safety / gate / risky confirm lessons
- SSOT discipline
- contract-first approach
- observability-first approach

Но MONTRIX не обязан наследовать:
- старую step-терминологию
- giant-core структуру
- старую document sprawl модель
- избыточные исторические ограничения, мешающие строить новый продукт

---

## Откуда берутся идеи и заимствования

MONTRIX разрешено брать и адаптировать лучшие решения из:

- собственных предыдущих проектов
- торговых терминалов
- торговых ботов
- execution/algo frameworks
- portfolio systems
- signal platforms
- AI / analytics tools
- open-source кодовых баз

Но при этом:

- копирование продукта целиком запрещено
- архитектура MONTRIX должна оставаться собственной
- заимствование кода допустимо только при допустимой лицензии
- UX и workflow могут заимствоваться как паттерны, но не как слепая копия

---

## Каким должен быть первый релиз по духу

Первый реальный релиз MONTRIX не обязан быть максимально широким.  
Он обязан быть **максимально честным, устойчивым и боеспособным**.

Первый релиз должен означать:

- одна реальная стратегия
- одна первая биржа
- bounded autotrading на небольшом капитале
- operator cockpit
- ясный risk path
- explain / journal / replay
- отсутствие hidden execution paths
- достаточную стабильность для реальной торговли

Стартовая operational-конфигурация первого релиза:
- базовая валюта капитала: `USDT`
- валюта комиссии: `BNB`
- UI-направление: плотный terminal/scalping-style
- визуально и ergonomically — ближе к сильным crypto trading terminals, а не к “панели бота”
- canonical screen-facing theme direction: `dark neon terminal`
- screen-facing style обязан жить не как mood-board, а как кодовый visual-system contract:
  - единая палитра dark neon
  - единые surface tokens
  - единые semantic tones `good / warn / danger / neutral / info`
  - единая terminal-family типографика
  - единые glow / border / shadow rules
  - единые table / card / chart / signal grammar rules
- shell должен ощущаться как боевой operator terminal:
  - тёмный
  - плотный
  - технологичный
  - chart/table/workspace-first
  - с единым MONTRIX visual identity
- все основные вкладки должны выглядеть как части одного терминала,
  а не как набор экранов разных продуктов
- визуальная атмосфера продукта:
  - navy-black background
  - cold blue-neon undertone
  - cyan/electric blue primary highlights
  - green live/ok readiness accents
  - amber warning/operator-attention accents
  - red blocker/risk accents
- продукт должен быть похож на serious operator terminal,
  а не на generic fintech dashboard или marketing-style sci-fi panel

---

## Итог

MONTRIX — это новый класс торгового продукта.

Это не просто бот.  
Это не просто терминал.  
Это не просто AI-наблюдатель.

Это **боевой интеллектуальный торговый терминал**, который:

- управляет,
- автоматизирует,
- думает,
- объясняет,
- защищает,
- и делает это в единой, контролируемой, наблюдаемой системе.