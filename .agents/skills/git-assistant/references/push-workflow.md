# push-workflow

Убедись, что нужные файлы закоммичены. При явном запросе отправки синхронизируй main через `git_guard.py sync`, затем `git push origin main`. No-op штатный. При non-fast-forward повтори fetch/план один раз, при конфликте сохрани состояние. Не force push.
