# MONTRIX — Canonical Project Entry

## Статус документа
- Статус: CANONICAL
- Тип: мета-описательный (canonical entry point)
- Область: канонический набор документов проекта
- Уровень: неизменяемый без Governance Decision

---

## Назначение документа

Этот файл является **обязательной точкой входа** в документацию проекта MONTRIX.

Любое чтение, анализ, изменение архитектуры, правил, roadmap, UI, REAL execution,
intelligence-layer или product semantics **должно начинаться с этого файла**.

README:
- не заменяет архитектуру,
- не заменяет инварианты,
- не заменяет governance,
- не заменяет roadmap,
- не вводит детальные execution-правила,

но:

- фиксирует **что такое MONTRIX**,
- фиксирует **канонический набор документов**,
- фиксирует **порядок чтения**,
- фиксирует **правила интерпретации канона**.

---

## Что такое MONTRIX

**MONTRIX** — это **русскоязычный Binance-first боевой интеллектуальный торговый терминал**,  
который как можно раньше выходит в реальную автоматическую торговлю  
и строится вокруг связки:

- **control**
- **automation**
- **intelligence**
- **trust**

MONTRIX — это не просто бот и не просто терминал.

MONTRIX объединяет в одной системе:

- ручную торговлю,
- полуавтоматическую торговлю,
- автоматическую торговлю,
- стратегии,
- сигналы,
- portfolio command center,
- execution core,
- explainability,
- replay / journal / diagnostics,
- operator cockpit.

---

## Базовая продуктовая формула

> **MONTRIX должен думать, исполнять, объяснять и защищать.**

Ключевой принцип проекта:

> **Control like a terminal.  
> Automate like a bot platform.  
> Think like an intelligent operator.**

---

## Основные продуктовые принципы

- Проект строится **сразу как боевой продукт**, а не как учебный прототип.
- Приоритет проекта — **как можно более ранний запуск реальной автоматической торговли**.
- Первая целевая биржа — **Binance**.
- Основной пользовательский язык интерфейса — **русский**.
- Все screen-facing элементы по возможности должны быть на русском языке:
  - экраны,
  - кнопки,
  - статусы,
  - explain,
  - journal,
  - replay,
  - уведомления,
  - operator cockpit.

---

## Откуда MONTRIX берёт основу

MONTRIX является новым проектом, но строится на основе лучших решений из:

1. **собственных предыдущих проектов пользователя**
   - product/governance lessons
   - operator workflow
   - execution/risk/explain/replay discipline
   - UI contracts
   - observability contracts

2. **лучших актуальных решений рынка**
   - торговых терминалов
   - торговых ботов
   - algo / execution frameworks
   - portfolio systems
   - signal platforms
   - AI / analytics systems

3. **open-source кодовых баз**, если лицензия допускает использование и адаптацию.

---

## Правило заимствования

Разрешено брать:

- идеи,
- UX-паттерны,
- архитектурные паттерны,
- workflow,
- модульные решения,
- части open-source кода при допустимой лицензии.

Запрещено:

- слепо копировать продукт целиком,
- собирать Frankenstein из чужих кусков без единой архитектуры,
- переносить чужую визуальную или продуктовую модель 1:1 без переосмысления.

MONTRIX обязан сохранять:
- собственную архитектуру,
- собственную product semantics,
- собственный decision/risk/trust слой.

---

## Правило reference-product synthesis

MONTRIX обязан системно извлекать лучшие паттерны из внешних reference-продуктов,
но не имеет права слепо копировать чужой продукт целиком.

Внешний market intake в MONTRIX состоит из двух слоёв:

1. **канонический reference-product set**
2. **expanded research layer**, который не входит в канон,
   но используется для добора лучших идей по узким и недозакрытым направлениям

Reference-продукты и research-products рассматриваются как source of patterns для:

- terminal UX
- strategy packaging
- signal ingestion
- execution controls
- risk controls
- portfolio visibility
- event/reactive strategy classes
- exchange capability design
- DEX / on-chain / MEV / scanner patterns
- operator-assistant / reporting / compliance / treasury-adjacent patterns

Внешние названия продуктов не становятся каноническими runtime-сущностями MONTRIX.

Все заимствования обязаны переводиться
в собственные internal contracts и bounded contexts MONTRIX.

Expanded research layer:

- не является authority source
- не расширяет канон автоматически
- не превращает любой внешний продукт в обязательную часть MONTRIX
- используется как controlled layer для product research и architecture intake

---

## Правило future multi-exchange foundation

MONTRIX остаётся Binance-first на первом real operational path.

При этом начиная с `v0.2.1`
проект обязан закладываться как future multi-exchange platform.

Это означает:

- первый устойчивый real path строится под Binance
- multi-exchange не должен ломать первый Binance-first release
- но внутренняя архитектура и продуктовые capability-контракты
  не должны становиться Binance-shaped dead end
  
---

## Технологическая база MONTRIX

Основной стек проекта:

- **Python** — основной backend/core язык
- **TypeScript + React** — UI
- **Tauri** — desktop shell
- **Rust** — допускается позже точечно для performance-critical hot paths

---

## Архитектурный стиль MONTRIX

MONTRIX строится как:

> **modular monolith + bounded contexts + platform layer + separate UI layer**

Проект не должен повторять:
- giant core,
- giant real-layer,
- смешение UI / runtime / domain / integrations,
- скрытые execution-paths.

---

## Канонический набор документов MONTRIX

Ниже перечислен **единственный канонический набор документов проекта**.

Канон MONTRIX состоит из:

- **13 документов всего**
- **1 документа в корне проекта** (`README.md`)
- **11 документов в каталоге `docs/`**

Этот список является **SSOT документации**.

### Canonical Set (Read Order)

1. **README.md**  
   Точка входа. Границы канона и порядок чтения.

2. **docs/SSOT.md**  
   Текущая версия, активная стадия, гарантии, Next, история версий.

3. **docs/PRODUCT_VISION.md**  
   Зачем существует MONTRIX и какой продукт мы строим.

4. **docs/INVARIANTS.md**  
   Абсолютные законы системы. Важнее архитектуры и реализации.

5. **docs/GOVERNANCE.md**  
   Как принимаются изменения и как меняется канон.

6. **docs/ARCHITECTURE.md**  
   Архитектурный скелет системы и границы компонентов.

7. **docs/PRODUCT_ROADMAP.md**  
   Стадии развития продукта и Definition of Done.

8. **docs/BINANCE_FIRST.md**  
   Политика первой биржи и ограничения Binance-first пути.

9. **docs/REAL_EXECUTION.md**  
   Контракт реального исполнения, operator path, assisted/auto semantics.

10. **docs/INTELLIGENCE_FRAMEWORK.md**  
    Контракт intelligence / research / signal / scoring слоя.

11. **docs/UI_CONTRACT.md**  
    Контракт интерфейса, operator cockpit, command/query boundary, русский UI.

12. **docs/OBSERVABILITY_AND_DIAGNOSTICS.md**  
    Наблюдаемость, explainability, diagnostics, audit, replay.

13. **docs/STRATEGY_CATALOG.md**  
    Канонический каталог допустимых торговых стратегий.
	
---

## Правило канона

Допускается:
- изменять и уточнять правила **только внутри канонического набора документов**,
- с соблюдением порядка приоритетов и ответственности документов.

Запрещается:
- создавать параллельные нормативные документы,
- выносить правила в заметки, drafts, concept-файлы, appendices,
- создавать второй источник истины рядом с каноном.

Если правило не отражено в каноническом наборе документов,
оно **не считается каноническим правилом проекта**.

---

## Правило чтения

Документы должны читаться **строго в указанном порядке**.

Документ нижнего уровня:
- не может переопределять документ верхнего уровня,
- не может использоваться как аргумент против более высокого документа,
- не может расширять канон задним числом.

Приоритет интерпретации:

1. README / SSOT
2. PRODUCT_VISION
3. INVARIANTS
4. GOVERNANCE
5. ARCHITECTURE
6. PRODUCT_ROADMAP
7. BINANCE_FIRST / REAL_EXECUTION / INTELLIGENCE_FRAMEWORK / UI_CONTRACT / OBSERVABILITY_AND_DIAGNOSTICS

---

## Правило изменения проекта

Любое значимое изменение MONTRIX должно:
- иметь явную форму,
- иметь явное место фиксации,
- иметь явную ответственность,
- быть отражено в документации,
- быть отражено в SSOT,
- сопровождаться новой версией.

---

## Правило реальной торговли

MONTRIX проектируется для real-money trading, но:

- только в fail-closed логике,
- только с policy / risk / readiness gates,
- только с explainability,
- только с operator-visible diagnostics,
- только без hidden execution authority в UI.

---

## Итог

MONTRIX — это новый боевой продукт.

Он строится:
- на базе лучших собственных наработок,
- с использованием лучших рыночных паттернов,
- с Binance-first приоритетом,
- с русскоязычным UI,
- с ранним фокусом на реальную автоматическую торговлю,
- и с обязательными safety / explain / trust boundaries.

Этот файл является **единственной обязательной точкой входа в канон MONTRIX**.