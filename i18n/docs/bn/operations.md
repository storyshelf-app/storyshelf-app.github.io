# পরিচালনা

## ব্যাকআপ

যা গুরুত্বপূর্ণ:

| পাথ | কেন | আবার তৈরি করা যায়? |
|---|---|---|
| `data/library.db` | সদস্য, বই (হাতে করা পরিবর্তনসহ), পর্যালোচনা, প্রিয় | **না, ব্যাকআপ রাখুন** |
| `data/telegram.session` | বটের লগইন | হ্যাঁ (নিজে থেকে আবার লগইন করে) |
| `data/media/` | প্রচ্ছদ ও নমুনা | হ্যাঁ (*আবার প্রসেস করুন*); আপলোড করা প্রচ্ছদ হারিয়ে যায় |

**রাতের ব্যাকআপ (যেকোনো Docker হোস্ট):**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

এটি SQLite-এর অনলাইন ব্যাকআপ দিয়ে `library-YYYY-MM-DD.db` লেখে, তাই অ্যাপ চলার সময়েও এটি সামঞ্জস্যপূর্ণ থাকে। তারপর `/opt/story-shelf/backups` **সার্ভারের বাইরে ও এনক্রিপ্ট করে** কপি করুন, যেমন restic দিয়ে S3-সামঞ্জস্যপূর্ণ স্টোরেজে। ব্যাকআপে ব্যক্তিগত তথ্য ও পাসওয়ার্ড হ্যাশ থাকে।

**অ্যাডমিন → রক্ষণাবেক্ষণ** থেকে যেকোনো সময় ব্যাকআপ ডাউনলোডও করতে পারেন।

**পুনরুদ্ধার**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## হালনাগাদ

Traefik স্ক্রিপ্ট: আবার চালান। এটি কোড আনে, নতুন করে বিল্ড করে (বেস ইমেজের সাম্প্রতিক নিরাপত্তা হালনাগাদসহ) এবং আবার চালু করে:

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose:

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

ডেটাবেসের স্কিমা চালু হওয়ার সময় নিজে থেকে তৈরি ও হালনাগাদ হয়। কোডে পরিবর্তন না থাকলেও অন্তত মাসে একবার নতুন করে বিল্ড করুন, যাতে বেস ইমেজ ও ffmpeg নিরাপত্তা প্যাচ পায়। Dependabot নতুন Python প্যাকেজ, Docker বেস ইমেজ ও GitHub Actions-এর জন্য pull request খোলে।

## নজরদারি

- `GET /health` উত্তরে `{"ok": true}` দেয়। Uptime Kuma (বা এমন কিছু) দিয়ে `https://HOST/health` নজরে রাখুন।
- কন্টেইনারে Docker-এর `HEALTHCHECK` আছে; `docker ps` *healthy* দেখায়।
- লগ: `docker logs -f story-shelf`। ব্যর্থ লগইন ও অ্যাকাউন্ট লক সতর্কবার্তা হিসেবে লেখা হয়।
- **অ্যাডমিন → সারসংক্ষেপ** মনোযোগ দরকার এমন সবকিছুর সতর্কবার্তা দেখায়।

## সমস্যা সমাধান

| লক্ষণ | সমাধান |
|---|---|
| কন্টেইনার *SECRET_KEY must be set* দেখিয়ে বন্ধ হয় | `.env`-এ ৩২+ অক্ষরের `SECRET_KEY` দিন। |
| `/data`-তে *Permission denied* | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| চ্যানেল *সংযুক্ত নয়*: `ChannelPrivateError` / `ChannelInvalidError` | বট চ্যানেলের অ্যাডমিন নয়, অথবা `TG_CHANNEL` ভুল (`-100` দিয়ে শুরু হতে হবে)। একাধিক চ্যানেল থাকলে শুধু যেগুলো বট খুলতে পারে না সেগুলো বাদ যায়; *অ্যাডমিন → চ্যানেল* সেগুলোর তালিকা দেখায়। |
| চ্যানেল *সংযুক্ত নয়*: `ApiIdInvalidError` | ভুল `TG_API_ID`/`TG_API_HASH`। |
| চ্যানেল *সংযুক্ত নয়*: `AccessTokenInvalidError` | ভুল বা বাতিল করা বট টোকেন। |
| নতুন পোস্ট দেখা যাচ্ছে না | *অ্যাডমিন → চ্যানেল* দেখুন। সারি আটকে আছে, নাকি পোস্ট ব্যর্থ হয়েছে? *এখনই চ্যানেল স্ক্যান করুন* ক্লিক করুন। |
| *Telegram-এ খুলুন* বলে পোস্টটি নেই | সদস্য চ্যানেলে নেই। তাঁকে আমন্ত্রণ লিংক পাঠান। |
| সবাই সাইন আউট হয়ে গেছেন | `SECRET_KEY` বদলে গেছে। |
| একমাত্র প্রশাসক হয়েও বাইরে আটকে গেছেন | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`। তারপর সাইন ইন করে পাসওয়ার্ড বদলান। |
