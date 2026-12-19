# 運用

## バックアップ

大切なもの：

| パス | 理由 | 作り直せる？ |
|---|---|---|
| `data/library.db` | メンバー、本（手動での編集を含む）、レビュー、お気に入り | **いいえ。必ずバックアップを** |
| `data/telegram.session` | ボットのログイン | はい（自動で再ログイン） |
| `data/media/` | 表紙と試聴 | はい（*再処理*）。アップロードした表紙は失われます |

**毎晩のバックアップ（どのDockerホストでも）：**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

SQLiteのオンラインバックアップで `library-YYYY-MM-DD.db` を書き出すので、アプリの動作中でも整合性が保たれます。そのあと `/opt/story-shelf/backups` を**別の場所に、暗号化して**コピーしてください。たとえばresticでS3互換ストレージへ。バックアップには個人情報とパスワードのハッシュが含まれます。

**管理 → メンテナンス**からいつでもバックアップをダウンロードすることもできます。

**復元**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## 更新

Traefikスクリプト：もう一度実行するだけです。コードを取得し、（ベースイメージの最新のセキュリティ更新を含めて）再ビルドし、再起動します：

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose：

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

データベースのスキーマは起動時に自動で作成・更新されます。コードの変更がなくても、ベースイメージとffmpegにセキュリティパッチが入るよう、少なくとも月に一度は再ビルドしてください。Dependabotが、新しいPythonパッケージ、Dockerベースイメージ、GitHub Actionsのプルリクエストを作成します。

## 監視

- `GET /health` は `{"ok": true}` を返します。Uptime Kuma（または同様のもの）で `https://HOST/health` を監視してください。
- コンテナにはDockerの `HEALTHCHECK` があり、`docker ps` に *healthy* と表示されます。
- ログ：`docker logs -f story-shelf`。ログインの失敗とアカウントのロックは警告として記録されます。
- **管理 → 概要**に、対応が必要なものの通知が表示されます。

## トラブルシューティング

| 症状 | 対処 |
|---|---|
| コンテナが *SECRET_KEY must be set* で終了する | `.env` に32文字以上の `SECRET_KEY` を設定します。 |
| `/data` で *Permission denied* | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| チャンネルが*未接続*：`ChannelPrivateError` / `ChannelInvalidError` | ボットがチャンネルの管理者でないか、`TG_CHANNEL` が間違っています（`-100` で始まる必要があります）。チャンネルが複数ある場合、ボットが開けないものだけがスキップされます。*管理 → チャンネル*に一覧が出ます。 |
| チャンネルが*未接続*：`ApiIdInvalidError` | `TG_API_ID`/`TG_API_HASH` が間違っています。 |
| チャンネルが*未接続*：`AccessTokenInvalidError` | ボットトークンが間違っているか、取り消されています。 |
| 新しい投稿が表示されない | *管理 → チャンネル*を確認します。キューが止まっているか、投稿の処理に失敗していませんか？ *今すぐチャンネルをスキャン*をクリックします。 |
| *Telegram で開く*で投稿が存在しないと表示される | そのメンバーがチャンネルに参加していません。招待リンクを送ってください。 |
| 全員がログアウトされた | `SECRET_KEY` が変わりました。 |
| 唯一の管理者なのにロックされた | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`。そのあとログインしてパスワードを変更します。 |
