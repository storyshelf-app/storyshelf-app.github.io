# संचालन

## बैकअप

क्या ज़रूरी है:

| पाथ | क्यों | दोबारा बन सकता है? |
|---|---|---|
| `data/library.db` | सदस्य, किताबें (हाथ से किए बदलाव सहित), समीक्षाएँ, पसंदीदा | **नहीं, इसका बैकअप लें** |
| `data/telegram.session` | बॉट का लॉगिन | हाँ (अपने-आप फिर लॉगिन करता है) |
| `data/media/` | कवर और झलकियाँ | हाँ (*फिर से प्रोसेस करें*); अपलोड किए कवर खो जाते हैं |

**रात का बैकअप (कोई भी Docker होस्ट):**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

यह SQLite के ऑनलाइन बैकअप से `library-YYYY-MM-DD.db` लिखता है, इसलिए ऐप चलते समय भी यह सुसंगत रहता है। फिर `/opt/story-shelf/backups` को **सर्वर से बाहर और एन्क्रिप्ट करके** कॉपी करें, जैसे restic से S3-संगत स्टोरेज में। बैकअप में निजी डेटा और पासवर्ड हैश होते हैं।

आप **प्रशासन → रखरखाव** से कभी भी बैकअप डाउनलोड भी कर सकते हैं।

**बहाल करना**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## अपडेट करना

Traefik स्क्रिप्ट: इसे फिर से चलाएँ। यह कोड लाता है, दोबारा बनाता है (बेस इमेज के ताज़ा सुरक्षा अपडेट के साथ) और फिर शुरू करता है:

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose:

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

डेटाबेस स्कीमा शुरू होते समय अपने-आप बनता और अपग्रेड होता है। कोड में बदलाव न हो तब भी कम से कम हर महीने दोबारा बनाएँ, ताकि बेस इमेज और ffmpeg को सुरक्षा पैच मिलें। Dependabot नए Python पैकेज, Docker बेस इमेज और GitHub Actions के लिए pull request खोलता है।

## निगरानी

- `GET /health` जवाब में `{"ok": true}` देता है। Uptime Kuma (या ऐसा कुछ) को `https://HOST/health` पर लगाएँ।
- कंटेनर में Docker का `HEALTHCHECK` है; `docker ps` में *healthy* दिखता है।
- लॉग: `docker logs -f story-shelf`। असफल लॉगिन और खाता लॉक चेतावनी के रूप में दर्ज होते हैं।
- **प्रशासन → सारांश** हर उस चीज़ की सूचना दिखाता है जिस पर ध्यान देना है।

## समस्या निवारण

| लक्षण | समाधान |
|---|---|
| कंटेनर *SECRET_KEY must be set* के साथ बंद हो जाता है | `.env` में 32+ अक्षरों का `SECRET_KEY` डालें। |
| `/data` पर *Permission denied* | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| चैनल *जुड़ा नहीं*: `ChannelPrivateError` / `ChannelInvalidError` | बॉट चैनल का एडमिन नहीं है, या `TG_CHANNEL` ग़लत है (`-100` से शुरू होना चाहिए)। कई चैनल हों तो केवल वे छोड़े जाते हैं जिन्हें बॉट खोल नहीं पाता; *प्रशासन → चैनल* उनकी सूची दिखाता है। |
| चैनल *जुड़ा नहीं*: `ApiIdInvalidError` | ग़लत `TG_API_ID`/`TG_API_HASH`। |
| चैनल *जुड़ा नहीं*: `AccessTokenInvalidError` | ग़लत या रद्द किया गया बॉट टोकन। |
| नई पोस्ट नहीं दिखतीं | *प्रशासन → चैनल* देखें। क्या कतार अटकी है या पोस्ट असफल हुई? *चैनल अभी स्कैन करें* पर क्लिक करें। |
| *Telegram में खोलें* कहता है कि पोस्ट मौजूद नहीं | सदस्य चैनल में नहीं है। उन्हें आमंत्रण लिंक भेजें। |
| सभी लोग साइन आउट हो गए | `SECRET_KEY` बदल गया है। |
| अकेले प्रशासक होकर भी बाहर लॉक हो गए | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`। फिर साइन इन करके पासवर्ड बदलें। |
