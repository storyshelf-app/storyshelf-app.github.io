# Configuratie

Alle instellingen zijn omgevingsvariabelen, normaal in `.env` (zie `.env.example`). Herstart de container nadat je ze hebt gewijzigd.

| Variabele | Verplicht | Standaard | Beschrijving |
|---|---|---|---|
| `SITE_URL` | ja | – | Openbare URL incl. `https://`. Zet beveiligde cookies en HSTS aan, en wordt gebruikt in links in meldingen. |
| `SECRET_KEY` | ja | – | ≥ 32 willekeurige tekens (`openssl rand -hex 32`). Ondertekent sessiecookies. Wijzigen logt iedereen uit. De app start niet zonder. |
| `SETUP_TOKEN` | eerste keer | – | Eenmalig token voor `/setup`. Verwijder het zodra de eerste beheerder bestaat. |
| `SITE_NAME` | | `Story Shelf` | Naam die overal en in de geïnstalleerde app wordt getoond. |
| `SITE_TAGLINE` | | – | Regel onder de naam op de inlogpagina. |
| `DEFAULT_UI_LANG` | | `en` | Taal van de interface voor bezoekers die er nog geen gekozen hebben en van wie de browser om geen van de beschikbare talen vraagt (`en`, of een taal in `app/locales`, zie [vertalen](translating.md)). |
| `DEFAULT_LANGUAGE` | | `en` | Taal van een boek als een bericht die niet noemt. Nieuwe leden beginnen ook met deze taal en Engels als voorkeurstalen voor boeken. |
| `TG_API_ID` / `TG_API_HASH` | voor Telegram | – | Van my.telegram.org. |
| `TG_BOT_TOKEN` | voor Telegram | – | Van @BotFather. |
| `TG_CHANNEL` | voor Telegram | – | `-100…`-id (privé) of `@name` (openbaar). Meerdere kanalen: scheid ze met komma's; het eerste is het hoofdkanaal ([details](telegram.md#more-than-one-channel)). |
| `TG_SOURCE_CHANNEL` | | – | Kanaal of kanalen die alleen gelezen worden en waarvan de boeken naar het eerste `TG_CHANNEL` worden gekopieerd ([details](telegram.md#copy-books-from-a-read-only-channel)). De bot plaatst daar nooit iets. |
| `TG_CHANNEL_INVITE` | | – | Uitnodigingslink op boekpagina's en in Instellingen. Bij meerdere kanalen: één per kanaal, gescheiden door komma's, in dezelfde volgorde als `TG_CHANNEL`. |
| `TG_ADMIN_CHAT` | | – | Je Telegram-gebruikers-id voor meldingen. |
| `AUDIOBOOK_DL` | | `/opt/audiobook-dl/bin/audiobook-dl` | Het programma audiobook-dl voor *Importeren uit een link* (geïnstalleerd in de Docker-image). Leeg: de functie staat uit. |
| `IMPORT_TIMEOUT_MIN` | | `180` | De download van een import wordt na zoveel minuten gestopt. |
| `SPOTDL` | | `/opt/spotdl/bin/spotdl` | spotDL, voor Spotify-links in *Importeren uit een link* (geïnstalleerd in de Docker-image). Elk lid importeert met de sleutels van zijn eigen Spotify-app (opgeslagen onder *Inloggegevens*); beheerders kunnen in plaats daarvan `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` gebruiken. |
| `SPOTDL_COOKIES` | | `<DATA_DIR>/spotdl-cookies.txt` | Optioneel bestand met YouTube-cookies (Netscape-formaat) voor nummers die YouTube alleen aan een ingelogde bezoeker geeft. Wordt gebruikt als het bestand bestaat, alleen voor beheerders (andere leden kunnen hun eigen cookies opslaan onder *Inloggegevens*). |
| `SPOTDL_TIMEOUT_MIN` | | `10` | De download van een nummer wordt na zoveel minuten gestopt (en nog één keer geprobeerd). |
| `MAX_FILE_MB` | | `2000` | Grotere bestanden worden niet gedownload (gemarkeerd als mislukt). |
| `MAX_EXTRACT_MB` | | `6000` | Archieven die groter zouden uitpakken worden geweigerd (bescherming tegen zipbommen). |
| `MAX_EXTRACT_FILES` | | `3000` | Archieven met meer bestanden worden geweigerd. |
| `METADATA_SOURCES` | | `storytel,bookbeat,spotify,apple,muziekweb,librivox,openlibrary` | Waar boekgegevens worden opgezocht, in volgorde van voorkeur. Laat leeg om online opzoeken uit te zetten. Beheerders kunnen bronnen ook aan- en uitzetten en de volgorde wijzigen onder *Beheer → Metadatabronnen*; die keuze gaat dan voor deze instelling tot er op *Serverinstelling gebruiken* wordt gedrukt. Zie hieronder. |
| `METADATA_COUNTRY` | | `us` | Landcode van twee letters waarvan de winkels worden doorzocht (Storytel, Spotify, Apple). |
| `BOOKBEAT_MARKET` | | – | De naam die BookBeat gebruikt voor de markt in jouw land, zoals `germany` of `sweden`. Zonder deze instelling wordt BookBeat overgeslagen. |
| `PREVIEW_SECONDS` | | `30` | Lengte van het voorproefje. |
| `YOTO_ZIPS` | | `1` | `0` zorgt dat de bot geen [Yoto-ZIP's](telegram.md#yoto-zips) meer plaatst. |
| `YOTO_MAX_ZIP_MB` | | `1900` | Grootste Yoto-ZIP; grotere boeken worden in delen gesplitst. Telegram-bots kunnen hooguit 2000 MB uploaden. |
| `YOTO_CLIENT_ID` | | – | Client-ID van je app op [dashboard.yoto.dev](https://dashboard.yoto.dev). Zet **Op mijn Yoto zetten** aan; zie [hieronder](#put-on-my-yoto). |
| `YOTO_CLIENT_SECRET` | | – | Alleen als je Yoto-app een secret heeft. Apps die PKCE gebruiken (de gebruikelijke soort) hebben dat niet. |
| `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` | | – | Een app van [developer.spotify.com](https://developer.spotify.com/dashboard) (elke naam, geen redirect-URL nodig) om Spotify als [metadatabron](#metadata-sources) te gebruiken. Alleen de app logt in; er wordt geen Spotify-account gekoppeld. |
| `TG_WEB_API_ID` / `TG_WEB_API_HASH` | | `TG_API_ID` / `TG_API_HASH` | App-id waarmee de browsers van leden met hun eigen account bij Telegram inloggen voor *Op mijn Yoto zetten*. Je kunt er een aparte app voor maken op [my.telegram.org](https://my.telegram.org). |
| `YOTO_UPLOAD_ORIGIN` | | uploadhost van Yoto | Waar browsers tracks naartoe uploaden; wijzig dit alleen als Yoto hem verplaatst (zie [hieronder](#put-on-my-yoto)). |
| `FORWARDED_ALLOW_IPS` | | `127.0.0.1` | Proxyadressen waarvan `X-Forwarded-For` wordt vertrouwd (voor rate limiting per IP). Zet dit op het adres/subnet van je proxy, nooit op `*` als de poort van de app bereikbaar is. |
| `DATA_DIR` | | `/data` | Waar de database en media staan (in de container). |
| `DEV_MODE` | | – | `1` maakt draaien zonder `SECRET_KEY` mogelijk. **Alleen voor ontwikkeling.** |

## Metadatabronnen

| Bron | Goed voor | Opmerkingen |
|---|---|---|
| `storytel` | Luisterboeken in veel talen: verteller, serie en deel, beschrijving, uitgever, ISBN, cover van 640 px | Openbaar zoekadres, geen officiële API |
| `bookbeat` | Dezelfde soort gegevens; een tweede mening | Openbaar zoekadres, max. 10 zoekopdrachten per minuut (de app wacht) |
| `spotify` | Kindermuziek en hoorspelen als albums (aantal nummers, jaar, cover van 640 px) en luisterboeken (auteur, verteller, beschrijving) | Officiële Web API; heeft `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` nodig (wordt zonder overgeslagen) |
| `apple` | Kindermuziekalbums (nummers, met aantal nummers, genre en een cover van 1000 px) en luisterboeken uit de Apple-winkel in `METADATA_COUNTRY` | Officiële openbare iTunes Search API, geen sleutel; ongeveer 20 zoekopdrachten per minuut (de app wacht) |
| `librivox` | Gratis opnames uit het publieke domein | Officiële API |
| `openlibrary` | Boeken in het algemeen, vooral Engelstalig | Officiële API |

De zoekadressen van Storytel en BookBeat zijn wat hun eigen websites gebruiken. Ze kunnen zonder aankondiging veranderen. Als een bron faalt, werken de andere nog en stoppen imports nooit. Bij het importeren wordt per boek één zoekopdracht gedaan, plus wat een beheerder met de hand zoekt.

Elke bron, ook de bovenstaande, is een JSON-bestand dat beschrijft waar gezocht moet worden en waar de gegevens in het antwoord staan. De eigen bestanden van de app staan in [`app/metadata_sources/`](../app/metadata_sources).

### Muziekweb

Muziekweb, de muziekbibliotheek van Nederland, heeft cd's met kinderliedjes, verhalen en hoorspelen met hun tracklijsten. Albums worden gevonden via de open data (data.muziekweb.nl, licentie ODC-By: de gegevens komen van Muziekweb); de tracklijst wordt gelezen van de pagina van het album. De bron wordt aangeboden bij *Gegevens zoeken* (cover, jaar, lengte) en *Tracktitels ophalen*, maar vult nooit zelf de gegevens van een boek in: een cd met dezelfde titel is vaak een andere opname. Tracklijsten die alleen de titel van het album herhalen worden overgeslagen.

### Een bron repareren die veranderd is

Als een site zijn antwoorden wijzigt en een bron niets meer vindt, heb je geen nieuwe versie van de app nodig: kopieer het bestand van de bron uit `app/metadata_sources/` naar `DATA_DIR/sources/` (zelfde bestandsnaam), repareer het daar en herstart. Een bestand in `DATA_DIR/sources/` gaat altijd voor het bestand van de app met dezelfde naam; als het een fout bevat, wordt het eigen bestand van de app gebruikt en wordt de fout gelogd. Een pull request met de reparatie is welkom, zodat iedereen hem krijgt.

### Je eigen bronnen toevoegen

Een bibliotheekcatalogus of een winkel die alleen in jouw land bestaat kun je op dezelfde manier toevoegen: beschrijf hem in een JSON-bestand `DATA_DIR/sources/<name>.json` en voeg `<name>` toe aan `METADATA_SOURCES` (of zet hem aan onder *Beheer → Metadatabronnen*). De bestanden worden bij het starten gelezen; een bestand met een fout wordt overgeslagen en gelogd. Voorbeeld (een verzonnen catalogus):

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

- **`name`** wordt getoond bij *Gegevens zoeken*; **`interval`** is het minimale aantal seconden tussen twee verzoeken; **`language`** is de taal van de boeken als een resultaat dat niet zegt; **`gives_ages`** maakt het een van de bronnen die *Complete missing details* om leeftijden vraagt; **`themes_from_text`** haalt ook thema's uit woorden in de titel en beschrijving (anders komen ze uit de onderwerpen en tags van de bron); **`requires`** noemt instellingen (zoals `BOOKBEAT_MARKET`) zonder welke de bron wordt overgeslagen.
- **`hosts`**: de enige hosts die de bron mag benaderen: `site` (zoekopdrachten, en de links die leden zien), `api` (alleen zoekopdrachten) en `covers` (afbeeldingen). Alles gaat via https.
- **`search`**: één verzoek, of een lijst van verzoeken waarvan de resultaten worden samengevoegd.
  - `url` en `params`. Parameters kunnen `{title}`, `{author}`, `{simple_title}` (de titel zonder vulwoorden), `{norm_title}` (kleine letters, geen leestekens), `{author_slug}` (de eerste auteur zoals sites namen in adressen schrijven: `annie-m-g-schmidt`), `{country}` / `{COUNTRY}` (`METADATA_COUNTRY`) en `{setting:NAME}` (een instelling uit `.env`; geheimen worden geweigerd) gebruiken. Een parameter die leeg uitvalt wordt weggelaten. Het pad van `url` mag dezelfde waarden gebruiken behalve instellingen, voor sites die boeken per auteur tonen (`https://shop.example.org/author/{author_slug}`); het verzoek wordt overgeslagen als een ervan leeg is. Waarden komen nooit in de hostnaam of de query van `url`: zet querywaarden in `params`.
  - `retry_params` worden geprobeerd als er niets is gevonden; verzoeken met `"fallback": true` pas daarna; `"if": "author"` slaat een verzoek over als er geen auteur is.
  - `type` is `html` of `json`. `items` knipt het antwoord in resultaten: een reguliere expressie (de eerste groep is één resultaat) voor HTML, een pad zoals `results` voor JSON; `limit` is hoeveel resultaten worden gebruikt. Met meerdere soorten resultaten in één antwoord geef je `results`: een lijst van `{"items": …, "fields": …}`.
- **`fields`** (bovenaan het bestand): velden die alle verzoeken van de bron delen.
- **`details`** (optioneel): voor de beste `max` resultaten wordt de pagina op de `url` van het resultaat gelezen voor meer velden. Met `"lazy": true` gebeurt dat alleen voor een match die op het punt staat gebruikt te worden (de tags van Storytel werken zo).
- **`tracks`** (optioneel): hoe de tracks (afleveringen, hoofdstukken, nummers) worden opgesomd van een item waaraan een boek is gekoppeld, voor *Tracktitels ophalen* in het beheergedeelte. Een lijst met items; de eerste waarvan het `link`-patroon past bij de link van het boek en die tracks oplevert, wordt gebruikt. Elk item heeft `link` (een reguliere expressie met een groep genaamd `id`), `url` en `params` (JSON; ze mogen `{id}`, `{country}` en `{COUNTRY}` gebruiken), `items` (het pad naar de lijst), `fields` (`title`, en optioneel `duration` in seconden, `date` en `number`), optioneel `next` (het pad naar het adres van de volgende pagina, op de eigen hosts van de bron) en `sort` (`date` of `number`). De titels worden aan de tracks van het boek gekoppeld op titel en lengte, nooit op volgorde:

  ```json
  "tracks": [{"link": "podcasts\\.example\\.org/show/(?P<id>\\d+)", "url": "https://api.example.org/shows/{id}/episodes",
              "items": "episodes", "next": "next", "sort": "date",
              "fields": {"title": "name", "duration": {"path": "length_ms", "divide": 1000}, "date": "published"}}]
  ```
- **Velden**: `id`, `title`, `author`, `narrator`, `description`, `series`, `series_part`, `publisher`, `isbn`, `language` (een code, een taalnaam of een MARC-code), `year`, `cover_url`, `url`, `category`, `tracks`, `duration` (seconden), plus `age_groups` en `subjects` (lijsten: leeftijden zoals `2-4`, en onderwerpen of tags die thema's, een categorie en een leeftijd worden). Een veld is
  - een reguliere expressie (HTML; de eerste groep, of de hele match),
  - een pad (JSON): `name`, `authors[].name`, `people[role=author].name` (alleen items in de lijst waarvan `role` gelijk is aan, of bevat, `author`),
  - `{"after_label": "Age"}` (HTML): de tekstregels na dat label op de pagina, tot het volgende van de `labels`; een lijst van labels leest ze allemaal,
  - of een lijst hiervan: de eerste die iets vindt wordt gebruikt.

  Een veld dat als object is geschreven kan ook hebben: `pattern` (alleen bewaren wat past; de eerste groep als die er is), `before` (afknippen bij een teken), `replace` (een lijst van `[pattern, replacement]`), `format` (`"https://example.org{}"`, of `"{first_name} {last_name}"` voor een object), `join` (`true` voor `", "`, of een scheidingsteken), `limit` (de eerste paar waarden), `single` (alleen als er precies één waarde is), `largest` + `take` (het object met de grootste waarde van een sleutel, dan een van zijn sleutels: de grootste afbeelding), `divide` (milliseconden naar seconden) en `json` (de tekst is een JSON-lijst).
- **`auth`** (optioneel) voor API's die een sleutel nodig hebben: `{"type": "client_credentials", "token_url": "https://…", "id_env": "EXAMPLE_ID", "secret_env": "EXAMPLE_SECRET"}`; de sleutel en het secret worden uit die instellingen gelezen, nooit uit het bestand.

De bestanden in [`app/metadata_sources/`](../app/metadata_sources) laten elke optie in gebruik zien, en kant-en-klare bestanden voor een aantal landen staan in [`examples/sources/`](../examples/sources). Leeftijden, thema's en categorie worden voor elke bron op dezelfde manier afgeleid. Lees de voorwaarden van een site voordat je hem toevoegt, en houd `interval` vriendelijk.

## Yoto-iconenpakket

Trackiconen voor de Yoto-ZIP's komen uit de openbare iconenbibliotheek van Yoto (ongeveer 500 pixeliconen van dieren, voertuigen, de maan…). De server heeft geen Yoto-account nodig: je downloadt het pakket één keer op een willekeurige computer en kopieert het naar de datamap.

```bash
# any Yoto API access token, e.g. from a Yoto MYO tool you already use; it is not stored
YOTO_TOKEN=… python tools/fetch_yoto_icons.py ./yoto-icons
scp -r yoto-icons server:/opt/story-shelf/data/      # → DATA_DIR/yoto-icons/index.json + *.png
```

Zonder het pakket krijgt elke track een pixelcijfer. De iconen zijn van Yoto; ze worden alleen gebruikt in de ZIP's voor je eigen Yoto-kaarten.

## Op mijn Yoto zetten

Met `YOTO_CLIENT_ID` ingesteld kunnen leden hun **eigen** Yoto-account koppelen (Instellingen → Yoto, of de knop op een boekpagina) en er met één tik een boek op zetten, zonder browserextensie. **De server downloadt of verwerkt de audio nooit**, ook niet tijdelijk:

- De eerste keer logt het lid in bij Telegram **in de eigen browser, met het eigen account** (telefoonnummer, code, en het wachtwoord voor tweestapsverificatie als dat er is). De browser praat rechtstreeks met Telegram; de sessie wordt alleen in die browser bewaard (IndexedDB) en komt nooit op de server. *Uitloggen bij Telegram op dit apparaat* beëindigt hem.
- Bij **Op mijn Yoto zetten** leest de browser de Yoto-ZIP van het boek in stukken uit het kanaal (of het bericht zelf als dat een ZIP of één audiobestand is) en uploadt elke track rechtstreeks naar Yoto. Het lid moet lid zijn van het kanaal; is dat niet zo, dan zegt de pagina dat. RAR- en 7z-berichten zonder Yoto-ZIP kunnen niet in de browser worden gelezen.
- Leden kunnen in plaats daarvan ook een Yoto-ZIP of audiobestanden kiezen die op hun apparaat staan.

De browserclient is [mtcute](https://github.com/mtcute/mtcute) (MIT), gebundeld in `app/static/vendor/` door `tools/tg-client/build.sh`; hij laadt alleen als iemand op de knop tikt. Hij vraagt Yoto alleen om de eenmalige uploadadressen, uploadt dan de cover en een icoon per track en maakt de *Make Your Own*-kaart aan. Boeken met meer dan 100 tracks worden meerdere kaarten. Het lid koppelt de kaart aan een lege Yoto-kaart in de Yoto-app. De voortgang staat op de boekpagina en het lid krijgt een melding als het klaar is.

De Content-Security-Policy van de pagina staat de browser dan toe verbinding te maken met het uploadadres van Yoto (`YOTO_UPLOAD_ORIGIN`, standaard `https://yoto-media-api-prod-uploads.s3.eu-west-2.amazonaws.com`) en met de webservers van Telegram (`wss://*.web.telegram.org`), plus WebAssembly (`'wasm-unsafe-eval'`, voor de versleuteling van Telegram), en verder niets. Mocht Yoto het ooit verplaatsen, dan mislukken uploads met "Yoto gave an unexpected upload address" in de log; zet `YOTO_UPLOAD_ORIGIN` dan op het nieuwe adres.

1. Log in op [dashboard.yoto.dev](https://dashboard.yoto.dev) en maak een app aan (of gebruik de app die je al hebt).
2. Voeg `https://<your SITE_URL>/yoto/callback` toe als **Allowed Callback URL**.
3. Zet de client-ID in `.env` als `YOTO_CLIENT_ID` en herstart.

Leden loggen in bij Yoto zelf (OAuth met PKCE); de bibliotheek ziet nooit hun Yoto-wachtwoord. Ze vraagt alleen om `user:content:manage offline_access`, slaat de tokens versleuteld op met een sleutel die is afgeleid van `SECRET_KEY` (`SECRET_KEY` wijzigen betekent dat iedereen opnieuw koppelt), en gebruikt ze alleen voor de eigen kaarten van dat lid; ze komen nooit in de browser. *Yoto ontkoppelen* verwijdert ze. Elk lid kan drie boeken tegelijk onderweg hebben; een upload die de browser niet afmaakt wordt na 6 uur opgegeven.

Trackiconen: het icoon dat een redacteur of beheerder voor die track heeft gekozen (tik op een icoon in de tracklijst van een boek; een bijdrager kan dat doen voor de boeken die hij heeft toegevoegd: een icoon uit de bibliotheek van Yoto, of een eigen afbeelding), anders een passend icoon uit de openbare bibliotheek van Yoto als het iconenpakket is geïnstalleerd (geen upload nodig), anders het icoon dat de website voor die track toont, anders een pixelcijfer. Elk eigen icoon wordt één keer per lid geüpload.

**Eén kaart met meerdere boeken (Mijn kaarten).** Leden kunnen meerdere boeken op één kaart zetten: een hele serie (*Maak één Yoto-kaart van deze reeks* op een seriepagina), of een paar korte verhalen (*Aan een kaart met meer boeken toevoegen* op de pagina van een boek). Elk boek wordt één hoofdstuk met zijn tracks, zodat de skipknop van de speler naar het volgende boek gaat. Een lid kan ook een paar tracks van een boek kiezen (*Of kies tracks*), bijvoorbeeld een paar nummers van een album: elke gekozen track wordt een eigen hoofdstuk, en alleen de gekozen tracks komen op de Yoto van het lid. De beschrijving van de kaart noemt de boeken en gekozen tracks. Niets wordt twee keer geüpload (de kaartpagina vraagt de server vlak voor het uploaden wat er per track nog ontbreekt). Yoto zegt niet hoe lang het uploads bewaart die op geen enkele kaart staan, dus voordat een kaart op Yoto wordt gezet vraagt de server Yoto, hooguit één keer per dag per track, of de gebruikte tracks er nog zijn; verdwenen tracks worden eerst opnieuw geüpload: de kaart hergebruikt de tracks die *Op mijn Yoto zetten* op het account van het lid heeft achtergelaten. Een boek dat nog niet op de Yoto van het lid staat, wordt daar eerst op gezet als het lid de kaart op Yoto zet, door de eigen browser met het eigen Telegram-account (zonder een kaart van het boek zelf); zonder Telegram in de browser zet het lid het eerst vanaf de eigen pagina van het boek op Yoto. Yoto staat 100 tracks per kaart toe. De kaart wijzigen (volgorde, boeken, cover) en op *De kaart op mijn Yoto bijwerken* drukken wijzigt dezelfde kaart. Bij het verwijderen van een kaart wordt gevraagd of hij ook van het Yoto-account van het lid moet worden verwijderd (standaard aangevinkt); de geüploade tracks blijven op het account, zodat een nieuwe kaart ze weer kan gebruiken.

Als iemand een trackicoon wijzigt, worden de kaarten die leden met *Op mijn Yoto zetten* hebben gemaakt opnieuw naar Yoto gestuurd met de nieuwe iconen, een minuut na de laatste wijziging. Alleen de iconen veranderen; de audio blijft op Yoto. Dit overschrijft ook wijzigingen die een lid in de Yoto-app aan die kaart heeft gedaan (titel, volgorde). Kaarten die met de Yoto-ZIP en de extensie MYO Magic zijn gemaakt, zijn niet te bereiken: die leden importeren de ZIP opnieuw (een beheerder kan hem opnieuw maken met *Yoto-ZIP opnieuw maken*).

## Datamap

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

Eigendom van uid/gid `10001`, modus `700`.
