# 运维

## 备份

重要的内容：

| 路径 | 原因 | 能否重建？ |
|---|---|---|
| `data/library.db` | 成员、图书（包括手动修改）、评价、收藏 | **不能，务必备份** |
| `data/telegram.session` | 机器人登录 | 能（会自动重新登录） |
| `data/media/` | 封面和试听 | 能（*重新处理*）；上传的封面会丢失 |

**每晚备份（任何 Docker 主机）：**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

它用 SQLite 的在线备份写出 `library-YYYY-MM-DD.db`，因此即使应用正在运行，备份也是一致的。然后把 `/opt/story-shelf/backups` **加密后复制到异地**，例如用 restic 复制到兼容 S3 的存储。备份中含有个人数据和密码哈希。

你也可以随时在 **管理 → 维护** 中下载备份。

**恢复**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## 更新

Traefik 脚本：再运行一次即可。它会拉取代码、重新构建（包含基础镜像最新的安全更新）并重启：

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose：

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

数据库结构会在启动时自动创建和升级。即使代码没有变化，也请至少每月重新构建一次，让基础镜像和 ffmpeg 获得安全补丁。Dependabot 会为新的 Python 包、Docker 基础镜像和 GitHub Actions 打开拉取请求。

## 监控

- `GET /health` 返回 `{"ok": true}`。用 Uptime Kuma（或类似工具）监控 `https://HOST/health`。
- 容器带有 Docker `HEALTHCHECK`；`docker ps` 会显示 *healthy*。
- 日志：`docker logs -f story-shelf`。登录失败和账户锁定会记录为警告。
- **管理 → 概览** 会对所有需要处理的事项显示提醒。

## 故障排除

| 现象 | 解决办法 |
|---|---|
| 容器退出并提示 *SECRET_KEY must be set* | 在 `.env` 中设置 32 个字符以上的 `SECRET_KEY`。 |
| `/data` 提示 *Permission denied* | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| 频道*未连接*：`ChannelPrivateError` / `ChannelInvalidError` | 机器人不是频道管理员，或 `TG_CHANNEL` 不正确（必须以 `-100` 开头）。有多个频道时，只会跳过机器人打不开的频道；*管理 → 频道* 会列出它们。 |
| 频道*未连接*：`ApiIdInvalidError` | `TG_API_ID`/`TG_API_HASH` 不正确。 |
| 频道*未连接*：`AccessTokenInvalidError` | 机器人令牌错误或已被撤销。 |
| 新帖子没有出现 | 查看 *管理 → 频道*。队列卡住了，还是帖子处理失败？点击 *立即扫描频道*。 |
| *在 Telegram 中打开* 提示帖子不存在 | 该成员不在频道中。把邀请链接发给他。 |
| 所有人都被登出了 | `SECRET_KEY` 变了。 |
| 唯一的管理员被锁在外面 | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`。然后登录并修改密码。 |
