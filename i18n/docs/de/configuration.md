# Konfiguration

Alle Einstellungen sind Umgebungsvariablen, normalerweise in `.env` (siehe `.env.example`). Starte den Container nach einer Änderung neu.

| Variable | Pflicht | Standard | Beschreibung |
|---|---|---|---|
| `SITE_URL` | ja | – | Öffentliche URL inkl. `https://`. Aktiviert sichere Cookies und HSTS und wird in Links in Benachrichtigungen verwendet. |
| `SECRET_KEY` | ja | – | ≥ 32 zufällige Zeichen (`openssl rand -hex 32`). Signiert Sitzungscookies. Eine Änderung meldet alle ab. Ohne startet die App nicht. |
| `SETUP_TOKEN` | erster Start | – | Einmal-Token für `/setup`. Entfernen, sobald der erste Admin existiert. |
| `SITE_NAME` | | `Story Shelf` | Name, der überall und in der installierten App angezeigt wird. |
| `SITE_TAGLINE` | | – | Zeile unter dem Namen auf der Anmeldeseite. |
| `DEFAULT_UI_LANG` | | `en` | Sprache der Oberfläche für Besucher, die noch keine gewählt haben und deren Browser keine der verfügbaren Sprachen anfragt (`en` oder eine Sprache in `app/locales`, siehe [Übersetzen](translating.md)). |
| `DEFAULT_LANGUAGE` | | `en` | Sprache eines Buches, wenn ein Beitrag keine angibt. Neue Mitglieder starten außerdem mit dieser Sprache und Englisch als bevorzugten Buchsprachen. |
| `TG_API_ID` / `TG_API_HASH` | für Telegram | – | Von my.telegram.org. |
| `TG_BOT_TOKEN` | für Telegram | – | Von @BotFather. |
| `TG_CHANNEL` | für Telegram | – | `-100…`-ID (privat) oder `@name` (öffentlich). Mehrere Kanäle: durch Kommas trennen; der erste ist der Hauptkanal ([Details](telegram.md#more-than-one-channel)). |
| `TG_SOURCE_CHANNEL` | | – | Nur gelesene Kanäle, deren Bücher in den ersten `TG_CHANNEL` kopiert werden ([Details](telegram.md#copy-books-from-a-read-only-channel)). Der Bot postet dort nie. |
| `TG_CHANNEL_INVITE` | | – | Einladungslink auf Buchseiten und in den Einstellungen. Bei mehreren Kanälen: einer pro Kanal, durch Kommas getrennt, in derselben Reihenfolge wie `TG_CHANNEL`. |
| `TG_ADMIN_CHAT` | | – | Deine Telegram-Benutzer-ID für Benachrichtigungen. |
| `AUDIOBOOK_DL` | | `/opt/audiobook-dl/bin/audiobook-dl` | Das Programm audiobook-dl für *Import from a link* (im Docker-Image installiert). Leer: Die Funktion ist aus. |
| `IMPORT_TIMEOUT_MIN` | | `180` | Der Download eines Imports wird nach so vielen Minuten abgebrochen. |
| `SPOTDL` | | `/opt/spotdl/bin/spotdl` | spotDL, für Spotify-Links in *Import from a link* (im Docker-Image installiert). Jedes Mitglied importiert mit den Schlüsseln seiner eigenen Spotify-App (gespeichert unter *Logins*); Admins können stattdessen `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` verwenden. |
| `SPOTDL_COOKIES` | | `<DATA_DIR>/spotdl-cookies.txt` | Optionale YouTube-Cookie-Datei (Netscape-Format) für Songs, die YouTube nur angemeldeten Besuchern gibt. Wird verwendet, wenn die Datei existiert, nur für Admins (andere Mitglieder können ihre eigenen unter *Logins* speichern). |
| `SPOTDL_TIMEOUT_MIN` | | `10` | Der Download eines Songs wird nach so vielen Minuten abgebrochen (und noch einmal versucht). |
| `MAX_FILE_MB` | | `2000` | Größere Dateien werden nicht heruntergeladen (als fehlgeschlagen markiert). |
| `MAX_EXTRACT_MB` | | `6000` | Archive, die größer entpacken würden, werden abgelehnt (Schutz vor Zip-Bomben). |
| `MAX_EXTRACT_FILES` | | `3000` | Archive mit mehr Einträgen werden abgelehnt. |
| `METADATA_SOURCES` | | `storytel,bookbeat,spotify,apple,muziekweb,librivox,openlibrary` | Wo Buchdetails nachgeschlagen werden, in der Reihenfolge der Präferenz. Leer lassen, um Online-Abfragen abzuschalten. Admins können Quellen auch unter *Verwaltung → Metadata sources* ein- und ausschalten und ihre Reihenfolge ändern; diese Wahl hat dann Vorrang vor dieser Einstellung, bis *Use the server setting* gedrückt wird. Siehe unten. |
| `METADATA_COUNTRY` | | `us` | Zweibuchstabiger Ländercode, dessen Shops durchsucht werden (Storytel, Spotify, Apple). |
| `BOOKBEAT_MARKET` | | – | BookBeats Name für den Markt in deinem Land, etwa `germany` oder `sweden`. Ohne ihn wird BookBeat übersprungen. |
| `PREVIEW_SECONDS` | | `30` | Länge der Hörprobe. |
| `YOTO_ZIPS` | | `1` | `0` hindert den Bot daran, [Yoto-ZIPs](telegram.md#yoto-zips) zu posten. |
| `YOTO_MAX_ZIP_MB` | | `1900` | Größte Yoto-ZIP; größere Bücher werden in Teile aufgeteilt. Telegram-Bots können höchstens 2000 MB hochladen. |
| `YOTO_CLIENT_ID` | | – | Client-ID deiner App auf [dashboard.yoto.dev](https://dashboard.yoto.dev). Schaltet **Auf meine Yoto** ein; siehe [unten](#put-on-my-yoto). |
| `YOTO_CLIENT_SECRET` | | – | Nur wenn deine Yoto-App ein Secret hat. Apps mit PKCE (die übliche Art) haben keins. |
| `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` | | – | Eine App von [developer.spotify.com](https://developer.spotify.com/dashboard) (beliebiger Name, keine Redirect-URL nötig), um Spotify als [Metadatenquelle](#metadata-sources) zu nutzen. Nur die App meldet sich an; kein Spotify-Konto wird verknüpft. |
| `TG_WEB_API_ID` / `TG_WEB_API_HASH` | | `TG_API_ID` / `TG_API_HASH` | App-ID, mit der sich die Browser der Mitglieder für *Auf meine Yoto* mit ihrem eigenen Konto bei Telegram anmelden. Du kannst dafür eine eigene App auf [my.telegram.org](https://my.telegram.org) anlegen. |
| `YOTO_UPLOAD_ORIGIN` | | Yotos Upload-Host | Wohin Browser Tracks hochladen; nur ändern, wenn Yoto ihn verlegt (siehe [unten](#put-on-my-yoto)). |
| `FORWARDED_ALLOW_IPS` | | `127.0.0.1` | Proxy-Adressen, deren `X-Forwarded-For` vertraut wird (für Rate Limiting nach IP). Auf Adresse/Subnetz deines Proxys setzen, nie `*`, wenn der App-Port erreichbar ist. |
| `DATA_DIR` | | `/data` | Wo Datenbank und Medien liegen (im Container). |
| `DEV_MODE` | | – | `1` erlaubt den Betrieb ohne `SECRET_KEY`. **Nur für die Entwicklung.** |

## Metadatenquellen

| Quelle | Gut für | Hinweise |
|---|---|---|
| `storytel` | Hörbücher in vielen Sprachen: Sprecher, Reihe und Teil, Beschreibung, Verlag, ISBN, 640-px-Cover | Öffentlicher Such-Endpunkt, keine offizielle API |
| `bookbeat` | Dieselbe Art von Daten; eine zweite Meinung | Öffentlicher Such-Endpunkt, max. 10 Suchen pro Minute (die App wartet) |
| `spotify` | Kindermusik und Hörspiele als Alben (Anzahl der Songs, Jahr, 640-px-Cover) und Hörbücher (Autor, Sprecher, Beschreibung) | Offizielle Web API; braucht `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` (ohne wird sie übersprungen) |
| `apple` | Kindermusik-Alben (Songs, mit Anzahl der Songs, Genre und 1000-px-Cover) und Hörbücher aus Apples Store in `METADATA_COUNTRY` | Offizielle öffentliche iTunes Search API, kein Schlüssel; etwa 20 Suchen pro Minute (die App wartet) |
| `librivox` | Kostenlose gemeinfreie Aufnahmen | Offizielle API |
| `openlibrary` | Bücher allgemein, vor allem englischsprachig | Offizielle API |

Die Endpunkte von Storytel und BookBeat sind die, die ihre eigenen Websites nutzen. Sie können sich ohne Ankündigung ändern. Fällt eine Quelle aus, funktionieren die anderen weiter, und Importe stoppen nie. Beim Import wird pro Buch eine Suche durchgeführt, plus das, was ein Admin von Hand sucht.

Jede Quelle, auch die oben genannten, ist eine JSON-Datei, die beschreibt, wo gesucht wird und wo die Details in der Antwort stehen. Die eigenen Dateien der App liegen in [`app/metadata_sources/`](../app/metadata_sources).

### Muziekweb

Muziekweb, die Musikbibliothek der Niederlande, hat CDs mit Kinderliedern, Geschichten und Hörspielen samt Titellisten. Alben werden über ihre offenen Daten gefunden (data.muziekweb.nl, Lizenz ODC-By: Die Daten stammen von Muziekweb); die Titelliste wird von der Seite des Albums gelesen. Die Quelle wird bei *Details suchen* (Cover, Jahr, Länge) und *Get track titles* angeboten, füllt aber nie von sich aus die Details eines Buches: Eine CD mit demselben Titel ist oft eine andere Aufnahme. Titellisten, die nur den Albumtitel wiederholen, werden übersprungen.

### Eine geänderte Quelle reparieren

Wenn eine Website ihre Antworten ändert und eine Quelle nichts mehr findet, brauchst du keine neue Version der App: Kopiere die Datei der Quelle aus `app/metadata_sources/` nach `DATA_DIR/sources/` (gleicher Dateiname), repariere sie dort und starte neu. Eine Datei in `DATA_DIR/sources/` hat immer Vorrang vor der gleichnamigen Datei der App; enthält sie einen Fehler, wird die Datei der App verwendet und der Fehler protokolliert. Ein Pull Request mit der Korrektur ist willkommen, damit alle sie bekommen.

### Eigene Quellen hinzufügen

Einen Bibliothekskatalog oder einen Shop, den es nur in deinem Land gibt, kannst du genauso hinzufügen: Beschreibe ihn in einer JSON-Datei `DATA_DIR/sources/<name>.json` und füge `<name>` zu `METADATA_SOURCES` hinzu (oder schalte ihn unter *Verwaltung → Metadata sources* ein). Die Dateien werden beim Start gelesen; eine Datei mit Fehler wird übersprungen und protokolliert. Beispiel (ein ausgedachter Katalog):

```json
{
 "name": "Example Library",
 "interval": 2,
 "language": "en",
 "gives_ages": true,
 "hosts": {"site": ["catalogue.example.org"], "covers": ["img.example.org"]},
 "search": {
  "url": "https://catalogue.example.org/search",
  "params": {"q": "{title} {author}"},
  "retry_params": {"q": "{title}"},
  "type": "html",
  "items": "<li class=\"hit\">(.*?)</li>",
  "limit": 10,
  "fields": {
   "url": "href=\"(/title/[^\"]+)\"",
   "title": "<span class=\"title\">(.*?)</span>",
   "author": "<span class=\"creator\">(.*?)</span>",
   "description": "<p class=\"summary\">(.*?)</p>"
  }
 },
 "details": {
  "max": 3,
  "type": "html",
  "labels": ["Age", "Subjects", "Publisher", "Published", "ISBN"],
  "fields": {
   "age_groups": {"after_label": "Age"},
   "subjects": {"after_label": "Subjects"},
   "publisher": {"after_label": "Publisher", "before": ","},
   "isbn": {"after_label": "ISBN", "pattern": "97[89]\\d{10}"},
   "year": {"after_label": "Published", "pattern": "\\d{4}"},
   "cover_url": "<img src=\"(https://img\\.example\\.org/[^\"]+)\" class=\"main\""
  }
 }
}
```

- **`name`** wird bei *Details suchen* angezeigt; **`interval`** ist die Mindestzahl an Sekunden zwischen zwei Anfragen; **`language`** ist die Sprache der Bücher, wenn ein Ergebnis keine nennt; **`gives_ages`** macht sie zu einer der Quellen, die *Complete missing details* nach Altersangaben fragt; **`themes_from_text`** nimmt Themen auch aus Wörtern in Titel und Beschreibung (sonst kommen sie aus den Themen und Tags der Quelle); **`requires`** nennt Einstellungen (etwa `BOOKBEAT_MARKET`), ohne die die Quelle übersprungen wird.
- **`hosts`**: die einzigen Hosts, die die Quelle kontaktieren darf: `site` (Suchen und die Links, die Mitglieder sehen), `api` (nur Suchen) und `covers` (Bilder). Alles läuft über https.
- **`search`**: eine Anfrage oder eine Liste von Anfragen, deren Ergebnisse zusammengeführt werden.
  - `url` und `params`. Parameter können `{title}`, `{author}`, `{simple_title}` (der Titel ohne Füllwörter), `{norm_title}` (Kleinbuchstaben, keine Satzzeichen), `{author_slug}` (der erste Autor, wie Websites Namen in Adressen schreiben: `annie-m-g-schmidt`), `{country}` / `{COUNTRY}` (`METADATA_COUNTRY`) und `{setting:NAME}` (eine Einstellung aus `.env`; Geheimnisse werden abgelehnt) verwenden. Ein Parameter, der leer ausfällt, wird weggelassen. Der Pfad von `url` darf dieselben Werte außer Einstellungen verwenden, für Websites, die Bücher pro Autor auflisten (`https://shop.example.org/author/{author_slug}`); die Anfrage wird übersprungen, wenn einer davon leer ist. Werte kommen nie in den Hostnamen oder die Query von `url`: Query-Werte gehören in `params`.
  - `retry_params` werden versucht, wenn nichts gefunden wurde; Anfragen mit `"fallback": true` erst danach; `"if": "author"` überspringt eine Anfrage, wenn es keinen Autor gibt.
  - `type` ist `html` oder `json`. `items` zerlegt die Antwort in Ergebnisse: ein regulärer Ausdruck (seine erste Gruppe ist ein Ergebnis) für HTML, ein Pfad wie `results` für JSON; `limit` ist, wie viele Ergebnisse genutzt werden. Bei mehreren Arten von Ergebnissen in einer Antwort gib `results` an: eine Liste von `{"items": …, "fields": …}`.
- **`fields`** (oben in der Datei): Felder, die alle Anfragen der Quelle teilen.
- **`details`** (optional): Für die besten `max` Ergebnisse wird die Seite unter der `url` des Ergebnisses für weitere Felder gelesen. Mit `"lazy": true` geschieht das nur für einen Treffer, der gleich verwendet wird (Storytels Tags funktionieren so).
- **`tracks`** (optional): wie die Tracks (Folgen, Kapitel, Songs) eines Eintrags aufgelistet werden, dem ein Buch zugeordnet ist, für *Get track titles* im Verwaltungsbereich. Eine Liste von Einträgen; der erste, dessen `link`-Muster zum Link des Buches passt und der Tracks liefert, wird verwendet. Jeder Eintrag hat `link` (ein regulärer Ausdruck mit einer Gruppe namens `id`), `url` und `params` (JSON; sie dürfen `{id}`, `{country}` und `{COUNTRY}` verwenden), `items` (der Pfad zur Liste), `fields` (`title` und optional `duration` in Sekunden, `date` und `number`), optional `next` (der Pfad zur Adresse der nächsten Seite, auf den eigenen Hosts der Quelle) und `sort` (`date` oder `number`). Die Titel werden den Tracks des Buches nach Titel und Länge zugeordnet, nie nach Reihenfolge:

  ```json
  "tracks": [{"link": "podcasts\\.example\\.org/show/(?P<id>\\d+)", "url": "https://api.example.org/shows/{id}/episodes",
              "items": "episodes", "next": "next", "sort": "date",
              "fields": {"title": "name", "duration": {"path": "length_ms", "divide": 1000}, "date": "published"}}]
  ```
- **Felder**: `id`, `title`, `author`, `narrator`, `description`, `series`, `series_part`, `publisher`, `isbn`, `language` (ein Code, ein Sprachname oder ein MARC-Code), `year`, `cover_url`, `url`, `category`, `tracks`, `duration` (Sekunden), dazu `age_groups` und `subjects` (Listen: Altersangaben wie `2-4` sowie Themen oder Tags, aus denen Themen, eine Kategorie und ein Alter werden). Ein Feld ist
  - ein regulärer Ausdruck (HTML; die erste Gruppe oder der ganze Treffer),
  - ein Pfad (JSON): `name`, `authors[].name`, `people[role=author].name` (nur Listeneinträge, deren `role` gleich `author` ist oder es enthält),
  - `{"after_label": "Age"}` (HTML): die Textzeilen nach diesem Label auf der Seite, bis zum nächsten der `labels`; eine Liste von Labels liest sie alle,
  - oder eine Liste davon: Das erste, das etwas findet, wird verwendet.

  Ein als Objekt geschriebenes Feld kann außerdem haben: `pattern` (nur behalten, was passt; die erste Gruppe, falls vorhanden), `before` (an einem Zeichen abschneiden), `replace` (eine Liste von `[pattern, replacement]`), `format` (`"https://example.org{}"` oder `"{first_name} {last_name}"` für ein Objekt), `join` (`true` für `", "` oder ein Trennzeichen), `limit` (die ersten paar Werte), `single` (nur wenn es genau einen Wert gibt), `largest` + `take` (das Objekt mit dem größten Wert eines Schlüssels, dann einer seiner Schlüssel: das größte Bild), `divide` (Millisekunden in Sekunden) und `json` (der Text ist eine JSON-Liste).
- **`auth`** (optional) für APIs, die einen Schlüssel brauchen: `{"type": "client_credentials", "token_url": "https://…", "id_env": "EXAMPLE_ID", "secret_env": "EXAMPLE_SECRET"}`; Schlüssel und Secret werden aus diesen Einstellungen gelesen, nie aus der Datei.

Die Dateien in [`app/metadata_sources/`](../app/metadata_sources) zeigen jede Option im Einsatz, und fertige Dateien für einige Länder liegen in [`examples/sources/`](../examples/sources). Alter, Themen und Kategorie werden für jede Quelle auf dieselbe Weise abgeleitet. Lies die Nutzungsbedingungen einer Website, bevor du sie hinzufügst, und halte `interval` freundlich.

## Yoto-Icon-Paket

Track-Icons für die Yoto-ZIPs stammen aus Yotos öffentlicher Icon-Bibliothek (etwa 500 Pixel-Icons von Tieren, Fahrzeugen, dem Mond …). Der Server braucht kein Yoto-Konto: Du lädst das Paket einmal auf einem beliebigen Computer herunter und kopierst es in das Datenverzeichnis.

```bash
# any Yoto API access token, e.g. from a Yoto MYO tool you already use; it is not stored
YOTO_TOKEN=… python tools/fetch_yoto_icons.py ./yoto-icons
scp -r yoto-icons server:/opt/story-shelf/data/      # → DATA_DIR/yoto-icons/index.json + *.png
```

Ohne das Paket bekommt jeder Track eine Pixelzahl. Die Icons gehören Yoto; sie werden nur in den ZIPs für deine eigenen Yoto-Karten verwendet.

## Auf meine Yoto

Ist `YOTO_CLIENT_ID` gesetzt, können Mitglieder ihr **eigenes** Yoto-Konto verbinden (Einstellungen → Yoto oder die Schaltfläche auf einer Buchseite) und mit einem Tipp ein Buch darauf legen, ohne Browser-Erweiterung. **Der Server lädt oder verarbeitet das Audio nie**, auch nicht vorübergehend:

- Beim ersten Mal meldet sich das Mitglied bei Telegram an, **im eigenen Browser, mit dem eigenen Konto** (Telefonnummer, Code und ggf. Passwort der Zwei-Schritt-Bestätigung). Der Browser spricht direkt mit Telegram; die Sitzung bleibt nur in diesem Browser (IndexedDB) und erreicht nie den Server. *Sign out of Telegram on this device* beendet sie.
- Bei **Auf meine Yoto** liest der Browser die Yoto-ZIP des Buches stückweise aus dem Kanal (oder den Beitrag selbst, wenn er eine ZIP oder eine einzelne Audiodatei ist) und lädt jeden Track direkt zu Yoto hoch. Das Mitglied muss im Kanal sein; ist es das nicht, sagt die Seite das. RAR- und 7z-Beiträge ohne Yoto-ZIP können im Browser nicht gelesen werden.
- Mitglieder können stattdessen auch eine Yoto-ZIP oder Audiodateien wählen, die auf ihrem Gerät gespeichert sind.

Der Browser-Client ist [mtcute](https://github.com/mtcute/mtcute) (MIT), gebündelt in `app/static/vendor/` durch `tools/tg-client/build.sh`; er lädt nur, wenn jemand auf die Schaltfläche tippt. Er fragt Yoto nur nach den einmaligen Upload-Adressen, lädt dann das Cover und ein Icon pro Track hoch und erstellt die *Make Your Own*-Karte. Bücher mit über 100 Tracks werden zu mehreren Karten. Das Mitglied verknüpft die Karte in der Yoto-App mit einer leeren Yoto-Karte. Der Fortschritt steht auf der Buchseite, und das Mitglied bekommt eine Benachrichtigung, wenn es fertig ist.

Die Content-Security-Policy der Seite erlaubt dem Browser dann Verbindungen zu Yotos Upload-Adresse (`YOTO_UPLOAD_ORIGIN`, Standard `https://yoto-media-api-prod-uploads.s3.eu-west-2.amazonaws.com`) und zu Telegrams Webservern (`wss://*.web.telegram.org`), dazu WebAssembly (`'wasm-unsafe-eval'`, für Telegrams Verschlüsselung), und sonst nichts. Sollte Yoto sie je verlegen, schlagen Uploads mit „Yoto gave an unexpected upload address“ im Log fehl; setze `YOTO_UPLOAD_ORIGIN` dann auf die neue Adresse.

1. Melde dich auf [dashboard.yoto.dev](https://dashboard.yoto.dev) an und lege eine App an (oder nimm die vorhandene).
2. Füge `https://<your SITE_URL>/yoto/callback` als **Allowed Callback URL** hinzu.
3. Trag ihre Client-ID in `.env` als `YOTO_CLIENT_ID` ein und starte neu.

Mitglieder melden sich bei Yoto selbst an (OAuth mit PKCE); die Bibliothek sieht nie ihr Yoto-Passwort. Sie fragt nur nach `user:content:manage offline_access`, speichert die Tokens verschlüsselt mit einem aus `SECRET_KEY` abgeleiteten Schlüssel (eine Änderung von `SECRET_KEY` bedeutet, dass alle sich neu verbinden) und nutzt sie nur für die eigenen Karten dieses Mitglieds; sie erreichen nie den Browser. *Disconnect Yoto* löscht sie. Jedes Mitglied kann drei Bücher gleichzeitig unterwegs haben; ein Upload, den der Browser nicht beendet, wird nach 6 Stunden aufgegeben.

Track-Icons: das Icon, das ein Redakteur oder Admin für diesen Track gewählt hat (tippe auf ein Icon in der Trackliste eines Buches; ein Beitragender kann das für die Bücher tun, die er hinzugefügt hat: ein Icon aus Yotos Bibliothek oder ein eigenes Bild), sonst ein passendes Icon aus Yotos öffentlicher Bibliothek, wenn das Icon-Paket installiert ist (kein Upload nötig), sonst das Icon, das die Website für diesen Track zeigt, sonst eine Pixelzahl. Jedes eigene Icon wird pro Mitglied einmal hochgeladen.

**Eine Karte mit mehreren Büchern (My cards).** Mitglieder können mehrere Bücher auf eine Karte legen: eine ganze Reihe (*Make one Yoto card of this series* auf einer Reihenseite) oder ein paar kurze Geschichten (*Add to a card with more books* auf der Seite eines Buches). Jedes Buch wird ein Kapitel mit seinen Tracks, sodass die Skip-Taste des Players zum nächsten Buch springt. Ein Mitglied kann auch einige Tracks eines Buches auswählen (*Or choose tracks*), zum Beispiel ein paar Songs eines Albums: Jeder gewählte Track wird ein eigenes Kapitel, und nur die gewählten Tracks kommen auf die Yoto des Mitglieds. Die Beschreibung der Karte nennt ihre Bücher und gewählten Tracks. Nichts wird zweimal hochgeladen (die Kartenseite fragt den Server kurz vor dem Upload, was pro Track noch fehlt). Yoto sagt nicht, wie lange es Uploads aufbewahrt, die auf keiner Karte sind, deshalb fragt der Server Yoto, bevor eine Karte auf Yoto kommt, höchstens einmal am Tag pro Track, ob die verwendeten Tracks noch da sind; verschwundene Tracks werden zuerst neu hochgeladen: Die Karte verwendet die Tracks wieder, die *Auf meine Yoto* im Konto des Mitglieds hinterlassen hat. Ein Buch, das noch nicht auf der Yoto des Mitglieds ist, wird zuerst dorthin gelegt, wenn das Mitglied die Karte auf Yoto legt, vom eigenen Browser mit dem eigenen Telegram-Konto (ohne eine Karte des Buches selbst); ohne Telegram im Browser legt das Mitglied es zuerst von seiner eigenen Seite aus auf Yoto. Yoto erlaubt 100 Tracks pro Karte. Die Karte ändern (Reihenfolge, Bücher, Cover) und *Die Karte auf meiner Yoto aktualisieren* drücken ändert dieselbe Karte. Beim Löschen einer Karte wird gefragt, ob sie auch aus dem Yoto-Konto des Mitglieds gelöscht werden soll (standardmäßig angehakt); die hochgeladenen Tracks bleiben im Konto, sodass eine neue Karte sie wieder verwenden kann.

Ändert jemand ein Track-Icon, werden die Karten, die Mitglieder mit *Auf meine Yoto* erstellt haben, eine Minute nach der letzten Änderung mit den neuen Icons erneut an Yoto geschickt. Nur die Icons ändern sich; das Audio bleibt bei Yoto. Das überschreibt auch Änderungen, die ein Mitglied in der Yoto-App an dieser Karte vorgenommen hat (Titel, Reihenfolge). Karten, die mit der Yoto-ZIP und der Erweiterung MYO Magic erstellt wurden, sind nicht erreichbar: Diese Mitglieder importieren die ZIP erneut (ein Admin kann sie mit *Yoto-ZIP neu erstellen* neu bauen).

## Datenverzeichnis

```
data/
├── library.db            SQLite database (members, books, reviews, …)
├── library.db-wal/-shm   SQLite write-ahead log
├── telegram.session      Bot login session for Telegram
├── media/covers/         Re-encoded cover images
├── media/previews/       30 s MP3 previews
├── yoto-icons/           Optional icon pack for Yoto ZIPs
├── yoto-local/           Yoto ZIPs of local test imports (not in the channel)
└── tmp/                  Working folder while processing (emptied automatically)
```

Eigentümer uid/gid `10001`, Modus `700`.
