# Операции
Карпати: Ingest, Query, Lint. Наши расширения: Bootstrap, Discover, Update, Publish, Review.

- [bootstrap](bootstrap.md)
- [discover](discover.md)
- [ingest](ingest.md)
- [query](query.md)
- [lint](lint.md)
- [update](update.md)
- [publish](publish.md)
- [review](review.md)

Bootstrap → Discover → Ingest ↔ Query → Lint → Publish → Review. Update возвращает затронутые знания на Ingest/Lint. Query не изменяет состояние.
