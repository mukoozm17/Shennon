# Discover — Gonic

Дата: 2026-12-23.

Цель исследования — восстановить техническую документацию системы Gonic.

## Исходный материал

- Локальный Git checkout: `../../gonic` относительно рабочей папки участника `mukoozm`.
- Репозиторий: `https://github.com/sentriz/gonic`.
- Версия исследованных исходников: `471e6f07375e8cffa547d2a8ff26a2364cff2e03` (HEAD при Discover).
- Учебный профиль: `educational`.
- Инвентаризация: 299 файлов Git, из них 84 Go-файла, включая 28 файлов `*_test.go`. Найдено 160 файлов внутри каталогов `testdata`. Отдельных файлов `.sql` не найдено; миграции и модели присутствуют в Go-коде.
- Использованы чтение файлов из Git HEAD и штатный CLI Discover. Сборка, исполнение сервера и тесты не запускались.

## Назначение системы и первичные сведения

Gonic предоставляет доступ к музыкальной коллекции через Subsonic API и веб-интерфейс администрирования. Начальные подтверждённые сведения и ссылки на зарегистрированные источники собраны в [статье Gonic](../wiki/systems/gonic.md).

## Карта источников

Пути в таблицах относятся к корню исследуемого репозитория. ID относятся к [реестру источников](../wiki/sources.json). Файлы без ID являются кандидатами для Ingest.

| Источник | Что исследовать | Состояние |
|---|---|---|
| `README.md`, `CHANGELOG.md` | Назначение, сценарии, параметры, изменения между версиями | README просмотрен, S-1; CHANGELOG — кандидат |
| `cmd/gonic/gonic.go` | Точка входа, конфигурация, создание зависимостей, HTTP-маршрутизация, фоновые задачи и завершение | Начальные сведения подтверждены, S-2 |
| `go.mod`, `go.sum`, `deps/deps.go`, `deps/deps_nowasm.go` | Версия Go, зависимости, варианты реализации драйверов и чтения тегов | go.mod просмотрен, S-5; остальные — кандидаты |
| `Dockerfile`, `contrib/config`, `contrib/gonic.service`, `contrib/gonic.sysusers`, `contrib/gonic.tmpfiles` | Сборка, среда выполнения, конфигурация и развёртывание | Dockerfile просмотрен, S-6; остальные — кандидаты |
| `db/db.go`, `db/migrations.go`, `db/migrations_old_models.go` | Модели, схема, индексы, миграции, ограничения данных | Начальные сведения подтверждены, S-3, S-4; старые модели — кандидат |
| `.github/workflows/test.yaml`, `.github/workflows/release.yaml`, `.github/workflows/nightly-release.yaml` | CI, тестирование, сборка выпусков | test.yaml просмотрен, S-7; остальные — кандидаты |
| `server/ctrlsubsonic/*_test.go`, `server/ctrlsubsonic/testdata/`, `server/ctrladmin/handlers_test.go` | Ожидаемые ответы API, ошибки, мутации, ограничения доступа | Кандидаты, тесты не исполнялись |
| `scanner/scanner_test.go`, `scanner/scanner_fuzz_test.go`, `scanner/scanner_benchmark_test.go`, `db/db_test.go`, `mockfs/mockfs.go` | Корректность сканирования, обработка файлов, миграции, тестовое окружение | Кандидаты |
| `transcode/transcode_test.go`, `jukebox/jukebox_test.go`, `playlist/playlist_test.go`, `podcast/podcast_test.go`, `lastfm/client_test.go`, `listenbrainz/listenbrainz_test.go` | Ожидаемое поведение функциональных модулей | Кандидаты |

## Кандидаты в компоненты и объекты знаний

По обнаруженным путям и связям в точке входа выделены следующие области для Ingest. Назначение в таблице — предмет проверки реализации. Наличие файла или импорта само по себе не подтверждает поведение в работающей системе.

| Область | Пути-кандидаты | Что установить |
|---|---|---|
| Запуск и конфигурация | `cmd/gonic/gonic.go`, `contrib/config` | Жизненный цикл, порядок конфигурации, HTTP/TLS, фоновые задачи |
| Subsonic API | `server/ctrlsubsonic/ctrl.go`, `server/ctrlsubsonic/handlers_*.go`, `server/ctrlsubsonic/params/params.go`, `server/ctrlsubsonic/spec/`, `server/ctrlsubsonic/specid/`, `server/ctrlsubsonic/specidpaths/` | Маршруты, аутентификация, параметры, ответы, идентификаторы, обработка ошибок |
| Веб-администрирование | `server/ctrladmin/ctrl.go`, `server/ctrladmin/handlers.go`, `server/ctrladmin/handlers_raw.go`, `server/ctrladmin/adminui/` | Сессии, роли, управление пользователями, настройками и сканированием |
| Хранилище данных | `db/db.go`, `db/migrations.go`, `db/migrations_old_models.go`, `deps/` | SQLite, модели, связи, транзакции, миграции, варианты драйверов |
| Сканирование библиотеки | `scanner/scanner.go`, `tags/tags.go`, `tags/taglib/taglib.go`, `tags/ffprobe/ffprobe.go`, `fileutil/fileutil.go`, `texttree/texttree.go` | Обход файлов, чтение метаданных, фильтры, обновление записей, удаление отсутствующих файлов |
| Аудиопотоки и кеш | `server/ctrlsubsonic/handlers_raw.go`, `server/ctrlsubsonic/handlers_transcode_extension.go`, `transcode/transcode.go`, `transcode/transcoder_ffmpeg.go`, `transcode/transcoder_caching.go`, `transcode/transcoder_none.go`, `cache/cache.go`, `imageutil/imageutil.go` | Стриминг, скачивание, обложки, форматы, запуск FFmpeg, жизненный цикл кеша |
| Плейлисты | `playlist/playlist.go`, `server/ctrlsubsonic/handlers_playlist.go` | Хранение M3U, чтение, изменение, права доступа |
| Подкасты | `podcast/podcast.go`, `server/ctrlsubsonic/handlers_podcast.go` | RSS, эпизоды, загрузка, очистка |
| Jukebox | `jukebox/jukebox.go`, `server/ctrlsubsonic/ctrl.go`, `server/ctrlsubsonic/handlers_common.go` | Управление воспроизведением на сервере и использование mpv |
| Внешние музыкальные сервисы | `lastfm/client.go`, `listenbrainz/listenbrainz.go`, `musicbrainz/musicbrainz.go`, `scrobble/scrobble.go`, `infocache/artistinfocache/artistinfocache.go`, `infocache/albuminfocache/albuminfocache.go` | Условия отправки истории прослушивания, получение метаданных, кеш, сетевые ошибки |
| Общие HTTP-функции | `handlerutil/handlerutil.go` | Middleware, CORS, логирование, обработка HTTP |

## План дальнейшего исследования (Ingest)

| Этап | Ограниченный объект и действия | Результат в Wiki / документации |
|---|---|---|
| 1 | Точка входа и конфигурация. Проследить запуск, создание зависимостей, сервер, фоновые задачи и остановку. | Статьи systems/ и architecture/, основа overview.md и architecture.md, фактические границы системы |
| 2 | Subsonic и административный HTTP-контроллеры. Сопоставить маршруты с обработчиками, схемами ответов, параметрами, доступом и тестами. | Статьи interfaces/ и components/, interfaces.md |
| 3 | SQLite и файловые данные. Изучить актуальные GORM-модели, всю последовательность миграций, связи и ограничения, M3U и данные кеша. | Статьи data/, data.md |
| 4 | Сканер и метаданные. Проследить входные каталоги, чтение тегов, обновление БД, полное и инкрементальное сканирование, ошибки. | Статьи components/ и processes/, часть processes.md |
| 5 | Потоковое воспроизведение и транскодирование. Проследить запрос на выдачу медиа, выбор формата, FFmpeg и управление кешем. | Статьи components/, interfaces/ и processes/, описание потокового сценария |
| 6 | Плейлисты, подкасты и jukebox. Исследовать каждый модуль отдельным объектом и сопоставить с HTTP-обработчиками. | Статьи components/, processes/ и data/, описание дополнительных сценариев |
| 7 | Last.fm, ListenBrainz, MusicBrainz. Проверить клиентские вызовы, условия отправки, обработку ответов и ошибок. | Статьи integrations/, границы и внешние связи |
| 8 | Сводное исследование. Проверить связи и терминологию, построить компонентную Mermaid-диаграмму, сопоставить покрытие с учебным профилем. | components.md, glossary.md, coverage.md, architecture.md с диаграммой и component-diagram.mmd |

Для каждого объекта зарегистрировать конкретные исходные файлы в `sources.json`, проверить соответствующие строки Git, сформулировать отдельные C-ID с обоснованными статусами и обновить ссылки индекса. После каждого блока выполнить Lint. При подготовке полного комплекта документации использовать Publish и Review.

## Пробелы и ограничения

- Не восстановлены полная схема БД, исчерпывающий список маршрутов и детальная архитектура компонентов.
- Не прочитаны все реализации, тесты и конфигурации. Файлы-кандидаты необходимо последовательно исследовать.
- Фактическое развёртывание, результаты тестов, производительность и доступность внешних сервисов UNKNOWN.
- README содержит заявленные функции. Их реализация и конкретные сценарии требуют сопоставления с кодом и тестами.
- Внешняя документация, указанная ссылками из README, пока не исследована; локального checkout достаточно для начала Ingest.

Первый объект следующего Ingest — жизненный цикл и архитектура приложения по `cmd/gonic/gonic.go`, конфигурации и контроллерам.
