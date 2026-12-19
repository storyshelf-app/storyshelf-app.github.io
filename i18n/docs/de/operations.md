# Betrieb

## Backups

Was zählt:

| Pfad | Warum | Wiederherstellbar? |
|---|---|---|
| `data/library.db` | Mitglieder, Bücher (inkl. manueller Änderungen), Bewertungen, Favoriten | **Nein, sichern!** |
| `data/telegram.session` | Login des Bots | Ja (meldet sich automatisch neu an) |
| `data/media/` | Cover und Hörproben | Ja (*Erneut verarbeiten*); hochgeladene Cover gehen verloren |

**Nächtliches Backup (jeder Docker-Host):**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

Das schreibt `library-YYYY-MM-DD.db` mit dem Online-Backup von SQLite, ist also auch während des Betriebs konsistent. Kopiere `/opt/story-shelf/backups` danach **außer Haus und verschlüsselt**, zum Beispiel mit restic auf S3-kompatiblen Speicher. Backups enthalten personenbezogene Daten und Passwort-Hashes.

Unter **Verwaltung → Wartung** kannst du jederzeit auch ein Backup herunterladen.

**Wiederherstellen**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## Aktualisieren

Traefik-Skript: einfach erneut ausführen. Es holt den Code, baut neu (mit frischen Sicherheitsupdates des Basis-Images) und startet neu:

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose:

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

Das Datenbankschema wird beim Start automatisch angelegt und aktualisiert. Baue mindestens monatlich neu, auch ohne Codeänderungen, damit Basis-Image und ffmpeg Sicherheitspatches bekommen. Dependabot öffnet Pull Requests für neue Python-Pakete, Docker-Basis-Images und GitHub Actions.

## Überwachung

- `GET /health` liefert `{"ok": true}`. Richte Uptime Kuma (o. Ä.) auf `https://HOST/health`.
- Der Container hat einen Docker-`HEALTHCHECK`; `docker ps` zeigt *healthy*.
- Logs: `docker logs -f story-shelf`. Fehlgeschlagene Anmeldungen und Kontosperren werden als Warnung protokolliert.
- **Verwaltung → Übersicht** zeigt Hinweise zu allem, was Aufmerksamkeit braucht.

## Fehlerbehebung

| Symptom | Lösung |
|---|---|
| Container beendet sich mit *SECRET_KEY must be set* | Trage einen `SECRET_KEY` mit 32+ Zeichen in `.env` ein. |
| *Permission denied* auf `/data` | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| Kanal *Nicht verbunden*: `ChannelPrivateError` / `ChannelInvalidError` | Der Bot ist kein Administrator des Kanals, oder `TG_CHANNEL` stimmt nicht (muss mit `-100` beginnen). Bei mehreren Kanälen werden nur die übersprungen, die der Bot nicht öffnen kann; *Verwaltung → Kanal* listet sie auf. |
| Kanal *Nicht verbunden*: `ApiIdInvalidError` | Falsche `TG_API_ID`/`TG_API_HASH`. |
| Kanal *Nicht verbunden*: `AccessTokenInvalidError` | Falsches oder widerrufenes Bot-Token. |
| Neue Beiträge erscheinen nicht | Prüfe *Verwaltung → Kanal*. Hängt die Warteschlange oder ist der Beitrag fehlgeschlagen? Klicke auf *Kanal jetzt scannen*. |
| *In Telegram öffnen* meldet, dass der Beitrag nicht existiert | Das Mitglied ist nicht im Kanal. Schick ihm den Einladungslink. |
| Alle wurden abgemeldet | `SECRET_KEY` hat sich geändert. |
| Als einziger Admin ausgesperrt | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`. Dann anmelden und das Passwort ändern. |
