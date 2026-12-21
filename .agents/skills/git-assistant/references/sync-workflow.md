# sync-workflow

Из корня репозитория запусти `python3 .agents/skills/git-assistant/scripts/git_guard.py sync`. Fetch, fast-forward, merge непересекающихся коммитов выполняются по одному запросу. При STOP_PRESERVE_WORK сначала сохрани нужную работу по указанию пользователя; при STOP_OVERLAP_REVIEW покажи пересекающиеся пути. Не сбрасывай историю. При конфликте остановись и разбери его. Sync не отправляет коммиты.
