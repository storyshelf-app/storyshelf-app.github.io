# آپریشنز

## بیک اپ

کیا اہم ہے:

| راستہ | کیوں | دوبارہ بن سکتا ہے؟ |
|---|---|---|
| `data/library.db` | اراکین، کتابیں (بشمول دستی تبدیلیاں)، تبصرے، پسندیدہ | **نہیں، اس کا بیک اپ لیں** |
| `data/telegram.session` | بوٹ کا لاگ اِن | ہاں (خود دوبارہ لاگ اِن ہو جاتا ہے) |
| `data/media/` | کورز اور جھلکیاں | ہاں (*دوبارہ پروسیس کریں*)؛ اپ لوڈ کیے گئے کورز ضائع ہو جاتے ہیں |

**رات کا بیک اپ (کوئی بھی Docker ہوسٹ):**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

یہ SQLite کے آن لائن بیک اپ سے `library-YYYY-MM-DD.db` لکھتا ہے، اس لیے ایپ چلتے ہوئے بھی یہ درست رہتا ہے۔ پھر `/opt/story-shelf/backups` کو **سرور سے باہر اور خفیہ کر کے** کاپی کریں، مثلاً restic سے S3 کے موافق اسٹوریج میں۔ بیک اپ میں ذاتی معلومات اور پاس ورڈ ہیش ہوتے ہیں۔

آپ **انتظام ← دیکھ بھال** سے کسی بھی وقت بیک اپ ڈاؤن لوڈ بھی کر سکتے ہیں۔

**بحال کرنا**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## اپ ڈیٹ کرنا

Traefik اسکرپٹ: اسے دوبارہ چلائیں۔ یہ کوڈ لیتا ہے، دوبارہ بناتا ہے (بیس امیج کی تازہ حفاظتی اپ ڈیٹس کے ساتھ) اور دوبارہ شروع کرتا ہے:

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose:

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

ڈیٹا بیس کا اسکیما شروع ہوتے وقت خود بنتا اور اپ گریڈ ہوتا ہے۔ کوڈ میں تبدیلی نہ ہو تب بھی کم از کم مہینے میں ایک بار دوبارہ بنائیں، تاکہ بیس امیج اور ffmpeg کو حفاظتی پیچ مل سکیں۔ Dependabot نئے Python پیکجز، Docker بیس امیجز اور GitHub Actions کے لیے pull requests کھولتا ہے۔

## نگرانی

- `GET /health` جواب میں `{"ok": true}` دیتا ہے۔ Uptime Kuma (یا اس جیسا) `https://HOST/health` پر لگائیں۔
- کنٹینر میں Docker کا `HEALTHCHECK` ہے؛ `docker ps` میں *healthy* نظر آتا ہے۔
- لاگز: `docker logs -f story-shelf`۔ ناکام لاگ اِن اور اکاؤنٹ لاک تنبیہ کے طور پر لکھے جاتے ہیں۔
- **انتظام ← جائزہ** ہر اس چیز کی اطلاع دکھاتا ہے جس پر توجہ چاہیے۔

## مسائل کا حل

| علامت | حل |
|---|---|
| کنٹینر *SECRET_KEY must be set* کے ساتھ بند ہو جاتا ہے | `.env` میں 32+ حروف کا `SECRET_KEY` لکھیں۔ |
| `/data` پر *Permission denied* | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| چینل *منسلک نہیں*: `ChannelPrivateError` / `ChannelInvalidError` | بوٹ چینل کا منتظم نہیں، یا `TG_CHANNEL` غلط ہے (`-100` سے شروع ہونا چاہیے)۔ کئی چینلز ہوں تو صرف وہ چھوڑے جاتے ہیں جنہیں بوٹ کھول نہیں سکتا؛ *انتظام ← چینل* میں ان کی فہرست ہے۔ |
| چینل *منسلک نہیں*: `ApiIdInvalidError` | غلط `TG_API_ID`/`TG_API_HASH`۔ |
| چینل *منسلک نہیں*: `AccessTokenInvalidError` | بوٹ ٹوکن غلط ہے یا منسوخ ہو چکا ہے۔ |
| نئی پوسٹس نظر نہیں آتیں | *انتظام ← چینل* دیکھیں۔ کیا قطار اٹکی ہوئی ہے یا پوسٹ ناکام ہوئی؟ *ابھی چینل اسکین کریں* پر کلک کریں۔ |
| *Telegram میں کھولیں* کہتا ہے کہ پوسٹ موجود نہیں | رکن چینل میں نہیں ہے۔ انہیں دعوتی لنک بھیجیں۔ |
| سب لاگ آؤٹ ہو گئے | `SECRET_KEY` بدل گیا ہے۔ |
| واحد منتظم ہوتے ہوئے باہر بند ہو گئے | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`۔ پھر لاگ اِن کر کے اسے بدل دیں۔ |
