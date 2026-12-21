# Намерения и маршрутизация
| Намерение | Русский запрос | Действие |
|---|---|---|
| STATUS | Что не сохранено? | status; различить staged, working, untracked, ahead |
| DIFF | Что я изменил? | diff и diff --cached по scope |
| HISTORY | Покажи историю документа | log -- path, show выбранного SHA |
| COMPARE | Сравни две версии | diff SHA1 SHA2 -- path |
| EXPLAIN | Что такое commit? | объяснение, никаких writes |
| COMMIT | Сохрани мою работу | commit-workflow, без push |
| PUSH | Отправь сохранённую работу | push-workflow, не stage незапрошенные файлы |
| SYNC | Получи последние изменения | sync-workflow, fetch и безопасная интеграция |
| INITIALIZE | Подключи меня к проекту | clone по student-guide; локальная привязка не требуется |
| RESTORE | Верни версию файла | recovery-workflow |
| RECOVER | Я потерял документ | recovery-workflow, сначала чтение |
| BRANCH_CREATE | Хочу попробовать другой вариант | branch-workflow |
| BRANCH_SWITCH | Вернись в main | branch-workflow |
| MERGE | Объедини варианты | branch/conflict workflow, согласовать ветки и изменения |
| CONFLICT_RESOLVE | Помоги разрешить конфликт | conflict-workflow, не выбирать ours/theirs вслепую |
| PREPARE_REVIEW | Подготовь к проверке | review-workflow; чтение/проверка, отправка только явно |
| DIAGNOSE | Почему не работает Git? | troubleshooting |

В одном запросе возможно несколько намерений. Составить последовательность, не расширяя scope. «Сохрани и отправь» — COMMIT и PUSH. «Закончил работу» — STATUS, не автопубликация. «Начинаю работу» — STATUS и предложение SYNC; «Подготовь проект, получи последние изменения» — SYNC. При неизвестной цели задать один вопрос. Не выдавать команду за исполненную.
