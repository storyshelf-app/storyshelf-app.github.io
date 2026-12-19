# Telegram einrichten

Story Shelf liest einen oder mehrere Telegram-Kanäle über einen **Bot**. Der Bot postet dort nur eine Art von Nachricht: eine **Yoto-ZIP** für jedes Hörbuch, als Antwort auf den ursprünglichen Beitrag (siehe [Yoto-ZIPs](#yoto-zips)). Er bearbeitet oder löscht nie Beiträge anderer. Du brauchst vier Werte: `TG_API_ID`, `TG_API_HASH`, `TG_BOT_TOKEN` und `TG_CHANNEL`.

> Warum API-Schlüssel *und* ein Bot? Die normale Bot API kann keine Dateien über 20 MB herunterladen. Story Shelf nutzt Telegrams MTProto-Protokoll (über Telethon) mit einem Bot-Login, das Dateien bis 2 GB schafft. MTProto braucht eine App-ID/einen Hash, aber angemeldet ist der Bot, nicht dein persönliches Konto.

## 1. API-ID und Hash

1. Geh auf <https://my.telegram.org> und melde dich mit deiner Telefonnummer an.
2. Öffne **API development tools** und lege eine App an (beliebiger Name, z. B. „Story Shelf“; Plattform „Other“).
3. Kopiere **App api_id** → `TG_API_ID` und **App api_hash** → `TG_API_HASH`.

Behandle den Hash wie ein Passwort. Er ist an dein Telegram-Konto gebunden.

## 2. Den Bot anlegen

1. Öffne **@BotFather** in Telegram und sende `/newbot`.
2. Wähle einen Namen und einen Benutzernamen (muss auf `bot` enden).
3. Kopiere das Token → `TG_BOT_TOKEN`.
4. Empfohlene Härtung, ebenfalls in @BotFather:
   - `/setjoingroups` → **Disable**, damit niemand deinen Bot zu anderen Gruppen hinzufügen kann
   - `/setprivacy` → **Enable**

## 3. Den Kanal anlegen

1. Neuer Kanal → Namen wählen → **Privat**.
2. Kanaleinstellungen:
   - **Beiträge signieren: aus.** Dann steht dein Name nicht unter den Beiträgen.
   - **Speichern von Inhalten beschränken: aus.** Sonst können Mitglieder nicht herunterladen.
   - Erstelle einen **Einladungslink** (Einladungslinks → Erstellen). Für mehr Kontrolle kannst du einen anlegen, der eine Freigabe durch einen Admin verlangt („Request admin approval“). Trag ihn in `TG_CHANNEL_INVITE` ein.
3. **Füge den Bot als Administrator hinzu**: Kanal → Administratoren → Administrator hinzufügen → deinen Bot suchen. Gib ihm nur diese Rechte und schalte alle anderen aus:
   - **Nachrichten senden**, für die Yoto-ZIPs. Ohne dieses Recht funktioniert alles weiterhin, aber es entstehen keine Yoto-ZIPs (das Buch zeigt den Fehler unter *Verwaltung → Bücher*).
   - **Nutzer per Link einladen**, damit Mitglieder selbst hineinkommen (siehe *Mitglieder und der Kanal* unten).
   - **Nutzer sperren**, damit jemand, den du in der Bibliothek löschst oder sperrst, auch aus dem Kanal entfernt wird.

   Lass *Nachrichten anderer bearbeiten* und *Nachrichten anderer löschen* **aus**: Der Bot kann seine eigenen Beiträge trotzdem entfernen, sonst nichts. Ein Bot empfängt Kanalbeiträge nur als Administrator. *Verwaltung → Kanal* warnt, wenn ein Recht fehlt.

### Mitglieder und der Kanal

Ein Mitglied, das Telegram verbindet (*Einstellungen → Notifications → Connect Telegram*, ein Tipp auf einen Link, der den Bot öffnet), ist dem Bot über sein Telegram-Konto bekannt. Niemand muss einen Telegram-Benutzernamen eintippen.

- Der Bot schickt ihm dann für jeden Bibliothekskanal einen **persönlichen Einladungslink**. Der Link fragt nach Beitritt, und der Bot **lässt es sofort herein**, weil er das Konto kennt. Eine Beitrittsanfrage von jemand anderem wartet wie bisher auf dich.
- Wenn du jemanden unter *Verwaltung → Mitglieder* **sperrst**, **löschst** oder **ablehnst**, oder jemand sein eigenes Konto löscht, entfernt der Bot die Person aus jedem Bibliothekskanal und macht ihre persönlichen Einladungslinks ungültig. Sie bleibt dort gesperrt, sodass ein alter Link sie nicht zurückbringt; Entsperren oder erneutes Freigeben hebt das auf und schickt eine frische Einladung.
- Ein Mitglied, das ohne den Bot beitritt (mit dem allgemeinen Link `TG_CHANNEL_INVITE`), ist auch in Ordnung, aber die Bibliothek weiß dann nicht, welches Telegram-Konto ihm gehört: Die Mitgliederseite sagt das, und du entfernst es selbst aus dem Kanal. Bitte solche Mitglieder, Telegram unter *Einstellungen* zu verbinden; wenn alle das getan haben, kannst du den allgemeinen Link in Telegram widerrufen.

## 4. Die Kanal-ID finden

Am einfachsten: Leite einen beliebigen Beitrag aus dem Kanal an **@userinfobot** oder **@RawDataBot** weiter. Er zeigt eine ID wie `-1001234567890`. Trag sie in `TG_CHANNEL` ein.

Für einen öffentlichen Kanal kannst du stattdessen `@channelname` verwenden.

### Mehr als ein Kanal

Gib mehrere Kanäle an, durch Kommas getrennt. Gib die Einladungslinks in derselben Reihenfolge an (lass einen Platz für einen Kanal ohne Link leer):

```
TG_CHANNEL=-1001234567890,-1009876543210,@publicchannel
TG_CHANNEL_INVITE=https://t.me/+AbCd,,https://t.me/publicchannel
```

- Führe die Schritte 2–3 in **jedem** Kanal aus: Der Bot muss in jedem Administrator sein. Ein Kanal, den der Bot nicht öffnen kann, wird übersprungen und unter *Verwaltung → Kanal* aufgeführt; die anderen funktionieren weiter.
- Alle Kanäle füllen eine Bibliothek. Dieselbe Datei in zwei Kanälen wird einmal importiert (der zweite Beitrag ist ein *übersprungenes Duplikat*).
- Die Yoto-ZIP wird in dem Kanal gepostet, aus dem das Buch kam, und *In Telegram öffnen* verlinkt dorthin. Mitglieder müssen diesem Kanal beitreten, um den Beitrag zu öffnen; *Einstellungen* zeigt jeden Einladungslink.
- Der erste Kanal ist der Hauptkanal: Bücher, die vor Version 1.4 importiert wurden, gehören zu ihm, also lass deinen bestehenden Kanal an erster Stelle.

### Bücher aus einem nur gelesenen Kanal kopieren

Wenn du Hörbücher schon in einem eigenen Kanal aufbewahrst und der Bot ihn nicht anfassen soll, trag ihn stattdessen in `TG_SOURCE_CHANNEL` ein (bei mehreren durch Kommas getrennt):

```
TG_CHANNEL=-1001234567890          # the library channel (members join this one)
TG_SOURCE_CHANNEL=-1005555555555   # your own channel: read only
```

- Der Bot **postet, bearbeitet oder löscht nie etwas** in einem Quellkanal. Er kopiert jeden Buchbeitrag von dort (die Datei, ihre Beschriftung und ihr Coverfoto) als normalen Beitrag in den ersten `TG_CHANNEL`, ohne Kopfzeile *Weitergeleitet von*, sodass Mitglieder den Quellkanal nie sehen. Die Kopie wird wie jeder andere Beitrag importiert und bekommt dort ihre Yoto-ZIP.
- Beim Start kopiert der Bot jedes Buch, das schon im Quellkanal liegt (älteste zuerst, jedes einmal, mit ein paar Sekunden Abstand, um innerhalb der Telegram-Limits zu bleiben), danach neue Beiträge, sobald sie eintreffen. Eine Beschriftung im Quellkanal zu bearbeiten aktualisiert die Kopie. Einen Beitrag im Quellkanal zu löschen entfernt die Kopie **nicht**.
- Nur Hörbuch- und Buchdateien werden kopiert (mit dem zugehörigen Coverfoto), keine Chatnachrichten oder anderen Fotos. Dateien werden per Verweis erneut gesendet, also wird für die Kopie nichts heruntergeladen und es gibt kein Größenlimit.
- Verwende nur Kanäle, deren Dateien du mit deinen Mitgliedern teilen darfst: Alles aus einem Quellkanal landet im Bibliothekskanal.
- Füge den Bot dem Quellkanal als Administrator hinzu (ein Bot sieht Kanalbeiträge nur als Administrator). Er braucht dort **keine Rechte**: Schalte alle aus.

### Einmalige Kopie aus einem Kanal, in den du den Bot nicht aufnehmen kannst

Wenn du in einem Kanal nur Mitglied bist (der Bot also nicht beitreten kann), kopiert `tools/copy_channel.py` dessen Buchbeiträge einmalig mit **deinem eigenen Konto** in deinen Bibliothekskanal, auf deinem eigenen Computer:

```
python tools/copy_channel.py --from @somechannel --to -1001234567890 --dry-run   # list first
python tools/copy_channel.py --from @somechannel --to -1001234567890
```

Es fragt nach `TG_API_ID`/`TG_API_HASH` (oder liest sie aus der Umgebung), deiner Telefonnummer und dem Anmeldecode. Die Anmeldung bleibt nur im Speicher und endet, wenn das Skript fertig ist; auf dem Server wird nichts gespeichert. Ein erneuter Lauf kopiert nur neue Beiträge. Kopiere nur Material, das du mit deinen Mitgliedern teilen darfst.

## 5. Benachrichtigungen (optional)

Um bei neuen Zugangsanfragen und Feedback eine Nachricht zu bekommen:
1. Schick eine beliebige Nachricht an **@userinfobot**, um deine eigene Benutzer-ID zu sehen → `TG_ADMIN_CHAT`.
2. Öffne *deinen* Bot und tippe einmal auf **Start**, sonst darf der Bot dir nicht schreiben.
3. Teste es unter **Verwaltung → Kanal → Testbenachrichtigung senden**.

### Benachrichtigungen für Mitglieder

Mitglieder können Telegram unter *Einstellungen → Notifications* verbinden: Sie bekommen einen Einmal-Link zu deinem Bot, tippen auf **Start**, und ab dann schickt ihnen der Bot ihre Benachrichtigungen (neue Bücher in Reihen und von Autoren, denen sie folgen, Neuigkeiten zu ihren Anfragen, ein Buch, das auf ihrer Yoto ist). `/stop` im Bot schaltet es aus. Der Bot beantwortet nur `/start` und `/stop`; andere private Nachrichten liest er nicht.

## 6. Neu starten und prüfen

Starte den Container neu. **Verwaltung → Kanal** sollte *Verbunden* zeigen, und jede vorhandene Datei im Kanal wird importiert. Ein großer Kanal kann eine Weile dauern: Jede Datei wird einmal heruntergeladen, um ihre Tracks zu lesen und eine Hörprobe zu erstellen, und dann wieder gelöscht.

Die Telegram-Sitzung liegt in `data/telegram.session`. Halte sie privat, denn sie wirkt wie der Login des Bots.

---

## Bücher posten

Lade die Datei in den Kanal hoch oder nutze **Verwaltung → Upload a book** auf der Website: Der Bot postet sie dann für dich (siehe das [Admin-Handbuch](admin-guide.md#upload-a-book)).

| Was | Ergebnis |
|---|---|
| ZIP / 7Z / RAR mit MP3/M4A/…-Tracks | Trackliste aus den Dateien (natürliche Sortierung), Cover aus eingebettetem Bild oder einem Bild im Archiv |
| Eine MP3 / M4B / M4A | Kapitel aus der Datei (falls vorhanden), eingebettetes Cover |
| ZIP mit Tracks **und** einer PDF/EPUB | Typ *Audio + Buch* |
| Nur PDF / EPUB | Typ *Buch* |

**Cover**: Poste ein Foto direkt *vor* der Datei, im selben Album, oder als *Antwort* auf die Datei. Ohne Foto nimmt die App das Cover eines sicheren Treffers in einer der [Metadatenquellen](configuration.md#metadata-sources), sonst das eingebettete Cover oder ein Bild im Archiv.

**Titel und Autor** kommen aus dem Dateinamen `Author - Title.zip` und den Audio-Tags. Sprecher, Beschreibung, Reihe, Verlag, ISBN und Kategorie werden aus den Metadatenquellen ergänzt, wenn der Treffer sicher ist (siehe [Konfiguration](configuration.md#metadata-sources)). Mit einer Beschriftung kannst du alles überschreiben:

```
Title: The Little Lighthouse
Author: Mara Holt
Narrator: Sam Reed
Age: 3-5
Category: picture books
Language: en
Series: Harbour Tales
Part: 1

A small lighthouse keeps the harbour safe through a stormy night…
```

Schlüsselwörter in anderen Sprachen funktionieren, wenn diese Sprache eine [Wortliste](translating.md#word-lists) hat (deren `caption_keys`). `Themes: dinosaurs, space` setzt die Themen; Themenwörter aus den Wortlisten werden ebenfalls erkannt. Hashtags sind eine Abkürzung: `#en #fr` für die Sprache, `#3-5` für das Alter, `#bedtime #animals …` für Kategorie und Themen, `#podcast` für den Typ. Aller übrige Text wird zur Beschreibung.

Ohne Beschriftung kommt das Alter aus der Metadatenquelle (Storytels Tags „3 bis 6 Jahre“) oder aus der Beschreibung („ab 4 Jahren“, „6–8 Jahre“), die Reihe aus der Quelle oder aus dem Titel („Moon Fox 3 - …“, „… (Harbour Tales #2)“ oder eine Reihe, die schon in der Bibliothek ist), und die Themen aus den Tags der Quelle und dem Titel.

**Dasselbe Buch zweimal posten** schadet nicht: Exakte Kopien werden automatisch übersprungen (siehe das [Admin-Handbuch](admin-guide.md#duplicates)).

**Die Beschriftung später bearbeiten** aktualisiert die Bibliothek automatisch. **Den Beitrag löschen** blendet das Buch aus (und *Verwaltung → Wartung* kann diese aufräumen).

Kategorien: adventure, animals, bedtime, biography, childrens, christian, classics, comics, fairy-tales, fantasy, fiction, history, holidays, humor, learning, music, mystery, mythology, nonfiction, picture-books, poetry, science, science-fiction, sports, travel, young-adult, other.

## Yoto-ZIPs

Für Familien mit Yoto-Playern wird jedes Hörbuch auch als **Yoto-ZIP** angeboten: ein Archiv, das die kostenlose Browser-Erweiterung [Yoto MYO Magic](https://chromewebstore.google.com/detail/yoto-myo-magic/iehnjhgdgfepcjlbfkpngibijmffcmpp) in einem Rutsch importiert (auf my.yotoplay.com: *Make Your Own → Import Playlist*). Nach dem Verarbeiten eines Beitrags antwortet der Bot darauf mit dieser ZIP. Auf der Buchseite sehen Mitglieder dann **Für Yoto herunterladen**, und die Originaldatei bleibt daneben verfügbar.

Was in der ZIP steckt:

```
Book title/
├── cover.jpg            the book's cover, large enough for the extension to use it as card art
├── 01 - Track title.mp3 the tracks in order (formats Yoto can't play are converted to MP3)
├── 02 - …
└── icons/01.png …       a 16×16 icon per track
```

- **Icons**: Ein Track, dessen Titel eindeutig etwas nennt (einen Drachen, den Mond, einen Zug …, auf Englisch oder in der Sprache des Buches, wenn diese eine [Wortliste](translating.md#word-lists) hat), bekommt das passende Icon aus Yotos öffentlicher Icon-Bibliothek; jeder andere Track bekommt eine Pixelzahl. Die Icon-Bibliothek ist ein optionales Paket in `DATA_DIR/yoto-icons` (siehe [Konfiguration](configuration.md#yoto-icon-pack)); ohne es bekommen alle Tracks Zahlen.
- **Eine lange Datei** (etwa eine M4B) wird an ihren Kapiteln geschnitten, oder in Teile von etwa einer Stunde, wenn sie keine hat.
- **Mehr als 100 Tracks** (das Limit einer Yoto-Karte) oder größer als `YOTO_MAX_ZIP_MB`: Das Buch wird auf mehrere ZIPs aufgeteilt, *Teil 1 von 2* usw.
- **Schon eine gute Yoto-ZIP?** Hat die hochgeladene ZIP bereits für jeden Track ein nummeriertes Icon und ein Cover, wird sie nicht neu verpackt: *Für Yoto herunterladen* zeigt auf den Originalbeitrag.
- Ändert sich das Audio (eine neue Datei im Beitrag), entsteht eine neue ZIP und die alte wird gelöscht. *Verwaltung → Bücher → Yoto-ZIP neu erstellen* macht das von Hand, auch für viele auf einmal; die Übersicht zeigt, welche Bücher noch keine haben.
- Die eigenen Beiträge des Bots werden nie als Bücher importiert.
