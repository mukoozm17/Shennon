# Engineering LLM Wiki — Shennon 0.2.0-draft
Учебная база знаний для восстановления документации. Общий инструментарий лежит здесь. Статьи каждого студента — в `<участник>/LLM-wiki/`.

## Как работать
Открой Codex в своей папке. Используй `$wiki-bootstrap`, `$wiki-discover`, `$wiki-ingest`, `$wiki-query`, `$wiki-lint`, `$wiki-update`, `$wiki-publish`, `$wiki-review`. Укажи путь к источникам и цель исследования обычным языком. GitHub не нужен для локальной работы. Учебный профиль определяется по рабочей папке; вручную выбирать его не требуется. Первичные источники не изменяются.

LLM исследует, пишет статьи, отвечает на вопросы и составляет документы. Python проверяет структуру, ссылки, существование доказательств, полноту набора документов и состояние черновика. Он не проверяет смысл сам по себе. Ingest, Query, Update и Review — Skills, а не одноимённые CLI-команды; Update использует impact и mark-stale, Review — review-check.

## CLI для агента
Из корня проекта: `python3 LLM-wiki/scripts/wiki.py bootstrap --workspace <id>`. Если запущен из личной папки, указывать --workspace необязательно (используй абсолютный путь к wiki.py). Discover: `discover --source-root <путь>`; Git HEAD определяется автоматически. Lint: `lint --source-root <путь>`. Publish: `publish --source-root <путь> --release draft-001`. После редактирования черновика — `manifest`, затем `publish-check` с теми же аргументами. Review: `review-check`. Update: `impact` и `mark-stale --old <commit> --source-root <путь>`. Для нескольких источников lint/publish используют повторяемый `--source REPO=PATH`.

В учебном профиле восемь обязательных документов. Если сведений недостаточно, в черновике указано MISSING_EVIDENCE и manifest сообщает missing_outputs (для диаграммы — missing_artifacts); это не готовый результат. UML создаёт LLM, проверка рендера зависит от доступности PlantUML. Проверка записи ревью не доказывает смысл и независимость: их проверяет преподаватель. Git SHA и хеши остаются внутренними механизмами проверки, студент не ведёт их вручную.

## Материалы
[Модель знаний](SCHEMA.md) · [Процессы](processes/README.md) · [Учебная конфигурация](profiles/educational.json) · [Шаблоны](templates/README.md) · [Приёмка](ACCEPTANCE.md) · [Примеры](examples/README.md) · [Источники](upstream/SOURCES.md).

Git Assistant используется для обычного commit/push по запросу. Publish Wiki — локальный черновик, не публикация в GitHub.
