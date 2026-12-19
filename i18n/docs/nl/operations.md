# Onderhoud

## Back-ups

Wat ertoe doet:

| Pad | Waarom | Opnieuw op te bouwen? |
|---|---|---|
| `data/library.db` | leden, boeken (incl. handmatige wijzigingen), recensies, favorieten | **Nee, maak er een back-up van** |
| `data/telegram.session` | login van de bot | Ja (logt vanzelf opnieuw in) |
| `data/media/` | covers en voorproefjes | Ja (*Opnieuw verwerken*); geüploade covers gaan verloren |

**Nachtelijke back-up (elke Docker-host):**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

Dit schrijft `library-YYYY-MM-DD.db` met de online back-up van SQLite, dus het bestand klopt ook terwijl de app draait. Kopieer daarna `/opt/story-shelf/backups` **buiten de deur en versleuteld**, bijvoorbeeld met restic naar S3-compatibele opslag. Back-ups bevatten persoonsgegevens en wachtwoord-hashes.

Je kunt ook altijd een back-up downloaden via **Beheer → Onderhoud**.

**Terugzetten**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## Bijwerken

Traefik-script: draai het opnieuw. Het haalt de code op, bouwt opnieuw (met verse beveiligingsupdates van het basisimage) en herstart:

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose:

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

Het databaseschema wordt bij het starten vanzelf aangemaakt en bijgewerkt. Bouw minstens elke maand opnieuw, ook zonder codewijzigingen, zodat het basisimage en ffmpeg beveiligingspatches krijgen. Dependabot opent pull requests voor nieuwe Python-pakketten, Docker-basisimages en GitHub Actions.

## Bewaking

- `GET /health` geeft `{"ok": true}`. Laat Uptime Kuma (of iets vergelijkbaars) `https://HOST/health` controleren.
- De container heeft een Docker-`HEALTHCHECK`; `docker ps` toont *healthy*.
- Logs: `docker logs -f story-shelf`. Mislukte logins en geblokkeerde accounts worden als waarschuwing gelogd.
- **Beheer → Overzicht** toont meldingen voor alles wat aandacht nodig heeft.

## Problemen oplossen

| Symptoom | Oplossing |
|---|---|
| Container stopt met *SECRET_KEY must be set* | Zet een `SECRET_KEY` van 32+ tekens in `.env`. |
| *Permission denied* op `/data` | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| Kanaal *Niet verbonden*: `ChannelPrivateError` / `ChannelInvalidError` | De bot is geen beheerder van het kanaal, of `TG_CHANNEL` klopt niet (moet met `-100` beginnen). Bij meerdere kanalen worden alleen de kanalen die de bot niet kan openen overgeslagen; *Beheer → Kanaal* toont welke. |
| Kanaal *Niet verbonden*: `ApiIdInvalidError` | Verkeerde `TG_API_ID`/`TG_API_HASH`. |
| Kanaal *Niet verbonden*: `AccessTokenInvalidError` | Verkeerd of ingetrokken bottoken. |
| Nieuwe berichten verschijnen niet | Kijk bij *Beheer → Kanaal*. Zit de wachtrij vast of is het bericht mislukt? Klik op *Kanaal nu scannen*. |
| *Openen in Telegram* zegt dat het bericht niet bestaat | Het lid zit niet in het kanaal. Stuur diegene de uitnodigingslink. |
| Iedereen is uitgelogd | `SECRET_KEY` is veranderd. |
| Buitengesloten als enige beheerder | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`. Log daarna in en wijzig het wachtwoord. |
