# Sicherheit

Story Shelf ist so gebaut, dass es für eine kleine, private Gruppe von Haus aus sicher ist. Diese Seite erklärt, was geschützt wird und wie. Außerdem gibt sie praktische Ratschläge für **die Person, die die Website hostet**, denn sie trägt das meiste Risiko.

- [Was die App zu deinem Schutz tut](#what-the-app-does-to-protect-you)
- [Bedrohungsmodell](#threat-model)
- [Ratschläge für die Person, die die Website hostet](#advice-for-the-person-hosting-the-site)
- [Checkliste zur Härtung](#hardening-checklist)
- [Ein Problem melden](#reporting-a-problem)

---

## Was die App zu deinem Schutz tut

### Konten und Sitzungen
- **Nur auf Einladung.** Niemand kommt hinein, ohne dass ein Admin die Anfrage freigibt. Es gibt überhaupt keine öffentlichen Inhalte; jede Seite außer Anmelden/Zugang anfragen erfordert ein Konto, auch Cover und Hörproben.
- **Passwörter** werden mit **scrypt** gehasht (N=2¹⁵, r=8, p=1, zufälliges Salt). Die Mindestlänge beträgt 10 Zeichen (12 für den ersten Admin), und leicht zu erratende Passwörter werden abgelehnt.
- **Schutz vor Brute Force**: 20 Versuche pro IP in 15 Minuten, und ein Konto wird nach 8 falschen Passwörtern für 15 Minuten gesperrt. Unbekannte und bekannte E-Mail-Adressen brauchen gleich lang und bekommen dieselbe Antwort, sodass Angreifer nicht herausfinden können, welche Konten existieren. Zugang anfragen verrät nicht, ob eine Adresse schon registriert ist.
- **Sitzungen** sind signiert, `HttpOnly`, `Secure` (unter HTTPS) und `SameSite=Lax`. Bei der Anmeldung wird die Sitzung neu erzeugt (keine Session Fixation). Ohne „Angemeldet bleiben“ läuft sie nach 12 Stunden ab.
- **Sitzungen widerrufen**: Passwort ändern oder zurücksetzen, sperren oder „Überall abmelden“ macht alle bestehenden Sitzungen dieses Mitglieds sofort ungültig.
- **CSRF**: Jede Anfrage, die etwas ändert, braucht ein Token pro Sitzung.
- **Admin-Seiten** erfordern ein Administratorkonto. Setze im Reverse Proxy einen zusätzlichen Login mit 2FA vor `/admin` (siehe unten); das Traefik-Skript gibt `/admin` dafür einen eigenen Router. Admins können sich nicht selbst sperren, herabstufen oder löschen, und der letzte Admin kann sein Konto nicht löschen.
- **Aktivitätsprotokoll** jeder administrativen Aktion.

### Web-Härtung
- Strenge **Content-Security-Policy**: nur die eigenen Skripte, Stile, Bilder und Medien der Website. Keine Inline-Skripte, keine Ressourcen von Dritten, keine CDNs und keine externen Schriften, also kein Tracking. `frame-ancestors 'none'` blockiert Clickjacking.
- `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` (Telegram und andere Websites sehen nie, von welcher Seite ein Link kam), eine restriktive `Permissions-Policy`, `Cross-Origin-Opener/Resource-Policy`, HSTS unter HTTPS.
- **Nicht indexiert**: `X-Robots-Tag: noindex, nofollow, noarchive` bei jeder Antwort, `robots.txt` verbietet alles, dazu `<meta name="robots">`. Die Website taucht nicht in Suchmaschinen auf.
- HTML-Seiten werden mit `Cache-Control: no-store` gesendet, damit gemeinsam genutzte Computer keine Mitgliederseiten im Cache behalten.
- Alle Ausgaben werden durch das Auto-Escaping von Jinja maskiert. Alles SQL ist parametrisiert; dynamische Spaltennamen werden gegen das Schema geprüft.
- Schutz vor offenen Weiterleitungen bei `next=`-Links; es sind keine Endpunkte mit API-Dokumentation erreichbar.

### Dateien aus dem Kanal (nicht vertrauenswürdige Eingaben)
Alles, was im Kanal gepostet wird, gilt als feindlich:
- Größenlimit vor dem Download (`MAX_FILE_MB`).
- Archive: Gesamtgröße nach dem Entpacken und Dateianzahl werden **vor** dem Entpacken geprüft (Schutz vor Zip-Bomben). Einträge, die aus dem Arbeitsordner ausbrechen würden (`../`, absolute Pfade), werden übersprungen, Symlinks entfernt, und ein lügender ZIP-Header bricht das Entpacken ab.
- Bilder werden mit einem Pixellimit dekodiert (Schutz vor Dekompressionsbomben) und **neu kodiert** zu einem frischen JPEG. Metadaten und alles im Original Versteckte fallen weg.
- Hörproben werden von ffmpeg neu kodiert, ohne Metadaten. Unterprozesse haben Zeitlimits.
- Arbeitsordner werden nach jeder Datei gelöscht. Die eigentlichen Hörbücher werden **nie auf dem Server gespeichert**, nur Metadaten, ein Cover und eine 30-sekündige Hörprobe. Yoto-ZIPs werden im Arbeitsordner gebaut, in den Kanal hochgeladen und dann gelöscht (nur lokale *Test*-Importe behalten ihre, in `yoto-local/`, bis du das Buch entfernst).
- Der Bot braucht nur das Recht *Post messages*: Er kann **seine eigenen** Nachrichten posten und entfernen (die Yoto-ZIPs und auf der Website hochgeladene Bücher), nie die von anderen. Seine Yoto-ZIPs werden erkannt und nie als Bücher verarbeitet.
- **Upload a book** (nur Admins, mit CSRF-Prüfung): nur Audio-, Buch- und Archivdateien, Namen ohne Pfade und unsichere Zeichen, Gesamtgröße innerhalb von `MAX_FILE_MB`, jedes Stück höchstens 16 MB und nur genau an der Stelle angehängt, die der Server erwartet. Stücke landen in `DATA_DIR/uploads/<random id>/` und werden gelöscht, sobald der Bot die Datei gepostet hat (unfertige Uploads nach 24 Stunden). Die gepostete Datei durchläuft danach dieselben Prüfungen wie jeder Kanalbeitrag.

### Herunterladen von der Website
- Für jedes Konto ausgeschaltet, bis ein Admin es pro Konto einschaltet (Verwaltung → Mitglieder). Ohne das antwortet `/book/<id>/download` mit 403.
- Die Datei wird mit der Telegram-Sitzung der App aus dem Kanal gelesen und direkt an den Browser weitergereicht; nichts wird auf die Festplatte geschrieben. Nur Beiträge des Buches selbst (der ursprüngliche Beitrag und seine Yoto-ZIPs) können abgerufen werden, nie eine beliebige Nachricht.
- Jeder Download wird erfasst (Aktivitätsprotokoll, `book.download`); Mitglieder können 25 pro Tag machen.

### Import aus einem Link
- Nur Admins (mit CSRF-Prüfung). Shop-Logins werden mit einem aus `SECRET_KEY` abgeleiteten Schlüssel verschlüsselt (Fernet) und nie an eine Seite gesendet; für einen Download wird nur der Login dieses Shops in eine Konfigurationsdatei in einem privaten Arbeitsordner (`0700`/`0600`) geschrieben, der danach gelöscht wird. Die Ausgabe des Programms wird mit maskierten Login-Daten protokolliert.
- Bei Storytel meldet sich die App selbst ebenfalls mit diesem Login an, nur um das importierte Buch ins Bücherregal zu legen und danach wieder herauszunehmen (`app/store_shelf.py`); sonst wird nichts gelesen oder geändert.
- audiobook-dl läuft als App-Benutzer in einer eigenen Python-Umgebung, mit minimaler Umgebung und Zeitlimit. Seine Dateien gehen durch denselben Kanalimport wie jeder Beitrag und werden nach dem Posten gelöscht.

### Ausgehende Anfragen
- Die App kontaktiert nur Telegram und die Metadatenquellen, die du einschaltest (Storytel, BookBeat, Spotify, Apple, Muziekweb, LibriVox, Open Library; siehe `METADATA_SOURCES`). Abfragen senden **nur Titel und Autor** eines Buches, nie etwas über Mitglieder, und sind pro Quelle begrenzt. Ergebnisse gelten als nicht vertrauenswürdig: HTML wird entfernt, Links bleiben nur zu den eigenen Websites der Quellen erhalten, und Cover werden nur von deren bekannten Bild-Hosts geladen.
- Beim Abrufen eines Bildes (Cover-URL, Metadaten-Cover) werden private, Loopback-, Link-Local- und reservierte Adressen abgelehnt, auch nach Weiterleitungen (Schutz vor SSRF), die Größe wird begrenzt und das Ergebnis neu kodiert. Cover-Vorschauen im Admin-Bereich werden vom Server abgerufen und neu kodiert, sodass der Browser nie externe Bilder lädt und die strenge CSP erhalten bleibt.
- Benachrichtigungen an den Admin enthalten nie E-Mail-Adressen oder Passwörter.
- **Auf meine Yoto** (nur mit `YOTO_CLIENT_ID`): Mitglieder melden sich bei Yoto selbst an (OAuth Authorization Code mit PKCE und `state`-Prüfung); die App sieht nie Yoto-Passwörter. Tokens werden **verschlüsselt** gespeichert (Fernet, Schlüssel aus `SECRET_KEY` abgeleitet), unter einer Sperre erneuert (Yoto-Refresh-Tokens sind nur einmal gültig) und bei *Disconnect Yoto*, beim Löschen des Kontos oder wenn Yoto sie ablehnt, gelöscht. Der Server ruft nur `login.yotoplay.com` und `api.yotoplay.com` auf und **lädt oder verarbeitet nie Audio**: Der Browser des Mitglieds liest die Yoto-ZIP vom eigenen Gerät und lädt die Tracks direkt an die einmalige Adresse hoch, die Yoto vergibt. Der Server reicht nur Adressen auf Yotos Upload-Host weiter (`YOTO_UPLOAD_ORIGIN`), was auch die einzige externe Adresse ist, mit der sich die Seite laut CSP verbinden darf. Tokens erreichen nie den Browser. Es werden nur Karten im eigenen Konto des Mitglieds erstellt.
- **Track-Icons**, die Mitglieder hochladen, werden mit Pillow dekodiert (max. 5 MB, Limit gegen Dekompressionsbomben), neu zu einem 16x16-PNG kodiert und unter einem Hash-Namen gespeichert; die hochgeladenen Bytes werden nie aufbewahrt oder ausgeliefert. Jede Änderung steht im Aktivitätsprotokoll.
- **Telegram im Browser des Mitglieds** (für *Auf meine Yoto*): Mitglieder melden sich mit ihrem eigenen Konto bei Telegram an, in ihrem eigenen Browser, direkt bei den Servern von Telegram. Anmeldecode, Passwort und Sitzung erreichen nie den Server der Bibliothek; die Sitzung liegt in der IndexedDB dieses Browsers und wird nur benutzt, um die Beiträge der Bücher zu lesen, die das Mitglied auf Yoto bringt. Die App-ID (`TG_WEB_API_ID`/`TG_WEB_API_HASH`) ist für angemeldete Mitglieder sichtbar, so funktioniert jeder Telegram-Webclient; sie gibt keinen Zugriff auf den Bot oder ein Konto. Weil ein Skript auf der Website diese Sitzung nutzen kann, ist die strenge CSP (`script-src 'self'`, keine Inline-Skripte) hier besonders wichtig; `'wasm-unsafe-eval'` erlaubt nur WebAssembly, kein JavaScript-`eval`.
- **Telegram für Mitglieder**: Der Bot verknüpft einen privaten Chat nur mit einem Konto über einen Einmalcode (15 Minuten gültig, in konstanter Zeit verglichen) von der eigenen Einstellungsseite dieses Mitglieds. Er beantwortet nichts außer `/start` und `/stop`.

### Container
- Läuft als unprivilegierter Benutzer (uid 10001), mit **schreibgeschütztem Root-Dateisystem**, **allen Linux-Capabilities entzogen**, `no-new-privileges`, Speicher- und Prozesslimits und `tini` als Init.
- Kein Docker-Socket und keine Host-Pfade außer dem eigenen Datenordner.
- Der Port wird nie ins Internet veröffentlicht: Compose bindet an `127.0.0.1`, das Traefik-Skript nutzt nur das interne Docker-Netzwerk.
- `X-Forwarded-For` wird nur aus dem Netzwerk des Reverse Proxys vertraut (`FORWARDED_ALLOW_IPS`), sodass Limits nicht mit gefälschten Headern umgangen werden können.

### Datenschutz (DSGVO)
- Datensparsamkeit: Name, E-Mail, optional Telegram-Benutzername, Vornamen/Spitznamen der Kinder, Favoriten, Downloads, Bewertungen, Feedback. Kein Tracking, keine Analyse, keine Anfragen an Dritte aus dem Browser.
- Mitglieder können **alle ihre Daten herunterladen** (JSON) und **ihr Konto löschen**, selbst.

---

## Bedrohungsmodell

| Bedrohung | Gegenmaßnahme |
|---|---|
| Außenstehende erraten Passwörter | Limits, Kontosperre, starkes Hashing, nur auf Einladung, optional IP-Sperren im Proxy (CrowdSec, fail2ban) |
| Gestohlenes Sitzungs-Cookie | HttpOnly/Secure-Cookies, nur HTTPS, „Überall abmelden“, kurze Sitzungen ohne „Angemeldet bleiben“ |
| Böswilliges Mitglied (XSS über eine Bewertung usw.) | Auto-Escaping + strenge CSP ohne Inline-Skripte |
| Kompromittiertes Admin-Konto | Zusätzlicher Login mit 2FA vor `/admin` im Proxy; Aktivitätsprotokoll; wenige Admins |
| Schädliche Datei im Kanal | Limits, sicheres Entpacken, Neukodierung, unprivilegierter schreibgeschützter Container |
| Server-Übernahme über die App | Kein Root, keine Capabilities, schreibgeschütztes Dateisystem, kein Docker-Socket, isoliertes Netzwerk |
| Datenleck über Backups | Backups enthalten nur Hashes; verschlüsselt und außer Haus aufbewahren |
| Suchmaschinen / Link-Vorschauen machen die Website sichtbar | Überall noindex, `no-referrer`, jede Seite braucht eine Anmeldung |
| Deine Heim-IP wird sichtbar | Proxy/CDN nutzen und die IP des Servers nicht veröffentlichen |

Nicht abgedeckt: der Schutz des Telegram-Kanals selbst (dafür gilt Telegrams eigene Sicherheit) und böswillige Administratoren.

---

## Ratschläge für die Person, die die Website hostet

Du betreibst den Server, besitzt die Domain, verwaltest den Kanal und hast die Daten aller. Damit bist du rechtlich und technisch am stärksten exponiert. Nimm diese Punkte ernst.

### 1. Inhalte und Urheberrecht: Du bist verantwortlich
- **Teile nur Audio, das du teilen darfst**: eigene Aufnahmen, gemeinfreie Werke oder Material, dessen Lizenz das Teilen in deiner Gruppe erlaubt. Kommerzielle Hörbücher und Audio von Kinder-Audioplayern sind meist urheberrechtlich geschützt. Ein gekauftes Exemplar gibt dir selten das Recht, es mit anderen Familien zu teilen, auch nicht privat.
- Das Teilen geschützter Inhalte kann zu Löschaufforderungen, dem Verlust deines Telegram-Kontos oder -Kanals, Forderungen von Rechteinhabern und in manchen Ländern zu Bußgeldern oder strafrechtlicher Haftung führen. „Es war eine geschlossene Gruppe“ ist in der Regel **keine** rechtliche Verteidigung.
- Die Website hostet die Dateien nicht, aber wer Katalog, Bot und Kanal betreibt, ermöglicht trotzdem das Teilen.
- Entferne Inhalte umgehend, wenn darum gebeten wird, und behalte das *Aktivitätsprotokoll*, damit du zeigen kannst, was du getan hast.
- Wenn du unsicher bist, frag eine Anwältin oder einen Anwalt in deinem Land, bevor du Leute einlädst.

### 2. Halte deine Identität getrennt
- Erwäge ein **separates Telegram-Konto** (mit eigener Telefonnummer), dem der Kanal gehört und mit dem du die API-Schlüssel erstellst, statt deines persönlichen Kontos.
- Lass im Kanal **„Sign messages“ ausgeschaltet**. Verwende einen neutralen Kanalnamen und eine Beschreibung ohne deinen Namen.
- Verwende eine Domain/Subdomain ohne deinen Namen. Aktiviere bei deinem Registrar den **WHOIS-Datenschutz**.
- Verwende für das Admin-Konto nicht deine persönliche E-Mail-Adresse, wenn du Trennung willst.

### 3. Schütze dein Netzwerk und deinen Server
- **Mach den App-Port nie direkt erreichbar.** Nur dein HTTPS-Reverse-Proxy sollte erreichbar sein.
- Setz einen Proxy/ein CDN davor (zum Beispiel Cloudflare mit aktiviertem Proxy). Besucher und alle, die die Domain nachschlagen, sehen dann die IP des CDN, nicht deine Heim-IP. Veröffentliche die IP des Servers auch nirgends sonst: keine DNS-Einträge ohne Proxy für denselben Host und keine direkten Links.
- Auf einem Heimserver: Betreib die Website auf einem Rechner/einer VM ohne deine persönlichen Dateien. Am besten in einem eigenen Netzwerksegment (VLAN/DMZ).
- Halte Host-Betriebssystem, Docker und das Image **aktuell** (monatlich neu bauen; Dependabot hilft). Aktiviere automatische Sicherheitsupdates auf dem Host.
- Im Proxy: Blockiere missbräuchliche IPs (zum Beispiel mit **CrowdSec** oder **fail2ban**) und setze einen **Login mit 2FA** vor `/admin` (zum Beispiel Authelia oder Authentik als Forward-Auth).
- Gib dem Bot im Kanal nur **Post messages** (für die Yoto-ZIPs) und schalte „join groups“ in @BotFather aus.

### 4. Schütze die Daten, die du über andere hast
- Nach der DSGVO bist du **Verantwortlicher** für die Daten deiner Mitglieder. Erhebe so wenig wie möglich (das tut die App schon), sag den Mitgliedern, was du speicherst (die Seite Einstellungen tut das), und lösche Konten auf Wunsch.
- **Verschlüssele Backups** und bewahre sie außer Haus auf. Ein gestohlenes Backup verrät Namen, E-Mail-Adressen und was Familien gehört haben.
- Begrenze die Zahl der Administratoren. Alle mit Admin-Rechten sehen E-Mail-Adressen und Download-Verlauf.
- Teile keine Screenshots des Admin-Bereichs.

### 5. Geheimnisse
- `.env` hat `chmod 600`, wird nie committet und nie in Chats oder Issues eingefügt.
- Wenn ein Geheimnis durchsickert:
  - `SECRET_KEY`: ersetzen. Alle werden abgemeldet.
  - `TG_BOT_TOKEN`: in @BotFather `/revoke` verwenden, dann `.env` aktualisieren.
  - `TG_API_HASH`: auf my.telegram.org, dann `.env` aktualisieren.
  - Prüfe in jedem Fall auch das *Aktivitätsprotokoll*.
- Entferne `SETUP_TOKEN`, nachdem der erste Admin angelegt ist.
- Verwende einen Passwortmanager und ein einzigartiges Passwort für das Admin-Konto; aktiviere 2FA für deinen Proxy-Login, GitHub, deinen Registrar, deinen DNS/CDN-Anbieter und Telegram (zweistufige Bestätigung).

### 6. Hab einen Ausstiegsplan
Wisse, wie du alles schnell abschaltest:
1. Container stoppen: `docker rm -f story-shelf`.
2. Den Kanal löschen oder den Einladungslink in Telegram widerrufen.
3. Den DNS-Eintrag entfernen.
4. `data/` und die Backups löschen, falls nötig.

---

## Checkliste zur Härtung

- [ ] Nur HTTPS; HTTP leitet weiter; App-Port von außen nicht erreichbar
- [ ] Proxy/CDN verbirgt die Server-IP; WHOIS-Datenschutz an
- [ ] `/admin` hinter einem zusätzlichen Login mit 2FA im Proxy
- [ ] CrowdSec oder fail2ban auf dem Proxy aktiv
- [ ] `SECRET_KEY` zufällig und geheim; `SETUP_TOKEN` entfernt
- [ ] `.env` und `data/` haben Modus 600/700 und gehören uid 10001
- [ ] Separate Telegram-Identität für den Kanal; „Sign messages“ aus; Bot nur mit *Post messages*; `/setjoingroups` deaktiviert
- [ ] Verschlüsselte, externe, getestete Backups
- [ ] Monatlich neu bauen/aktualisieren; Dependabot-PRs geprüft
- [ ] Nur Inhalte, die du teilen darfst

## Ein Problem melden

Eine Sicherheitslücke gefunden? Eröffne kein öffentliches Issue. Kontaktiere direkt die Eigentümer des Repositorys. Siehe [SECURITY.md](../SECURITY.md).
