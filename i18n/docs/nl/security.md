# Beveiliging

Story Shelf is gebouwd om standaard veilig te zijn voor een kleine, besloten groep. Deze pagina legt uit wat er beschermd wordt en hoe. Ook staat er praktisch advies in voor **degene die de site host**, want die draagt het meeste risico.

- [Wat de app doet om je te beschermen](#what-the-app-does-to-protect-you)
- [Dreigingsmodel](#threat-model)
- [Advies voor degene die de site host](#advice-for-the-person-hosting-the-site)
- [Checklist voor een veilige installatie](#hardening-checklist)
- [Een probleem melden](#reporting-a-problem)

---

## Wat de app doet om je te beschermen

### Accounts en sessies
- **Alleen op uitnodiging.** Niemand komt binnen zonder dat een beheerder het verzoek goedkeurt. Er is helemaal geen openbare inhoud; elke pagina behalve inloggen/toegang aanvragen vereist een account, ook covers en voorproefjes.
- **Wachtwoorden** worden gehasht met **scrypt** (N=2¹⁵, r=8, p=1, willekeurige salt). De minimale lengte is 10 tekens (12 voor de eerste beheerder), en makkelijk te raden wachtwoorden worden geweigerd.
- **Bescherming tegen raden**: 20 pogingen per IP per 15 minuten, en een account wordt 15 minuten geblokkeerd na 8 verkeerde wachtwoorden. Onbekende en bekende e-mailadressen kosten even veel tijd en geven hetzelfde antwoord, zodat aanvallers niet kunnen uitzoeken welke accounts bestaan. Toegang aanvragen verraadt niet of een adres al geregistreerd is.
- **Sessies** zijn ondertekend, `HttpOnly`, `Secure` (op HTTPS) en `SameSite=Lax`. Bij het inloggen wordt de sessie vernieuwd (geen session fixation). Zonder "Ingelogd blijven" verloopt hij na 12 uur.
- **Sessies intrekken**: een wachtwoord wijzigen of resetten, blokkeren of "Overal uitloggen" maakt alle bestaande sessies van dat lid meteen ongeldig.
- **CSRF**: elk verzoek dat iets verandert heeft een token per sessie nodig.
- **Beheerpagina's** vereisen een beheerdersaccount. Zet in je reverse proxy een extra login met 2FA voor `/admin` (zie hieronder); het Traefik-script geeft `/admin` daarvoor een eigen router. Beheerders kunnen zichzelf niet blokkeren, degraderen of verwijderen, en de laatste beheerder kan zijn account niet verwijderen.
- **Activiteitenlog** van elke beheerhandeling.

### Webbeveiliging
- Strikte **Content-Security-Policy**: alleen de eigen scripts, stijlen, afbeeldingen en media van de site. Geen inline scripts, geen bronnen van derden, geen CDN's en geen externe lettertypen, dus geen tracking. `frame-ancestors 'none'` blokkeert clickjacking.
- `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` (Telegram en andere sites zien nooit van welke pagina een link kwam), een beperkende `Permissions-Policy`, `Cross-Origin-Opener/Resource-Policy`, HSTS op HTTPS.
- **Niet geïndexeerd**: `X-Robots-Tag: noindex, nofollow, noarchive` op elk antwoord, `robots.txt` verbiedt alles, en `<meta name="robots">`. De site verschijnt niet in zoekmachines.
- HTML-pagina's worden verstuurd met `Cache-Control: no-store`, zodat gedeelde computers geen ledenpagina's in hun cache bewaren.
- Alle uitvoer wordt ge-escaped door de auto-escaping van Jinja. Alle SQL is geparametriseerd; dynamische kolomnamen worden tegen het schema gecontroleerd.
- Bescherming tegen open redirects op `next=`-links; er zijn geen API-documentatie-endpoints bereikbaar.

### Bestanden uit het kanaal (onbetrouwbare invoer)
Alles wat in het kanaal geplaatst wordt, wordt als vijandig behandeld:
- Groottelimiet vóór het downloaden (`MAX_FILE_MB`).
- Archieven: de totale uitgepakte grootte en het aantal bestanden worden **vóór** het uitpakken gecontroleerd (bescherming tegen zipbommen). Items die buiten de werkmap zouden komen (`../`, absolute paden) worden overgeslagen, symlinks worden verwijderd, en een liegende ZIP-header breekt het uitpakken af.
- Afbeeldingen worden gedecodeerd met een pixellimiet (bescherming tegen decompressiebommen) en **opnieuw gecodeerd** naar een verse JPEG. Metadata en alles wat in het origineel verstopt zat, verdwijnt.
- Voorproefjes worden door ffmpeg opnieuw gecodeerd, zonder metadata. Subprocessen hebben time-outs.
- Werkmappen worden na elk bestand verwijderd. De luisterboeken zelf worden **nooit opgeslagen** op de server, alleen metadata, een cover en een voorproefje van 30 seconden. Yoto-ZIP's worden in de werkmap gebouwd, naar het kanaal geüpload en daarna verwijderd (alleen lokale *test*-imports houden ze, in `yoto-local/`, tot je het boek verwijdert).
- De bot heeft alleen het recht *Post messages* nodig: hij kan **zijn eigen** berichten plaatsen en verwijderen (de Yoto-ZIP's en op de site geüploade boeken), nooit die van anderen. Zijn Yoto-ZIP's worden herkend en nooit als boek verwerkt.
- **Boek uploaden** (alleen beheerders, met CSRF-controle): alleen audio-, boek- en archiefbestanden, namen ontdaan van paden en onveilige tekens, totale grootte binnen `MAX_FILE_MB`, elk stuk hooguit 16 MB en alleen toegevoegd op precies de positie die de server verwacht. Stukken komen in `DATA_DIR/uploads/<random id>/` en worden verwijderd zodra de bot het bestand geplaatst heeft (onafgemaakte uploads na 24 uur). Het geplaatste bestand doorloopt daarna dezelfde controles als elk kanaalbericht.

### Downloaden van de site
- Staat voor elk account uit tot een beheerder het per account aanzet (Beheer → Leden). Zonder die toestemming antwoordt `/book/<id>/download` met 403.
- Het bestand wordt met de Telegram-sessie van de app uit het kanaal gelezen en meteen doorgestuurd naar de browser; er wordt niets naar schijf geschreven. Alleen berichten van het boek zelf (het oorspronkelijke bericht en zijn Yoto-ZIP's) kunnen worden opgehaald, nooit een willekeurig bericht.
- Elke download wordt vastgelegd (activiteitenlog, `book.download`); leden kunnen er 25 per dag doen.

### Importeren uit een link
- Alleen beheerders (met CSRF-controle). Logins voor winkels worden versleuteld met een sleutel afgeleid van `SECRET_KEY` (Fernet) en nooit naar een pagina gestuurd; voor een download wordt alleen de login van die winkel in een configuratiebestand gezet, in een privé werkmap (`0700`/`0600`) die daarna wordt verwijderd. De uitvoer van het programma wordt gelogd met de logingegevens gemaskeerd.
- Voor Storytel logt de app zelf ook met die login in, alleen om het geïmporteerde boek op de boekenplank te zetten en er daarna weer af te halen (`app/store_shelf.py`); verder wordt niets gelezen of gewijzigd.
- audiobook-dl draait als de app-gebruiker in een eigen Python-omgeving, met een minimale omgeving en een tijdslimiet. De bestanden gaan door dezelfde kanaalimport als elk bericht en worden verwijderd zodra ze geplaatst zijn.

### Uitgaande verzoeken
- De app neemt alleen contact op met Telegram en de metadatabronnen die je aanzet (Storytel, BookBeat, Spotify, Apple, Muziekweb, LibriVox, Open Library; zie `METADATA_SOURCES`). Zoekopdrachten sturen **alleen de titel en auteur** van een boek, nooit iets over leden, en zijn per bron begrensd. Resultaten worden als onbetrouwbaar behandeld: HTML wordt verwijderd, links blijven alleen staan naar de eigen websites van de bronnen, en covers worden alleen gedownload van hun bekende afbeeldingshosts.
- Bij het ophalen van een afbeelding (cover-URL, metadata-cover) worden privé-, loopback-, link-local- en gereserveerde adressen geweigerd, ook na redirects (bescherming tegen SSRF), wordt de grootte begrensd en het resultaat opnieuw gecodeerd. Covervoorbeelden in het beheergedeelte worden door de server opgehaald en opnieuw gecodeerd, zodat de browser nooit afbeeldingen van buiten laadt en de strikte CSP intact blijft.
- Meldingen aan de beheerder bevatten nooit e-mailadressen of wachtwoorden.
- **Op mijn Yoto zetten** (alleen met `YOTO_CLIENT_ID`): leden loggen in bij Yoto zelf (OAuth-autorisatiecode met PKCE en een `state`-controle); de app ziet nooit Yoto-wachtwoorden. Tokens worden **versleuteld** opgeslagen (Fernet, sleutel afgeleid van `SECRET_KEY`), onder een slot vernieuwd (Yoto-refreshtokens zijn eenmalig) en verwijderd bij *Yoto ontkoppelen*, bij het verwijderen van het account, of als Yoto ze weigert. De server roept alleen `login.yotoplay.com` en `api.yotoplay.com` aan en **downloadt of verwerkt nooit audio**: de browser van het lid leest de Yoto-ZIP van het eigen apparaat en uploadt de tracks rechtstreeks naar het eenmalige adres dat Yoto uitdeelt. De server geeft alleen adressen op de uploadhost van Yoto door (`YOTO_UPLOAD_ORIGIN`), wat ook het enige adres buiten de site is waarmee de CSP de pagina laat verbinden. Tokens komen nooit in de browser. De app maakt alleen kaarten op het eigen account van het lid.
- **Track-iconen** die leden uploaden worden gedecodeerd met Pillow (max. 5 MB, limiet tegen decompressiebommen), opnieuw gecodeerd naar een PNG van 16x16 en opgeslagen onder een hashnaam; de geüploade bytes worden nooit bewaard of uitgeserveerd. Elke wijziging staat in het activiteitenlog.
- **Telegram in de browser van het lid** (voor *Op mijn Yoto zetten*): leden loggen bij Telegram in met hun eigen account, in hun eigen browser, rechtstreeks bij de servers van Telegram. De inlogcode, het wachtwoord en de sessie komen nooit op de server van de bibliotheek; de sessie staat in de IndexedDB van die browser en wordt alleen gebruikt om de berichten te lezen van boeken die het lid op Yoto zet. Het app-id (`TG_WEB_API_ID`/`TG_WEB_API_HASH`) is zichtbaar voor ingelogde leden, zoals bij elke Telegram-webclient; het geeft geen toegang tot de bot of tot een account. Omdat een script op de site die sessie kan gebruiken, is de strikte CSP (`script-src 'self'`, geen inline scripts) hier extra belangrijk; `'wasm-unsafe-eval'` staat alleen WebAssembly toe, geen JavaScript-`eval`.
- **Telegram voor leden**: de bot koppelt een privéchat alleen aan een account met een eenmalige code (15 minuten geldig, in constante tijd vergeleken) van de eigen instellingenpagina van dat lid. Hij reageert alleen op `/start` en `/stop`.

### Container
- Draait als gebruiker zonder rechten (uid 10001), met een **alleen-lezen root-bestandssysteem**, **alle Linux-capabilities ingetrokken**, `no-new-privileges`, geheugen- en proceslimieten, en `tini` als init.
- Geen Docker-socket en geen hostpaden behalve de eigen datamap.
- De poort wordt nooit op internet gepubliceerd: Compose bindt aan `127.0.0.1`, het Traefik-script gebruikt alleen het interne Docker-netwerk.
- `X-Forwarded-For` wordt alleen vertrouwd vanuit het netwerk van de reverse proxy (`FORWARDED_ALLOW_IPS`), zodat limieten niet te omzeilen zijn met vervalste headers.

### Privacy (AVG)
- Dataminimalisatie: naam, e-mail, optioneel Telegram-gebruikersnaam, voornamen/bijnamen van kinderen, favorieten, downloads, recensies, feedback. Geen tracking, geen analytics, geen verzoeken naar derden vanuit de browser.
- Leden kunnen zelf **al hun gegevens downloaden** (JSON) en **hun account verwijderen**.

---

## Dreigingsmodel

| Dreiging | Maatregel |
|---|---|
| Buitenstaander die wachtwoorden raadt | Limieten, accountblokkering, sterke hashing, alleen op uitnodiging, optioneel IP's blokkeren in de proxy (CrowdSec, fail2ban) |
| Gestolen sessiecookie | HttpOnly/Secure-cookies, alleen HTTPS, "Overal uitloggen", korte sessies zonder "Ingelogd blijven" |
| Kwaadwillend lid (XSS via een recensie enz.) | Auto-escaping + strikte CSP zonder inline scripts |
| Gekaapt beheerdersaccount | Extra login met 2FA voor `/admin` in de proxy; activiteitenlog; weinig beheerders |
| Kwaadaardig bestand in het kanaal | Limieten, veilig uitpakken, opnieuw coderen, container zonder rechten en alleen-lezen |
| Server overgenomen via de app | Geen root, geen capabilities, alleen-lezen bestandssysteem, geen Docker-socket, afgeschermd netwerk |
| Datalek via back-ups | Back-ups bevatten alleen hashes; bewaar ze versleuteld en buiten de deur |
| Zoekmachines / linkvoorbeelden die de site blootgeven | Overal noindex, `no-referrer`, elke pagina vraagt om inloggen |
| Je thuis-IP wordt zichtbaar | Gebruik een proxy/CDN en publiceer het IP van de server niet |

Buiten de scope: het beveiligen van het Telegram-kanaal zelf (daarvoor geldt de beveiliging van Telegram), en kwaadwillende beheerders.

---

## Advies voor degene die de site host

Jij draait de server, bezit het domein, beheert het kanaal en hebt ieders gegevens in handen. Daarmee ben jij juridisch en technisch het meest kwetsbaar. Neem deze punten serieus.

### 1. Inhoud en auteursrecht: jij bent verantwoordelijk
- **Deel alleen audio die je mag delen**: je eigen opnames, werken in het publieke domein, of materiaal waarvan de licentie delen in je groep toestaat. Commerciële luisterboeken en audio van audiospelers voor kinderen zijn meestal auteursrechtelijk beschermd. Een exemplaar kopen geeft je zelden het recht om het met andere gezinnen te delen, ook niet privé.
- Beschermd materiaal delen kan leiden tot verwijderverzoeken, het kwijtraken van je Telegram-account of kanaal, claims van rechthebbenden, en in sommige landen boetes of strafrechtelijke aansprakelijkheid. "Het was een besloten groep" is over het algemeen **geen** juridisch verweer.
- De site host de bestanden niet, maar door de catalogus, de bot en het kanaal te draaien ben jij nog steeds degene die het delen mogelijk maakt.
- Verwijder inhoud snel als daarom gevraagd wordt, en bewaar het *Activiteitenlog* zodat je kunt laten zien wat je gedaan hebt.
- Twijfel je, vraag dan een jurist in je land voordat je mensen uitnodigt.

### 2. Houd je identiteit gescheiden
- Overweeg een **apart Telegram-account** (met een eigen telefoonnummer) als eigenaar van het kanaal en om de API-sleutels aan te maken, in plaats van je persoonlijke account.
- Zet in het kanaal **"Sign messages" uit**. Gebruik een neutrale kanaalnaam en beschrijving zonder je naam.
- Gebruik een domein/subdomein zonder je naam erin. Zet **WHOIS-privacy** aan bij je registrar.
- Gebruik niet je persoonlijke e-mailadres voor het beheerdersaccount als je dingen gescheiden wilt houden.

### 3. Bescherm je netwerk en server
- **Stel de app-poort nooit direct open.** Alleen je HTTPS-reverse-proxy hoort bereikbaar te zijn.
- Zet een proxy/CDN ervoor (bijvoorbeeld Cloudflare met proxy aan). Bezoekers en iedereen die het domein opzoekt zien dan het IP van het CDN, niet je thuis-IP. Publiceer het IP van de server ook nergens anders: geen DNS-records zonder proxy voor dezelfde host, en geen directe links.
- Op een thuisserver: draai de site op een machine/VM waar je persoonlijke bestanden niet op staan. Zet die het liefst in een apart netwerksegment (VLAN/DMZ).
- Houd het host-OS, Docker en het image **up-to-date** (bouw elke maand opnieuw; Dependabot helpt). Zet automatische beveiligingsupdates aan op de host.
- In de proxy: blokkeer misbruikende IP's (bijvoorbeeld met **CrowdSec** of **fail2ban**) en zet een **login met 2FA** voor `/admin` (bijvoorbeeld Authelia of Authentik als forward-auth).
- Geef de bot in het kanaal alleen **Post messages** (voor de Yoto-ZIP's) en zet "join groups" uit in @BotFather.

### 4. Bescherm de gegevens die je over anderen hebt
- Onder de AVG ben jij de **verwerkingsverantwoordelijke** voor de gegevens van je leden. Verzamel zo weinig mogelijk (de app doet dat al), vertel leden wat je opslaat (de pagina Instellingen doet dat), en verwijder accounts op verzoek.
- **Versleutel back-ups** en bewaar ze buiten de deur. Een gestolen back-up verraadt namen, e-mailadressen en waar gezinnen naar luisterden.
- Beperk het aantal beheerders. Iedereen met beheerrechten ziet e-mailadressen en downloadgeschiedenis.
- Deel geen screenshots van het beheergedeelte.

### 5. Geheimen
- `.env` heeft `chmod 600`, wordt nooit gecommit, en nooit in chats of issues geplakt.
- Als een geheim uitlekt:
  - `SECRET_KEY`: vervang hem. Iedereen wordt uitgelogd.
  - `TG_BOT_TOKEN`: gebruik in @BotFather `/revoke` en werk daarna `.env` bij.
  - `TG_API_HASH`: via my.telegram.org, werk daarna `.env` bij.
  - Bekijk in elk geval ook het *Activiteitenlog*.
- Verwijder `SETUP_TOKEN` nadat de eerste beheerder is aangemaakt.
- Gebruik een wachtwoordmanager en een uniek wachtwoord voor het beheerdersaccount; zet 2FA aan op je proxy-login, GitHub, je registrar, je DNS/CDN-provider en Telegram (verificatie in twee stappen).

### 6. Zorg voor een exitplan
Weet hoe je alles snel offline haalt:
1. Stop de container: `docker rm -f story-shelf`.
2. Verwijder het kanaal of trek de uitnodigingslink in Telegram in.
3. Verwijder het DNS-record.
4. Verwijder `data/` en de back-ups als dat nodig is.

---

## Checklist voor een veilige installatie

- [ ] Alleen HTTPS; HTTP stuurt door; app-poort niet bereikbaar van buitenaf
- [ ] Proxy/CDN verbergt het IP van de server; WHOIS-privacy aan
- [ ] `/admin` achter een extra login met 2FA in de proxy
- [ ] CrowdSec of fail2ban actief op de proxy
- [ ] `SECRET_KEY` willekeurig en geheim; `SETUP_TOKEN` verwijderd
- [ ] `.env` en `data/` hebben modus 600/700 en zijn van uid 10001
- [ ] Aparte Telegram-identiteit voor het kanaal; "Sign messages" uit; bot met alleen *Post messages*; `/setjoingroups` uitgezet
- [ ] Versleutelde, externe, geteste back-ups
- [ ] Maandelijks opnieuw bouwen/bijwerken; Dependabot-PR's nagekeken
- [ ] Alleen inhoud die je mag delen

## Een probleem melden

Een beveiligingsprobleem gevonden? Open geen openbaar issue. Neem rechtstreeks contact op met de eigenaar van de repository. Zie [SECURITY.md](../SECURITY.md).
