# التشغيل

## النسخ الاحتياطية

ما يهم:

| المسار | السبب | يمكن إعادة بنائه؟ |
|---|---|---|
| `data/library.db` | الأعضاء، والكتب (بما فيها التعديلات اليدوية)، والمراجعات، والمفضلة | **لا، انسخه احتياطيًا** |
| `data/telegram.session` | تسجيل دخول البوت | نعم (يسجّل الدخول مجددًا تلقائيًا) |
| `data/media/` | الأغلفة والمقتطفات | نعم (*إعادة المعالجة*)؛ تضيع الأغلفة المرفوعة |

**نسخة احتياطية ليلية (أي خادم Docker):**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

يكتب هذا `library-YYYY-MM-DD.db` باستخدام النسخ الاحتياطي المباشر في SQLite، فتبقى النسخة متسقة حتى أثناء عمل التطبيق. ثم انسخ `/opt/story-shelf/backups` **إلى مكان خارجي ومشفّرًا**، مثلًا باستخدام restic إلى تخزين متوافق مع S3. تحتوي النسخ الاحتياطية على بيانات شخصية وتجزئات كلمات المرور.

يمكنك أيضًا تنزيل نسخة احتياطية في أي وقت من **الإدارة ← الصيانة**.

**الاستعادة**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## التحديث

سكربت Traefik: شغّله مرة أخرى. فهو يجلب الشيفرة، ويعيد البناء (مع أحدث تحديثات الأمان للصورة الأساسية)، ويعيد التشغيل:

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose:

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

يُنشأ مخطط قاعدة البيانات ويُحدَّث تلقائيًا عند التشغيل. أعد البناء مرة في الشهر على الأقل، حتى دون تغييرات في الشيفرة، لتحصل الصورة الأساسية وffmpeg على تصحيحات الأمان. يفتح Dependabot طلبات دمج لحزم Python الجديدة وصور Docker الأساسية وGitHub Actions.

## المراقبة

- يعيد `GET /health` القيمة `{"ok": true}`. وجّه Uptime Kuma (أو ما يشبهه) إلى `https://HOST/health`.
- للحاوية `HEALTHCHECK` في Docker؛ ويعرض `docker ps` الحالة *healthy*.
- السجلات: `docker logs -f story-shelf`. تُسجَّل محاولات الدخول الفاشلة وقفل الحسابات كتحذيرات.
- تعرض **الإدارة ← نظرة عامة** تنبيهات لكل ما يحتاج إلى انتباه.

## حل المشكلات

| العَرَض | الحل |
|---|---|
| تتوقف الحاوية مع *SECRET_KEY must be set* | ضع `SECRET_KEY` من 32 حرفًا أو أكثر في `.env`. |
| *Permission denied* على `/data` | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| القناة *غير متصل*: `ChannelPrivateError` / `ChannelInvalidError` | البوت ليس مسؤولًا في القناة، أو `TG_CHANNEL` غير صحيح (يجب أن يبدأ بـ `-100`). مع عدة قنوات، تُتخطى فقط القنوات التي لا يستطيع البوت فتحها؛ وتعرضها *الإدارة ← القناة*. |
| القناة *غير متصل*: `ApiIdInvalidError` | `TG_API_ID`/`TG_API_HASH` خاطئان. |
| القناة *غير متصل*: `AccessTokenInvalidError` | رمز البوت خاطئ أو أُلغي. |
| لا تظهر المنشورات الجديدة | تحقّق من *الإدارة ← القناة*. هل الطابور عالق أم فشل المنشور؟ انقر *فحص القناة الآن*. |
| يقول *فتح في Telegram* إن المنشور غير موجود | العضو ليس في القناة. أرسل إليه رابط الدعوة. |
| خرج الجميع من حساباتهم | تغيّر `SECRET_KEY`. |
| أنت المسؤول الوحيد ولا تستطيع الدخول | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`. ثم سجّل الدخول وغيّر كلمة المرور. |
