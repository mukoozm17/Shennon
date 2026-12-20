# Engineering LLM Wiki — Shennon
Версия 0.1.0-draft. Учебная реализация паттерна Андрея Карпати для восстановления документации информационных систем. Общее ядро и два профиля; не два независимых продукта.

## Быстрый старт
1. Открыть корень Shennon в Codex. Прочитать корневой AGENTS.md, эту страницу, SCHEMA.md и профиль. Установить участника и разрешённую область записи; исходники исследуемой системы доступны только для чтения.
2. Вызвать `$wiki-bootstrap`, затем `$wiki-discover` с путём к отдельному checkout исследуемого проекта и SHA. Использовать `$wiki-ingest` для ограниченных объектов. Не исполнять исследуемый код.
3. `$wiki-query` отвечает с доказательствами и не пишет. `$wiki-lint` проверяет Wiki. `$wiki-update` выявляет последствия изменений. `$wiki-publish` формирует черновик документации. `$wiki-review` проводит независимое ревью.
4. Все записи только в `<участник>/LLM-wiki/`. `LLM-wiki/` в корне — общий инструментарий, не коллективная база результатов.

## CLI (Python 3.10+, Git; без внешних библиотек)
Из корня Shennon, после проверки полномочий:
```
python3 LLM-wiki/scripts/wiki.py bootstrap --workspace serge
python3 LLM-wiki/scripts/wiki.py discover --workspace serge --source-root /path/to/source --commit <SHA>
python3 LLM-wiki/scripts/wiki.py lint --workspace serge --source-root /path/to/source
python3 LLM-wiki/scripts/wiki.py publish --workspace serge --source-root /path/to/source --release draft-001
python3 LLM-wiki/scripts/wiki.py manifest --workspace serge --source-root /path/to/source --release draft-001
python3 LLM-wiki/scripts/wiki.py publish-check --workspace serge --source-root /path/to/source --release draft-001
python3 LLM-wiki/scripts/wiki.py impact --workspace serge --source-root /path/to/source --old <SHA> --new <SHA>
python3 -m unittest discover -s LLM-wiki/tests -v
```
CLI не удостоверяет личность; проверка полномочий обязательна для агента. Discover/impact печатают JSON и не изменяют знания. Для нескольких checkout используйте повторяемый `--source REPO=PATH` (REPO — точное поле repo в реестре). `--source-root` допустим только при одном репозитории. Публикация создаёт новый локальный черновик и не выполняет push, merge или внешнюю публикацию. Для расширенных документов и UML агент использует шаблоны и манифест; проверка структуры не заменяет семантическое ревью.

## Материалы
- [Модель знаний](SCHEMA.md), [операции](processes/README.md), [шаблоны](templates/README.md)
- [Учебный профиль](profiles/educational.json), [профессиональный профиль](../serge/LLM-wiki/profile.json)
- [Учебная программа](methodology/CURRICULUM.md), [пример](examples/README.md), [приёмка](ACCEPTANCE.md)
- [Источники и повторное использование](upstream/SOURCES.md)

Shennon публичен. Не сохранять здесь закрытые корпоративные данные, секреты, внутренние адреса и исходники. Профессиональная конфигурация переносима в отдельный разрешённый репозиторий. Графовая БД, RAG/MCP, автоматическое развитие Skills и коллективная интеграция Wiki — последующие расширения, не реализованы в 0.1.


<!-- engineering-git-integration:start -->
## Интеграция с Git Assistant
Перед изменяющими CLI-операциями bootstrap, publish, manifest участник должен один раз привязать свой аккаунт через `.agents/skills/git-assistant/scripts/git_guard.py bind --participant <id>`. Wiki получает допустимые участники и workspace из `access-control/participants.json`. Локальная привязка не является технической ACL. Для Git-операций используй общий Skill `git-assistant` и корневой AGENTS.md. Publish создаёт черновик, commit сохраняет локально, push отправляет только по явному запросу. Чтение и проверки Wiki не требуют привязки. Не изменять исходники исследуемого проекта.
<!-- engineering-git-integration:end -->
