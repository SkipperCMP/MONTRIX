# runtime_data

Статус: operational artifact zone  
Тип: runtime / local artifacts  
Канонический смысл: локальный слой runtime-артефактов MONTRIX

---

## Назначение

`runtime_data/` существует как каноническая зона для runtime-артефактов, которые не являются:
- source-of-truth кода,
- каноническими документами,
- доменной бизнес-логикой.

Это место для будущих и текущих operational artifacts, связанных с:
- snapshots
- events
- replays
- logs
- cache

---

## Подкаталоги

- `runtime_data/snapshots/` — snapshot/status artifacts
- `runtime_data/events/` — event spine exports / local event artifacts
- `runtime_data/replays/` — replay / incident artifacts
- `runtime_data/logs/` — runtime logs
- `runtime_data/cache/` — локальные технические runtime-cache данные

---

## Правила

- `runtime_data/` не является каноном проектного смысла
- содержимое `runtime_data/` не подменяет `docs/` и `README.md`
- UI не должен становиться source of truth из-за наличия runtime artifacts
- runtime artifacts могут быть очищаемыми, заменяемыми и environment-specific
- структура `runtime_data/` существует как архитектурно допустимая runtime-зона, а не как новый источник authority