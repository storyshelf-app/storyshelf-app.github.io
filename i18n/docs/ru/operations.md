# Эксплуатация

## Резервные копии

Что важно:

| Путь | Зачем | Можно восстановить заново? |
|---|---|---|
| `data/library.db` | участники, книги (включая ручные правки), отзывы, избранное | **Нет, делайте копии** |
| `data/telegram.session` | вход бота | Да (бот войдёт заново сам) |
| `data/media/` | обложки и отрывки | Да (*Обработать заново*); загруженные обложки будут потеряны |

**Ночная копия (любой Docker-хост):**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

Скрипт записывает `library-YYYY-MM-DD.db` с помощью онлайн-копирования SQLite, поэтому файл согласован даже во время работы приложения. Затем копируйте `/opt/story-shelf/backups` **за пределы сервера и в зашифрованном виде**, например через restic в S3-совместимое хранилище. В копиях есть персональные данные и хеши паролей.

Скачать копию можно и в любой момент: **Управление → Обслуживание**.

**Восстановление**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## Обновление

Скрипт для Traefik: просто запустите его снова. Он загрузит код, пересоберёт образ (со свежими обновлениями безопасности базового образа) и перезапустит контейнер:

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose:

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

Схема базы данных создаётся и обновляется автоматически при запуске. Пересобирайте хотя бы раз в месяц, даже без изменений кода, чтобы базовый образ и ffmpeg получали исправления безопасности. Dependabot открывает pull requests для новых пакетов Python, базовых образов Docker и GitHub Actions.

## Мониторинг

- `GET /health` возвращает `{"ok": true}`. Направьте Uptime Kuma (или аналог) на `https://HOST/health`.
- У контейнера есть Docker `HEALTHCHECK`; `docker ps` показывает *healthy*.
- Логи: `docker logs -f story-shelf`. Неудачные входы и блокировки аккаунтов пишутся как предупреждения.
- **Управление → Обзор** показывает оповещения обо всём, что требует внимания.

## Решение проблем

| Симптом | Решение |
|---|---|
| Контейнер завершается с *SECRET_KEY must be set* | Задайте в `.env` `SECRET_KEY` длиной от 32 символов. |
| *Permission denied* для `/data` | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| Канал *Не подключено*: `ChannelPrivateError` / `ChannelInvalidError` | Бот не является администратором канала, или `TG_CHANNEL` указан неверно (должен начинаться с `-100`). Если каналов несколько, пропускаются только те, которые бот не может открыть; они перечислены в *Управление → Канал*. |
| Канал *Не подключено*: `ApiIdInvalidError` | Неверные `TG_API_ID`/`TG_API_HASH`. |
| Канал *Не подключено*: `AccessTokenInvalidError` | Неверный или отозванный токен бота. |
| Новые публикации не появляются | Проверьте *Управление → Канал*. Застряла очередь или публикация не обработалась? Нажмите *Проверить канал сейчас*. |
| *Открыть в Telegram* сообщает, что публикации нет | Участника нет в канале. Отправьте ему ссылку-приглашение. |
| Все вышли из системы | Изменился `SECRET_KEY`. |
| Единственный администратор не может войти | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`. Затем войдите и смените пароль. |
