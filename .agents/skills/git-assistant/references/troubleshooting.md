# Диагностика
- non-fast-forward: fetch, plan-sync, объяснить ahead/behind; не force.
- authentication/403: проверить правильный SSH alias и GitHub логин (`ssh -T git@<approved-alias>`), приглашение в проект; не печатать ключи или токены. Не переустанавливать ключи автоматически.
- unknown identity: администратор проверяет реестр, затем bind. Git author не доказывает учётную запись.
- hook failure: прочитать безопасный вывод, определить путь/коммит, исправлять только по разрешению; не `--no-verify`.
- index.lock: проверить, нет ли действующего процесса, не удалять lock автоматически.
- missing source/remote: сообщить BLOCKED, не менять origin самостоятельно.
- detached HEAD / ongoing merge: status, сохранить работу, согласовать восстановление.
- GitHub Actions fail: это уже опубликованный commit; доложить владельцу, не переписывать историю.
