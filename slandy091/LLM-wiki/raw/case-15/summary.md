# Кейс №15. Сканирование в Gonic

Срез от 25 декабря 2026 года. [Манифест](manifest.json) фиксирует выборку, версии и SHA-256. [Разбор расхождений](../../wiki/questions/scan-issues.md).

## Код, README и тесты

Ссылки закреплены за коммитом `471e6f07375e8cffa547d2a8ff26a2364cff2e03`. В манифесте указаны строки и контрольные суммы целых Git-файлов. CHANGELOG и version.txt дают контекст версии. Исходный код не дублируется.

| ID | Файл | Строки | Содержание |
|---|---|---|---|
| S-1 | [README.md](https://github.com/sentriz/gonic/blob/471e6f07375e8cffa547d2a8ff26a2364cff2e03/README.md) | 64-68 | Запуск при старте, интервал, наблюдение за файлами и доступ через API. |
| S-2 | [cmd/gonic/gonic.go](https://github.com/sentriz/gonic/blob/471e6f07375e8cffa547d2a8ff26a2364cff2e03/cmd/gonic/gonic.go) | 76,281,360-366,470-481,499-510 | Передача флага контроллеру и запуск фоновых задач. |
| S-3 | [scanner/scanner.go](https://github.com/sentriz/gonic/blob/471e6f07375e8cffa547d2a8ff26a2364cff2e03/scanner/scanner.go) | 33,69-81,124-128,152-210,313-316,394-415 | Занятость сканера, пакетная обработка событий, ошибки чтения тегов. |
| S-8 | [server/ctrlsubsonic/handlers_common.go](https://github.com/sentriz/gonic/blob/471e6f07375e8cffa547d2a8ff26a2364cff2e03/server/ctrlsubsonic/handlers_common.go) | 150-160 | Проверка роли и фоновый запуск startScan. |
| S-15 | [scanner/scanner_test.go](https://github.com/sentriz/gonic/blob/471e6f07375e8cffa547d2a8ff26a2364cff2e03/scanner/scanner_test.go) | 926-961 | TestTagErrors моделирует две ошибки тегов и повторный проход. |
| S-24 | [server/ctrlsubsonic/handlers_common_test.go](https://github.com/sentriz/gonic/blob/471e6f07375e8cffa547d2a8ff26a2364cff2e03/server/ctrlsubsonic/handlers_common_test.go) | 107-145 | TestStartScan проверяет права при уже занятом сканере. |
| S-25 | [CHANGELOG.md](https://github.com/sentriz/gonic/blob/471e6f07375e8cffa547d2a8ff26a2364cff2e03/CHANGELOG.md) | 71 | История ограничения startScan для обычных пользователей. |
| S-26 | [version.txt](https://github.com/sentriz/gonic/blob/471e6f07375e8cffa547d2a8ff26a2364cff2e03/version.txt) | 1 | Строка версии для сравнения с сообщением о Windows. |

## Issues

Карточки содержат метаданные и пересказ исходного сообщения и каждого комментария. Адреса запросов и данные авторизации исключены. SHA-256 относится к локальной карточке. Статус отражает дату среза.

### [GH-723](issues/GH-723.json) · [GitHub](https://github.com/sentriz/gonic/issues/723) · closed

Автор связывает потерю доступа обычного пользователя к запуску сканирования с изменением 2376c61. Предлагает вернуть прежнее поведение через параметр, изменение прав или откат. Имя --allow-scanning приведено как пример.
- [Комментарий 1](https://github.com/sentriz/gonic/issues/723#issuecomment-5359926551) — Ограничение объясняют риском перегрузки сервера. Допускают отдельную настройку.
- [Комментарий 2](https://github.com/sentriz/gonic/issues/723#issuecomment-5359969974) — Предложена полная модель разрешений.
- [Комментарий 3](https://github.com/sentriz/gonic/issues/723#issuecomment-5360718411) — Автор предлагает подготовить патч с параметром запуска.
- [Комментарий 4](https://github.com/sentriz/gonic/issues/723#issuecomment-6606683131) — Благодарность участнику без технических подробностей.

### [GH-768](issues/GH-768.json) · [GitHub](https://github.com/sentriz/gonic/issues/768) · closed

По сообщению автора, сканирование из веб-интерфейса пропускает каталог целиком при наличии пустого или повреждённого файла M4A. Неподдерживаемое расширение в примере такого эффекта не даёт. В примере имени есть пробел после точки. Версия и реализация чтения тегов не названы.

### [GH-816](issues/GH-816.json) · [GitHub](https://github.com/sentriz/gonic/issues/816) · open

Windows 22H2, Gonic 0.23.0 от 22.10.2026, включены сканирование при старте, интервал 60 минут и watcher. После копирования MP3 клиент Symfonium не видит новых файлов. В журнале ежечасно повторяется already scanning. После перезапуска файлы появились.
- [Комментарий 1](https://github.com/sentriz/gonic/issues/816#issuecomment-7999961470) — Участник предлагает убрать watcher, оставить таймер и проверить добавление альбома. Рекомендует проверить наличие парных сообщений начала и завершения. Проблему не воспроизводил. Указал на чувствительные данные в журнале.
- [Комментарий 2](https://github.com/sentriz/gonic/issues/816#issuecomment-8026216721) — Автор сообщил, что выключил watcher и переименовал три файла без изменения тегов. По его журналу плановый проход завершился с тремя удалёнными и тремя добавленными треками без ошибок. Подозревает watcher. Действие отличается от исходного копирования.
