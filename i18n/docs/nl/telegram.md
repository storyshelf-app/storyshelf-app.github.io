# Telegram instellen

Story Shelf leest een of meer Telegram-kanalen via een **bot**. De bot plaatst daar één soort bericht: een **Yoto-ZIP** voor elk luisterboek, als antwoord op het oorspronkelijke bericht (zie [Yoto-ZIP's](#yoto-zips)). Hij bewerkt of verwijdert nooit berichten van anderen. Je hebt vier waarden nodig: `TG_API_ID`, `TG_API_HASH`, `TG_BOT_TOKEN` en `TG_CHANNEL`.

> Waarom API-sleutels *én* een bot? De gewone Bot API kan geen bestanden groter dan 20 MB downloaden. Story Shelf gebruikt het MTProto-protocol van Telegram (via Telethon) met een botlogin, en dat kan bestanden tot 2 GB aan. MTProto heeft een app-id/hash nodig, maar de login zelf is de bot, niet je persoonlijke account.

## 1. API-id en hash

1. Ga naar <https://my.telegram.org> en log in met je telefoonnummer.
2. Open **API development tools** en maak een app aan (elke naam, bijv. "Story Shelf"; platform "Other").
3. Kopieer **App api_id** → `TG_API_ID` en **App api_hash** → `TG_API_HASH`.

Behandel de hash als een wachtwoord. Hij is gekoppeld aan je Telegram-account.

## 2. Maak de bot aan

1. Open **@BotFather** in Telegram en stuur `/newbot`.
2. Kies een naam en een gebruikersnaam (moet eindigen op `bot`).
3. Kopieer het token → `TG_BOT_TOKEN`.
4. Aanbevolen extra beveiliging, ook in @BotFather:
   - `/setjoingroups` → **Disable**, zodat niemand je bot aan andere groepen kan toevoegen
   - `/setprivacy` → **Enable**

## 3. Maak het kanaal aan

1. Nieuw kanaal → kies een naam → **Privé**.
2. Kanaalinstellingen:
   - **Berichten ondertekenen: uit.** Dan staat je naam niet onder berichten.
   - **Opslaan van inhoud beperken: uit.** Anders kunnen leden niet downloaden.
   - Maak een **uitnodigingslink** (Uitnodigingslinks → Maken). Je kunt er een maken die goedkeuring door een beheerder vereist ("Request admin approval") voor extra controle. Zet hem in `TG_CHANNEL_INVITE`.
3. **Voeg de bot toe als beheerder**: Kanaal → Beheerders → Beheerder toevoegen → zoek je bot. Geef hem alleen deze rechten en zet alle andere uit:
   - **Berichten plaatsen**, voor de Yoto-ZIP's. Zonder dit recht werkt alles nog steeds, maar worden er geen Yoto-ZIP's gemaakt (het boek toont de fout in *Beheer → Boeken*).
   - **Gebruikers uitnodigen via link**, zodat leden er zelf in komen (zie *Leden en het kanaal* hieronder).
   - **Gebruikers verbannen**, zodat iemand die je in de bibliotheek verwijdert of blokkeert ook uit het kanaal verdwijnt.

   Laat *Berichten van anderen bewerken* en *Berichten van anderen verwijderen* **uit**: de bot kan dan nog steeds zijn eigen berichten verwijderen, en verder niets. Een bot ontvangt alleen kanaalberichten als hij beheerder is. *Beheer → Kanaal* waarschuwt als er een recht ontbreekt.

### Leden en het kanaal

Een lid dat Telegram koppelt (*Instellingen → Meldingen → Telegram koppelen*, één tik op een link die de bot opent) is bij de bot bekend via zijn Telegram-account. Niemand hoeft een Telegram-gebruikersnaam in te typen.

- De bot stuurt diegene dan een **persoonlijke uitnodigingslink** voor elk bibliotheekkanaal. De link vraagt om lid te worden, en de bot **laat diegene meteen toe** omdat hij het account kent. Een verzoek van iemand anders wacht, net als eerst, op jou.
- Als je iemand **blokkeert**, **verwijdert** of **afwijst** in *Beheer → Leden*, of als iemand zijn eigen account verwijdert, haalt de bot diegene uit elk bibliotheekkanaal en maakt zijn persoonlijke uitnodigingslinks ongeldig. Diegene blijft daar verbannen, zodat een oude link hem niet terugbrengt; opnieuw deblokkeren of goedkeuren heft dat op en stuurt een nieuwe uitnodiging.
- Een lid dat zonder de bot lid wordt (met de algemene link `TG_CHANNEL_INVITE`) is ook prima, maar de bibliotheek weet dan niet welk Telegram-account van diegene is: de ledenpagina meldt dat, en je haalt diegene zelf uit het kanaal. Vraag zulke leden Telegram te koppelen in *Instellingen*; als iedereen dat gedaan heeft, kun je de algemene link in Telegram intrekken.

## 4. Zoek het kanaal-id

Het makkelijkst: stuur een willekeurig bericht uit het kanaal door naar **@userinfobot** of **@RawDataBot**. Die toont een id zoals `-1001234567890`. Zet dat in `TG_CHANNEL`.

Voor een openbaar kanaal kun je in plaats daarvan `@channelname` gebruiken.

### Meer dan één kanaal

Zet meerdere kanalen achter elkaar, gescheiden door komma's. Geef de uitnodigingslinks in dezelfde volgorde (laat een plek leeg voor een kanaal zonder link):

```
TG_CHANNEL=-1001234567890,-1009876543210,@publicchannel
TG_CHANNEL_INVITE=https://t.me/+AbCd,,https://t.me/publicchannel
```

- Doe stap 2–3 in **elk** kanaal: de bot moet van elk kanaal beheerder zijn. Een kanaal dat de bot niet kan openen wordt overgeslagen en staat in *Beheer → Kanaal*; de andere blijven werken.
- Alle kanalen vullen één bibliotheek. Hetzelfde bestand in twee kanalen wordt één keer geïmporteerd (het tweede bericht is een *overgeslagen dubbel*).
- De Yoto-ZIP wordt geplaatst in het kanaal waar het boek vandaan kwam, en *Openen in Telegram* linkt daarheen. Leden moeten lid zijn van dat kanaal om het bericht te openen; *Instellingen* toont elke uitnodigingslink.
- Het eerste kanaal is het hoofdkanaal: boeken die vóór versie 1.4 zijn geïmporteerd horen daarbij, dus houd je bestaande kanaal vooraan.

### Boeken kopiëren uit een kanaal dat alleen gelezen wordt

Als je al luisterboeken in een eigen kanaal bewaart en wilt dat de bot dat met rust laat, zet het dan in `TG_SOURCE_CHANNEL` (gescheiden door komma's voor meerdere):

```
TG_CHANNEL=-1001234567890          # the library channel (members join this one)
TG_SOURCE_CHANNEL=-1005555555555   # your own channel: read only
```

- De bot **plaatst, bewerkt of verwijdert nooit iets** in een bronkanaal. Hij kopieert elk boekbericht daaruit (het bestand, het bijschrift en de coverfoto) naar het eerste `TG_CHANNEL` als gewoon bericht, zonder kopje *Doorgestuurd van*, zodat leden het bronkanaal nooit zien. De kopie wordt geïmporteerd zoals elk ander bericht en krijgt daar zijn Yoto-ZIP.
- Bij het starten kopieert de bot elk boek dat al in het bronkanaal staat (oudste eerst, elk één keer, een paar seconden ertussen om binnen de limieten van Telegram te blijven), en daarna nieuwe berichten zodra ze binnenkomen. Een bijschrift bewerken in het bronkanaal werkt de kopie bij. Een bericht verwijderen in het bronkanaal verwijdert de kopie **niet**.
- Alleen luisterboek- en boekbestanden worden gekopieerd (met de coverfoto die erbij hoort), geen chatberichten of andere foto's. Bestanden worden via een verwijzing opnieuw verstuurd, dus er wordt niets gedownload voor de kopie en er is geen groottelimiet.
- Gebruik alleen kanalen waarvan je de bestanden met je leden mag delen: alles in een bronkanaal komt in het bibliotheekkanaal terecht.
- Voeg de bot als beheerder toe aan het bronkanaal (een bot ziet kanaalberichten alleen als beheerder). Hij heeft daar **geen rechten** nodig: zet ze allemaal uit.

### Eenmalig kopiëren uit een kanaal waar je de bot niet kunt toevoegen

Als je alleen lid bent van een kanaal (zodat de bot er niet in kan), kopieert `tools/copy_channel.py` de boekberichten daaruit één keer naar je bibliotheekkanaal met **je eigen account**, op je eigen computer:

```
python tools/copy_channel.py --from @somechannel --to -1001234567890 --dry-run   # list first
python tools/copy_channel.py --from @somechannel --to -1001234567890
```

Het script vraagt om `TG_API_ID`/`TG_API_HASH` (of leest ze uit de omgeving), je telefoonnummer en de inlogcode. De login blijft alleen in het geheugen en wordt beëindigd als het script klaar is; er wordt niets op de server opgeslagen. Opnieuw draaien kopieert alleen nieuwe berichten. Kopieer alleen materiaal dat je met je leden mag delen.

## 5. Meldingen (optioneel)

Om een bericht te krijgen bij nieuwe toegangsverzoeken en feedback:
1. Stuur een willekeurig bericht naar **@userinfobot** om je eigen gebruikers-id te zien → `TG_ADMIN_CHAT`.
2. Open *je eigen* bot en druk één keer op **Start**, anders mag de bot je geen berichten sturen.
3. Test het via **Beheer → Kanaal → Testmelding sturen**.

### Meldingen voor leden

Leden kunnen Telegram koppelen in *Instellingen → Meldingen*: ze krijgen een eenmalige link naar je bot, drukken op **Start**, en vanaf dan stuurt de bot hun meldingen (nieuwe boeken in series en van auteurs die ze volgen, nieuws over hun verzoeken, een boek dat op hun Yoto staat). `/stop` in de bot zet het uit. De bot reageert alleen op `/start` en `/stop`; hij leest geen andere privéberichten.

## 6. Herstarten en controleren

Herstart de container. **Beheer → Kanaal** hoort *Verbonden* te tonen, en elk bestaand bestand in het kanaal wordt geïmporteerd. Een groot kanaal kan even duren: elk bestand wordt één keer gedownload om de tracks te lezen en een voorproefje te maken, en daarna weer verwijderd.

De Telegram-loginsessie staat in `data/telegram.session`. Houd die privé, want hij werkt als de login van de bot.

---

## Boeken plaatsen

Upload het bestand naar het kanaal, of gebruik **Beheer → Boek uploaden** op de site: de bot plaatst het dan voor je (zie de [beheerdershandleiding](admin-guide.md#upload-a-book)).

| Wat | Resultaat |
|---|---|
| ZIP / 7Z / RAR met MP3/M4A/…-tracks | Tracklijst uit de bestanden (natuurlijke sortering), cover uit ingebedde afbeelding of een afbeelding in het archief |
| Eén MP3 / M4B / M4A | Hoofdstukken uit het bestand (als die er zijn), ingebedde cover |
| ZIP met tracks **en** een PDF/EPUB | Type *Audio + boek* |
| Alleen PDF / EPUB | Type *Boek* |

**Cover**: plaats een foto vlak *vóór* het bestand, in hetzelfde album, of als *antwoord* op het bestand. Zonder foto gebruikt de app de cover van een zekere match in een van de [metadatabronnen](configuration.md#metadata-sources), en anders de ingebedde cover of een afbeelding in het archief.

**Titel en auteur** komen uit de bestandsnaam `Author - Title.zip` en de audiotags. Verteller, beschrijving, serie, uitgever, ISBN en categorie worden uit de metadatabronnen ingevuld als de match zeker is (zie [configuratie](configuration.md#metadata-sources)). Overschrijf wat je wilt met een bijschrift:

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

Sleutelwoorden in andere talen werken als die taal een [woordenlijst](translating.md#word-lists) heeft (de `caption_keys` daarvan). `Themes: dinosaurs, space` zet de thema's; themawoorden uit de woordenlijsten worden ook herkend. Hashtags zijn een snelkoppeling: `#en #fr` voor de taal, `#3-5` voor de leeftijd, `#bedtime #animals …` voor de categorie en thema's, `#podcast` voor het type. Alle andere tekst wordt de beschrijving.

Zonder bijschrift komt de leeftijd uit de metadatabron (de tags "3 tot 6 jaar" van Storytel) of uit de beschrijving ("vanaf 4 jaar", "6-8 jaar"), de serie uit de bron of uit de titel ("Moon Fox 3 - …", "… (Harbour Tales #2)", of een serie die al in de bibliotheek staat), en de thema's uit de tags van de bron en de titel.

**Hetzelfde boek twee keer plaatsen** kan geen kwaad: exacte kopieën worden automatisch overgeslagen (zie de [beheerdershandleiding](admin-guide.md#duplicates)).

**Het bijschrift later bewerken** werkt de bibliotheek automatisch bij. **Het bericht verwijderen** verbergt het boek (en *Beheer → Onderhoud* kan die opruimen).

Categorieën: adventure, animals, bedtime, biography, childrens, christian, classics, comics, fairy-tales, fantasy, fiction, history, holidays, humor, learning, music, mystery, mythology, nonfiction, picture-books, poetry, science, science-fiction, sports, travel, young-adult, other.

## Yoto-ZIP's

Voor gezinnen met Yoto-spelers wordt elk luisterboek ook aangeboden als **Yoto-ZIP**: één archief dat de gratis browserextensie [Yoto MYO Magic](https://chromewebstore.google.com/detail/yoto-myo-magic/iehnjhgdgfepcjlbfkpngibijmffcmpp) in één keer importeert (op my.yotoplay.com: *Make Your Own → Import Playlist*). Na het verwerken van een bericht antwoordt de bot erop met die ZIP. Op de boekpagina zien leden dan **Download voor Yoto**, en het oorspronkelijke bestand blijft ernaast beschikbaar.

Wat er in de ZIP zit:

```
Book title/
├── cover.jpg            the book's cover, large enough for the extension to use it as card art
├── 01 - Track title.mp3 the tracks in order (formats Yoto can't play are converted to MP3)
├── 02 - …
└── icons/01.png …       a 16×16 icon per track
```

- **Iconen**: een track waarvan de titel duidelijk iets noemt (een draak, de maan, een trein…, in het Engels of in de taal van het boek als die een [woordenlijst](translating.md#word-lists) heeft) krijgt het passende icoon uit de openbare iconenbibliotheek van Yoto; elke andere track krijgt een pixelcijfer. De iconenbibliotheek is een optioneel pakket in `DATA_DIR/yoto-icons` (zie [configuratie](configuration.md#yoto-icon-pack)); zonder dat pakket krijgen alle tracks cijfers.
- **Eén lang bestand** (bijvoorbeeld een M4B) wordt bij de hoofdstukken geknipt, of in delen van ongeveer een uur als er geen hoofdstukken zijn.
- **Meer dan 100 tracks** (de limiet van een Yoto-kaart) of groter dan `YOTO_MAX_ZIP_MB`: het boek wordt verdeeld over meerdere ZIP's, *deel 1 van 2* enzovoort.
- **Al een goede Yoto-ZIP?** Als de geüploade ZIP al een genummerd icoon voor elke track en een cover heeft, wordt hij niet opnieuw ingepakt: *Download voor Yoto* wijst naar het oorspronkelijke bericht.
- Als de audio verandert (een nieuw bestand in het bericht), wordt er een nieuwe ZIP gemaakt en de oude verwijderd. *Beheer → Boeken → Yoto-ZIP opnieuw maken* doet dat met de hand, ook voor veel boeken tegelijk; het overzicht laat zien welke boeken er nog geen hebben.
- De eigen berichten van de bot worden nooit als boek geïmporteerd.
