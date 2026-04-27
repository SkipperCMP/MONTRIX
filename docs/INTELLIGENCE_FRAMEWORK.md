# MONTRIX — Intelligence Framework

## Статус документа
- Статус: CANONICAL
- Тип: нормативный
- Область: intelligence / research / signals / scoring / explanation inputs
- Уровень: изменяемый только через Governance Decision

---

## Назначение документа

Этот документ описывает:

- роль intelligence-layer в MONTRIX
- какие аналитические и рекомендательные функции допустимы
- как intelligence связан с signals, scoring, context и explain
- что intelligence может делать
- чего intelligence делать не может
- как intelligence участвует в decision pipeline, не становясь hidden execution authority

Документ **не описывает**:
- полные real execution semantics (см. `REAL_EXECUTION.md`)
- UI-контракт (см. `UI_CONTRACT.md`)
- абсолютные инварианты (см. `INVARIANTS.md`)
- общую архитектуру системы (см. `ARCHITECTURE.md`)

---

## Базовый принцип

> **Intelligence в MONTRIX даёт понимание, контекст и рекомендации,  
> но не получает скрытой торговой власти.**

Intelligence-layer существует для того, чтобы:
- лучше понимать рынок
- структурировать наблюдения
- находить возможности
- ранжировать их
- объяснять reasoning
- enrich decision context

Но intelligence-layer не существует для того, чтобы silently торговать сам по себе.

---

## I. Что такое intelligence в MONTRIX

Intelligence-layer — это bounded context, который объединяет:

- market analysis
- scanners
- signal interpretation
- opportunity scoring
- market context
- recommendation logic
- explanation inputs
- context enrichment for operator and execution pipeline

Это шире, чем старое узкое понимание “SIM как песочницы”,  
но всё ещё не execution authority.

---

## II. Основные задачи intelligence-layer

### II-1. Анализ рынка
Intelligence может:
- анализировать price/volume/orderflow-derived context
- вычислять market regimes
- оценивать volatility / liquidity / structure
- искать характерные паттерны

### II-2. Scanning
Intelligence может использовать scanners для поиска:
- трендовых возможностей
- breakout opportunities
- reversal patterns
- liquidity anomalies
- momentum setups
- pump-like events
- regime changes

### II-2-A. Рыночные product-pattern classes допустимы как intelligence inputs
MONTRIX может использовать как источники research-паттернов
наблюдаемые на рынке product classes, если они нормализованы в канонический язык проекта.

Примеры допустимых классов:

- trend / breakout / mean reversion
- signal-following
- event / reactive patterns
- liquidation / sweep / snapback classes
- portfolio / allocation patterns
- terminal-derived operator workflows
- bot-platform-derived strategy packaging

Но такие внешние product classes:

- не становятся каноническими runtime-сущностями сами по себе
- не получают execution authority по имени внешнего продукта
- обязаны быть переведены в internal contracts MONTRIX

### II-2-B. Risk-tier suitability
Каждый intelligence-derived pattern class
должен иметь risk-tier classification.

Примеры:

- conservative trend / rebalancing / bounded DCA → допустимы для `minimal_risk`
- richer breakout / signal-following / broader trend universe → допустимы для `moderate_risk`
- pump / liquidation / hook / snapback / impulse classes → допустимы в основном для `risky`

### II-2-C. Expanded research layer for weakly covered classes
Если canonical reference-product set
не покрывает достаточно хорошо
узкий или соседний product class,
MONTRIX может использовать expanded research layer
как дополнительный источник research-паттернов.

Это особенно допустимо для:

- DEX / Telegram / sniper / launch classes
- MEV / searcher / on-chain liquidation classes
- scanner / screener / wallet-monitoring classes
- AI / operator-assistant classes
- tax / reporting / reconciliation classes
- compliance / treasury-adjacent classes
- narrow market classes,
  закрытых в каноне только общими паттернами

Expanded research layer в intelligence-контексте:

- не даёт execution authority сам по себе
- не делает внешний продукт канонической сущностью
- не отменяет risk-tier classification
- используется как research enrichment layer

### II-2-D. Что expanded research layer помогает закрывать
Canonical reference-product set уже хорошо покрывает:

- terminal
- strategy packaging
- execution controls
- operator cockpit
- bounded automation
- reactive event family
- framework / connector thinking

Expanded research layer должен дозакрывать:

- DEX / Telegram / launch / sniper
- MEV / searcher / on-chain liquidation
- scanner / screener / wallet-monitoring
- AI / operator-assistant
- tax / reporting / reconciliation
- compliance / treasury-adjacent
- части:
  - microstructure
  - order-flow
  - inventory-control
  - capital-efficiency
  - allocator / treasury routing
  
### II-3. Recommendation generation
Intelligence может формировать:
- recommendation signals
- structured opportunity candidates
- ranked opportunities
- confidence/scoring outputs

### II-4. Context enrichment
Intelligence может давать:
- market context
- confluence signals
- anomaly flags
- volatility/risk hints
- regime explanations

### II-5. Explain inputs
Intelligence обязан поставлять explain-friendly структуру,
а не “чёрный ящик с числом на выходе”.

### II-6. Signal Intake Contract v1

Начиная с `v0.4.1`, первый intelligence/signal foundation фиксируется как
typed read-only signal intake contract.

Signal observation обязан содержать:

- `signal_id`
- `source_id`
- `source_kind`
- `signal_kind`
- `symbol`
- `venue`
- `timeframe`
- `observed_at`
- `received_at`
- `direction`
- `confidence`
- `strength`
- `risk_tier`
- `features`
- `explanation_inputs`

Signal intake может вернуть только наблюдаемую fate-семантику:

- `accepted`
- `degraded`
- `rejected`

Даже `accepted` signal остаётся context enrichment.
Он не создаёт execution intent, не отправляет ордер, не включает стратегию
и не открывает UI command path.

Обязательная no-authority семантика:

- `authority = none`
- `execution_authority = none`

### II-7. Signal Normalization & Freshness v1

Начиная с `v0.4.2`, signal intake обязан иметь явный normalization/freshness слой
до любых scoring, ranking, recommendation или UI-surface расширений.

Normalization приводит к canonical форме:

- `source_kind`
- `signal_kind`
- `symbol`
- `venue`
- `timeframe`
- `direction`
- `risk_tier`

Freshness обязан явно отдавать:

- `fresh`
- `stale`
- `invalid`
- `lag_seconds`
- `normalized_fields`
- `blockers`
- `warnings`

Старый signal может стать `degraded`, но не получает execution authority.
Future/invalid observation блокируется как `rejected`.

Normalization/freshness layer не запускает scanner worker, не открывает WebSocket,
не создаёт execution intent, не отправляет ордер, не включает стратегию
и не открывает UI command path.

### II-8. Shared Signal Metrics Layer v1

Начиная с `v0.4.3`, intelligence получает общий read-only metrics layer
поверх accepted normalized signals.

Metrics layer выводит explanation-ready evidence:

- `liquidity`
- `volatility`
- `momentum`
- `spread`
- `freshness`
- `confidence`
- `risk_penalty`
- `market_context`

Metrics layer нужен до scoring/ranking, чтобы будущий score не был магическим числом.
Он показывает, из каких факторов будущая оценка сможет собираться.

Metrics layer не создаёт:

- итоговый `score`
- `rank`
- opportunity candidate
- recommendation
- execution intent
- order submit
- strategy auto-enable
- UI command path

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-9. Deterministic Opportunity Scoring v1

Начиная с `v0.4.4`, intelligence получает первый deterministic no-ML scoring layer
поверх shared signal metrics.

Scoring layer выводит только read-only guidance evidence:

- `score`
- `rank_bucket`
- `contributions`
- `explanation_inputs`
- `blockers`
- `warnings`

Score строится из shared metrics:

- liquidity
- volatility
- momentum
- spread
- freshness
- confidence
- risk_penalty
- market_context

Scoring layer не создаёт:

- opportunity candidate
- recommendation
- execution intent
- order submit
- strategy auto-enable
- UI command path
- scanner worker
- ML decision

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-10. Opportunity Candidate Model v1

Начиная с `v0.4.5`, intelligence получает отдельный read-only opportunity candidate layer
поверх deterministic score/rank-bucket.

Candidate layer выводит только наблюдаемый candidate record:

- `candidate_id`
- `signal_id`
- `symbol`
- `venue`
- `timeframe`
- `score`
- `rank_bucket`
- `candidate_state`
- `visibility`
- `contributions`
- `explanation_inputs`
- `blockers`
- `warnings`

Candidate может быть:

- `visible`
- `suppressed`
- `blocked`

Candidate layer не создаёт:

- recommendation
- action preview
- execution intent
- order submit
- strategy auto-enable
- UI command path
- scanner worker
- ML decision

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-11. Signal Fate Model v1

Начиная с `v0.4.6`, intelligence получает read-only signal fate trace,
который связывает уже существующие этапы в одну наблюдаемую цепочку:

- `observed`
- `normalized`
- `metrics_ready`
- `scored`
- `candidate`

Fate trace выводит:

- `signal_id`
- `symbol`
- `venue`
- `timeframe`
- `final_state`
- `steps`
- `blockers`
- `warnings`

Допустимые final states:

- `candidate_visible`
- `candidate_suppressed`
- `candidate_blocked`
- `signal_rejected`
- `incomplete`

Fate trace нужен, чтобы оператор и будущие explain/journal surfaces могли видеть,
где сигнал был принят, ухудшен, заблокирован, подавлен или выведен в кандидаты.

Fate layer не создаёт:

- recommendation
- action preview
- execution intent
- order submit
- strategy auto-enable
- UI command path
- scanner worker
- ML decision

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-12. Explanation Inputs Model v1

Начиная с `v0.4.7`, intelligence получает read-only explanation-input layer
поверх `SignalFateTrace`.

Explanation inputs собирают explain-ready facts:

- `identity`
- `final_state`
- `stage`
- `score`
- `candidate`
- `blocker`
- `warning`

Explanation input packet выводит:

- `signal_id`
- `symbol`
- `venue`
- `timeframe`
- `final_state`
- `primary_reason_code`
- `facts`
- `blockers`
- `warnings`

Explanation inputs нужны, чтобы будущие explain/journal/replay surfaces могли показать,
почему сигнал появился, из каких фактов собран, почему стал visible/suppressed/blocked
и какие blockers/warnings участвовали в судьбе сигнала.

Explanation inputs layer не создаёт:

- recommendation
- action preview
- execution intent
- order submit
- strategy auto-enable
- UI command path
- scanner worker
- ML decision

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-13. Intelligence Audit Trail v1

Начиная с `v0.4.8`, intelligence получает read-only audit trail layer
поверх `SignalFateTrace` и `ExplanationInputsResult`.

Audit trail собирает audit-friendly records:

- `fate_trace`
- `explanation_inputs`
- `authority_boundary`

Audit record выводит:

- `audit_id`
- `record_kind`
- `signal_id`
- `stage`
- `status`
- `final_state`
- `input_summary`
- `output_summary`
- `primary_reason_code`
- `blockers`
- `warnings`

Audit trail нужен, чтобы будущие journal/replay/diagnostics surfaces могли проверить,
что пришло, какие этапы прошёл сигнал, какие blockers/warnings были зафиксированы
и почему весь intelligence path остался read-only.

Audit trail layer не создаёт:

- recommendation
- action preview
- execution intent
- order submit
- strategy auto-enable
- UI command path
- scanner worker
- ML decision

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-14. Ranked Opportunity Read Model v1

Начиная с `v0.4.9`, intelligence получает read-only ranked opportunity read model
поверх candidate, fate, explanation inputs и audit trail.

Ranked read model собирает operator-guidance rows:

- `priority`
- `review`
- `watch`
- `suppressed`
- `blocked`

Ranked item выводит:

- `item_id`
- `section`
- `candidate_id`
- `signal_id`
- `symbol`
- `venue`
- `timeframe`
- `score`
- `rank_bucket`
- `candidate_state`
- `visibility`
- `final_state`
- `primary_reason_code`
- `audit_record_count`
- `explanation_fact_count`
- `blockers`
- `warnings`

Ranked read model нужен, чтобы будущие operator/explain/journal surfaces могли показать,
какие candidates стоит смотреть первыми, какие подавлены и какие заблокированы,
не превращая список в рекомендацию или торговую команду.

Ranked read model layer не создаёт:

- recommendation
- action preview
- execution intent
- order submit
- strategy auto-enable
- UI command path
- scanner worker
- ML decision

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-15. Intelligence Diagnostics v1

Начиная с `v0.4.13`, intelligence получает read-only diagnostics layer
поверх ranked opportunity read model.

Diagnostics layer выводит operator-readable health summary:

- `health_status` = `green / yellow / red`
- `total_items`
- `section_counts`
- `visible_count`
- `suppressed_count`
- `blocked_count`
- `audit_record_total`
- `explanation_fact_total`
- `top_blockers`
- `top_warnings`

Diagnostics нужны, чтобы будущие cockpit/explain/journal surfaces могли показать,
здоров ли intelligence pipeline, где чаще возникают blockers/warnings и сколько
audit/explanation evidence собрано.

Diagnostics layer не создаёт:

- recommendation
- action preview
- execution intent
- order submit
- strategy auto-enable
- UI command path
- scanner worker
- ML decision

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-16. Compact Ranked Explain Surface v1

Начиная с `v0.4.18`, ranked opportunity read model может быть surfaced
во вкладке `Объяснение` как компактная read-only очередь внимания.

Этот surface показывает:

- статус очереди внимания
- section counts для `priority / review / watch / suppressed / blocked`
- первые ranked items в fixed-height panel
- primary reason code
- score / bucket / state context
- audit / explanation counts

Compact ranked surface нужен, чтобы оператор мог увидеть, есть ли уже
кандидаты внимания, не открывая отдельную top-level вкладку и не получая
торговую команду.

Compact ranked surface не создаёт:

- recommendation
- action preview
- execution intent
- order submit
- strategy auto-enable
- UI command path
- scanner worker
- ML decision

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-17. Intelligence Runtime Surface Boundary v1

Начиная с `v0.4.19`, runtime-facing intelligence surfaces должны собираться через
отдельную platform boundary-сборку, а не разрастать общий runtime assembler.

Минимальный набор surfaces:

- `ranked_opportunities`
- `intelligence_diagnostics`
- `signal_source_readiness`
- `market_context`

Boundary-сборка может агрегировать уже существующие read-only модели intelligence-layer,
но не может создавать новую торговую власть.

Она не создаёт:

- recommendation
- action preview
- execution intent
- order submit
- strategy auto-enable
- UI command path
- scanner worker
- signal ingestion runtime
- ML decision

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-18. Signal Source Readiness Surface v1

Начиная с `v0.4.21`, MONTRIX получает первый read-only
`signal_source_readiness` surface для будущих signal sources.

Этот surface показывает readiness по canonical source kinds:

- `market_derived`
- `strategy_derived`
- `indicator_derived`
- `operator_research`
- `external_reference`
- `external_intelligence`

Surface может показывать:

- `ready`
- `waiting`
- `blocked`
- `research_only`

и aggregated status:

- `ready`
- `partial`
- `degraded`
- `blocked`

Surface не создаёт:

- scanner worker
- signal ingestion runtime
- recommendation
- action preview
- execution intent
- order submit
- UI command path
- execution authority

Его цель — честно ответить оператору,
какие source classes вообще готовы к будущему signal runtime,
а какие пока только в foundation / waiting / blocked состоянии.

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-18-A. Signal Observation Runtime Skeleton v1

Начиная с `v0.4.23`, MONTRIX получает первый read-only
`signal_observation_runtime` layer для future signal observations.

Surface может показывать:

- canonical observation classes
- `skeleton_only / foundation_ready / waiting`
- next action truth для оператора

Surface не создаёт:

- scanner worker
- signal ingestion runtime
- recommendation
- action preview
- execution intent
- order submit
- UI command path
- execution authority

### II-18-B. External Intelligence Contour Foundation v1

Начиная с `v0.4.23`, MONTRIX может additionally surfaced
`external_intelligence_contour` как read-only future contour
для wallet/profile/user-flow intelligence.

Surface может показывать:

- source families
- contour status
- portability policy
- next action truth для оператора

Surface не создаёт final venue selection,
spot/perp decision, recommendation, action preview или execution authority.

### II-19. Market Context Layer v1

Начиная с `v0.4.22`, MONTRIX получает первый read-only
`market_context` layer для future signal sources.

Surface может показывать:

- `regime`
- `liquidity`
- `volatility`
- `spread`
- `24h change`
- `context_score`

Surface может различать:

- `ready`
- `degraded`
- `blocked`

Surface не создаёт:

- scanner worker
- signal ingestion runtime
- recommendation
- action preview
- execution intent
- order submit
- UI command path
- execution authority

Его цель — честно дать будущему signal/runtime слою
минимальный read-only context package о состоянии рынка
до появления scanner worker и signal observation runtime.

Обязательная no-authority семантика сохраняется:

- `authority = none`
- `execution_authority = none`

### II-19-A. Market Chart → Observation Explain Binding v1

Начиная с `v0.4.26`, intelligence/explain surface может показывать
read-only связь между активным chart surface и explain surface.

Binding может показывать:

- active symbol
- active timeframe
- candles status
- candle count
- last close
- candle range
- candle volume
- freshness/source label

Binding не создаёт:

- scanner worker
- signal ingestion runtime
- recommendation
- action preview
- execution intent
- order submit
- UI command path
- execution authority

Его задача — объяснить текущий market chart context,
а не превратить график в торговый сигнал.

### II-19-B. Signal Observation Intake Binding v1

Начиная с `v0.4.27`, intelligence layer получает bounded intake bridge:
один market-derived observation из текущего runtime market truth проходит через
`SignalIntakeService`.

Binding может показывать:

- primary symbol
- intake status
- accepted/rejected counters
- current intake read model
- blockers / warnings
- signal features: price, bid/ask, spread, 24h volume
- source label `SignalIntakeService`

Binding не создаёт:

- scanner worker
- market-wide signal ingestion runtime
- recommendation
- action preview
- execution intent
- order submit
- UI command path
- execution authority

Его задача — доказать, что market-derived observation может получить
typed intake fate, а не превратить observation в recommendation.

### II-19-C. Recommendation Contracts & 0.4.x Closure v1

Начиная с `v0.4.28`, intelligence layer фиксирует read-only recommendation context contract.

Contract может показывать:

- context kind
- allowed inputs
- forbidden outputs
- rule count
- source label
- authority = none

Contract не создаёт:

- recommendation order
- action preview
- execution intent
- order submit
- UI command path
- execution authority

Его задача — показать происхождение recommendation context,
а не превратить context в действие.

---

## III. Что intelligence не может делать

### III-1. Intelligence не открывает сделки напрямую
Intelligence не может:
- отправлять ордера на биржу
- bypass policy / risk / readiness
- создавать direct exchange submit path

### III-2. Recommendation не является приказом
Даже сильный recommendation не равен разрешённой сделке.

### III-3. Intelligence не может скрыто менять system authority
Запрещено:
- auto-enable strategy без канонического разрешения
- hidden parameter mutation execution-facing контуров
- hidden lifting of operator / safety boundaries
- auto-removal of stops / protections / blocks

### III-3-A. Adaptive autonomy не равна hidden authority
Начиная с `v0.4.12`, запрет на hidden authority не должен трактоваться как запрет
на зрелую явно включённую автономность.

Разрешённая в будущем adaptive autonomy может использовать intelligence для:

- выбора стратегии из каталога
- включения / отключения стратегии после gates
- изменения параметров автономной стратегии
- перераспределения капитала между autonomous strategies
- запуска auto-rollback к stable profile

Но только если это происходит через canonical autonomy authority:

- full autonomy включена отдельно от assistive mode
- strategy / policy / risk / readiness gates зелёные
- оператор видит active autonomy state
- каждый autonomy action попадает в audit / explain / journal
- Soft stop и Hard stop имеют абсолютный приоритет
- rollback profile доступен

Intelligence может обогащать adaptive decisioning,
но не может самостоятельно создавать hidden execution path.

### III-4. Intelligence не подменяет policy и risk
Policy и risk остаются отдельными canonical gates.

---

## IV. Архитектурная роль intelligence

Intelligence-layer находится между:
- market understanding
- signal generation
- opportunity evaluation
- operator explain needs
- execution-context enrichment

Но не является:
- final execution authority
- alternative policy engine
- hidden global decision-maker

Каноническая роль intelligence:

```text
market data / derived context
→ scanners / signal model
→ opportunity candidates
→ scoring / ranking / explanation inputs
→ decision pipeline enrichment
```

---