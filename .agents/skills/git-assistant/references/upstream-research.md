# Исследование повторного использования
Дата: 2026-12-20. Исследованы доступные части SKILL.md и внутренние проектные материалы. Это не полный технический аудит сторонних репозиториев, их скрипты не запускались и не копировались.
| Источник | Вывод |
|---|---|
| https://github.com/addyosmani/agent-skills/blob/main/skills/git-workflow-and-versioning/SKILL.md (blob 29032bb413f69037f13a3a0c1b0ecea2336be514) | Использовать концепции атомарных коммитов и явного scope. Не навязывать feature branches и размер коммита студенту. |
| https://github.com/qubernetic/git-workflow-agent-skill/blob/main/SKILL.md (blob f41416c4bc89806a05db359da96e771b5b6fe765) | Важны дисциплина и разделение операций. Не переносить обязательные Gitflow/issue/PR и разрешение force-with-lease. |
| https://github.com/netresearch/git-workflow-skill | Найдено публичное описание; чтение SKILL.md через connector не удалось. Не использовать как доказательство реализации. |
| https://github.com/devlive-community/skills | Найдено описание commit skill; connector вернул 404 для конкретного файла. Не заимствовать неподтверждённый код. |
| Corebust — Git, hooks и параллельная работа агентов (2026-10-18, проектный документ) | Проверка staged snapshot, explicit paths, неявный push запрещён, не трогать чужие данные, остановка при конфликте. Документ — предложение; live hooks Corebust не проверены. |
| parallel-work v0.1 local pilot install prompt (2026-12-01, проектный документ) | Изоляция и fail-closed, проверки в disposable repo. Сам пакет и его live registry не интегрированы. Worktree отложен для продвинутого режима. |
| https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches | Принудительная защита основной ветки требует серверных ограничений; прямой push не совместим с гарантией per-folder ACL через CODEOWNERS. |

Собственные компоненты: русскоязычный каталог намерений, реестр участников, guard проверки путей/истории, адаптация под общий main, сценарии обучения. Без копирования сторонних текстов или кода. Внешние проекты сохраняют свои лицензии; это не их форк.
