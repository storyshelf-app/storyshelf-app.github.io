# Configurer Telegram

Story Shelf lit un ou plusieurs canaux Telegram grâce à un **bot**. Le bot n’y publie qu’un seul type de message : un **ZIP Yoto** pour chaque livre audio, en réponse à la publication d’origine (voir [ZIP Yoto](#yoto-zips)). Il ne modifie ni ne supprime jamais les publications des autres. Il faut quatre valeurs : `TG_API_ID`, `TG_API_HASH`, `TG_BOT_TOKEN` et `TG_CHANNEL`.

> Pourquoi des clés d’API *et* un bot ? La Bot API classique ne peut pas télécharger de fichiers de plus de 20 Mo. Story Shelf utilise le protocole MTProto de Telegram (via Telethon) avec une connexion de bot, qui gère les fichiers jusqu’à 2 Go. MTProto a besoin d’un identifiant/hash d’app, mais c’est le bot qui se connecte, pas votre compte personnel.

## 1. Identifiant et hash d’API

1. Allez sur <https://my.telegram.org> et connectez-vous avec votre numéro de téléphone.
2. Ouvrez **API development tools** et créez une app (n’importe quel nom, par ex. « Story Shelf » ; plateforme « Other »).
3. Copiez **App api_id** → `TG_API_ID` et **App api_hash** → `TG_API_HASH`.

Traitez le hash comme un mot de passe. Il est lié à votre compte Telegram.

## 2. Créer le bot

1. Ouvrez **@BotFather** dans Telegram et envoyez `/newbot`.
2. Choisissez un nom et un nom d’utilisateur (qui doit finir par `bot`).
3. Copiez le jeton → `TG_BOT_TOKEN`.
4. Durcissement recommandé, toujours dans @BotFather :
   - `/setjoingroups` → **Disable**, pour que personne ne puisse ajouter votre bot à d’autres groupes
   - `/setprivacy` → **Enable**

## 3. Créer le canal

1. Nouveau canal → choisissez un nom → **Privé**.
2. Paramètres du canal :
   - **Signer les messages : désactivé.** Votre nom n’apparaît alors pas sous les publications.
   - **Restreindre l’enregistrement du contenu : désactivé.** Sinon les membres ne peuvent pas télécharger.
   - Créez un **lien d’invitation** (Liens d’invitation → Créer). Vous pouvez en créer un qui exige l’approbation d’un administrateur (« Request admin approval ») pour plus de contrôle. Mettez-le dans `TG_CHANNEL_INVITE`.
3. **Ajoutez le bot comme administrateur** : Canal → Administrateurs → Ajouter un administrateur → cherchez votre bot. Donnez-lui seulement ces droits et désactivez tous les autres :
   - **Publier des messages**, pour les ZIP Yoto. Sans lui tout fonctionne encore, mais aucun ZIP Yoto n’est créé (le livre affiche l’erreur dans *Administration → Livres*).
   - **Inviter des utilisateurs via un lien**, pour que les membres entrent d’eux-mêmes (voir *Les membres et le canal* plus bas).
   - **Bannir des utilisateurs**, pour qu’une personne que vous supprimez ou bloquez dans la bibliothèque soit aussi retirée du canal.

   Laissez *Modifier les messages des autres* et *Supprimer les messages des autres* **désactivés** : le bot peut toujours retirer ses propres publications, et rien d’autre. Un bot ne reçoit les publications d’un canal que s’il en est administrateur. *Administration → Canal* avertit quand un droit manque.

### Les membres et le canal

Un membre qui connecte Telegram (*Réglages → Notifications → Connect Telegram*, un toucher sur un lien qui ouvre le bot) est connu du bot par son compte Telegram. Personne n’a à taper de nom d’utilisateur Telegram.

- Le bot lui envoie alors un **lien d’invitation personnel** pour chaque canal de la bibliothèque. Le lien demande à rejoindre, et le bot **le laisse entrer aussitôt** parce qu’il connaît le compte. Une demande venant de quelqu’un d’autre vous attend, comme avant.
- Quand vous **bloquez**, **supprimez** ou **refusez** quelqu’un dans *Administration → Membres*, ou qu’il supprime son propre compte, le bot le retire de chaque canal de la bibliothèque et annule ses liens d’invitation personnels. Il y reste banni, si bien qu’un ancien lien ne le fait pas revenir ; le débloquer ou l’approuver à nouveau lève le bannissement et envoie une nouvelle invitation.
- Un membre qui rejoint sans le bot (avec le lien général `TG_CHANNEL_INVITE`) ne pose pas de problème, mais la bibliothèque ne sait pas quel compte Telegram est le sien : la page du membre l’indique, et c’est vous qui le retirez du canal. Demandez à ces membres de connecter Telegram dans *Réglages* ; quand tout le monde l’a fait, vous pouvez révoquer le lien général dans Telegram.

## 4. Trouver l’identifiant du canal

Le plus simple : transférez n’importe quelle publication du canal à **@userinfobot** ou **@RawDataBot**. Il affiche un identifiant comme `-1001234567890`. Mettez-le dans `TG_CHANNEL`.

Pour un canal public, vous pouvez utiliser `@channelname` à la place.

### Plusieurs canaux

Indiquez plusieurs canaux séparés par des virgules. Donnez les liens d’invitation dans le même ordre (laissez une place vide pour un canal sans lien) :

```
TG_CHANNEL=-1001234567890,-1009876543210,@publicchannel
TG_CHANNEL_INVITE=https://t.me/+AbCd,,https://t.me/publicchannel
```

- Faites les étapes 2–3 dans **chaque** canal : le bot doit être administrateur de chacun. Un canal que le bot ne peut pas ouvrir est ignoré et listé dans *Administration → Canal* ; les autres continuent de fonctionner.
- Tous les canaux alimentent une seule bibliothèque. Le même fichier publié dans deux canaux n’est importé qu’une fois (la seconde publication est un *doublon ignoré*).
- Le ZIP Yoto est publié dans le canal d’où vient le livre, et *Ouvrir dans Telegram* y renvoie. Les membres doivent rejoindre ce canal pour ouvrir la publication ; *Réglages* affiche tous les liens d’invitation.
- Le premier canal est le canal principal : les livres importés avant la version 1.4 lui appartiennent, alors gardez votre canal existant en premier.

### Copier des livres depuis un canal en lecture seule

Si vous gardez déjà des livres audio dans votre propre canal et voulez que le bot n’y touche pas, indiquez-le plutôt dans `TG_SOURCE_CHANNEL` (séparés par des virgules s’il y en a plusieurs) :

```
TG_CHANNEL=-1001234567890          # the library channel (members join this one)
TG_SOURCE_CHANNEL=-1005555555555   # your own channel: read only
```

- Le bot **ne publie, ne modifie et ne supprime jamais rien** dans un canal source. Il copie chaque publication de livre (le fichier, sa légende et sa photo de couverture) dans le premier `TG_CHANNEL` sous forme de publication ordinaire, sans en-tête *Transféré de*, si bien que les membres ne voient jamais le canal source. La copie est importée comme toute autre publication et y reçoit son ZIP Yoto.
- Au démarrage, le bot copie tous les livres déjà présents dans le canal source (les plus anciens d’abord, chacun une fois, à quelques secondes d’intervalle pour rester dans les limites de Telegram), puis copie les nouvelles publications à mesure qu’elles arrivent. Modifier une légende dans le canal source met la copie à jour. Supprimer une publication dans le canal source ne supprime **pas** la copie.
- Seuls les fichiers de livres audio et de livres sont copiés (avec la photo de couverture qui leur correspond), pas les messages de discussion ni les autres photos. Les fichiers sont renvoyés par référence : rien n’est téléchargé pour la copie et il n’y a pas de limite de taille.
- N’utilisez que des canaux dont vous avez le droit de partager les fichiers avec vos membres : tout ce qui est dans un canal source finit dans le canal de la bibliothèque.
- Ajoutez le bot au canal source comme administrateur (un bot ne voit les publications d’un canal qu’en tant qu’administrateur). Il n’y a besoin d’**aucun droit** : désactivez-les tous.

### Copie ponctuelle depuis un canal où vous ne pouvez pas ajouter le bot

Si vous êtes seulement membre d’un canal (le bot ne peut donc pas le rejoindre), `tools/copy_channel.py` copie une fois ses publications de livres dans votre canal de bibliothèque avec **votre propre compte**, sur votre propre ordinateur :

```
python tools/copy_channel.py --from @somechannel --to -1001234567890 --dry-run   # list first
python tools/copy_channel.py --from @somechannel --to -1001234567890
```

Le script demande `TG_API_ID`/`TG_API_HASH` (ou les lit dans l’environnement), votre numéro de téléphone et le code de connexion. La connexion reste uniquement en mémoire et se termine à la fin du script ; rien n’est stocké sur le serveur. Le relancer ne copie que les nouvelles publications. Ne copiez que du contenu que vous avez le droit de partager avec vos membres.

## 5. Notifications (facultatif)

Pour recevoir un message lors des nouvelles demandes d’accès et des retours :
1. Envoyez n’importe quel message à **@userinfobot** pour voir votre propre identifiant d’utilisateur → `TG_ADMIN_CHAT`.
2. Ouvrez *votre* bot et appuyez une fois sur **Start**, sinon le bot n’a pas le droit de vous écrire.
3. Testez dans **Administration → Canal → Envoyer une notification de test**.

### Notifications pour les membres

Les membres peuvent connecter Telegram dans *Réglages → Notifications* : ils reçoivent un lien à usage unique vers votre bot, appuient sur **Start**, et dès lors le bot leur envoie leurs notifications (nouveaux livres des séries et auteurs qu’ils suivent, nouvelles de leurs demandes, un livre qui est sur leur Yoto). `/stop` dans le bot désactive tout. Le bot ne répond qu’à `/start` et `/stop` ; il ne lit aucun autre message privé.

## 6. Redémarrer et vérifier

Redémarrez le conteneur. **Administration → Canal** devrait afficher *Connecté*, et chaque fichier déjà présent dans le canal est importé. Un grand canal peut prendre un moment : chaque fichier est téléchargé une fois pour lire ses pistes et créer un extrait, puis supprimé.

La session Telegram est stockée dans `data/telegram.session`. Gardez-la privée, car elle sert de connexion au bot.

---

## Publier des livres

Envoyez le fichier dans le canal, ou utilisez **Administration → Upload a book** sur le site : le bot le publie alors pour vous (voir le [guide d’administration](admin-guide.md#upload-a-book)).

| Quoi | Résultat |
|---|---|
| ZIP / 7Z / RAR avec des pistes MP3/M4A/… | Liste des pistes tirée des fichiers (tri naturel), couverture tirée de l’image intégrée ou d’une image de l’archive |
| Un MP3 / M4B / M4A | Chapitres du fichier (s’il y en a), couverture intégrée |
| ZIP avec des pistes **et** un PDF/EPUB | Type *Audio + livre* |
| PDF / EPUB seul | Type *Livre* |

**Couverture** : publiez une photo juste *avant* le fichier, dans le même album, ou en *réponse* au fichier. Sans photo, l’app prend la couverture d’une correspondance sûre dans l’une des [sources de métadonnées](configuration.md#metadata-sources), sinon la couverture intégrée ou une image de l’archive.

**Titre et auteur** viennent du nom de fichier `Author - Title.zip` et des étiquettes audio. Narrateur, description, série, éditeur, ISBN et catégorie sont complétés par les sources de métadonnées quand la correspondance est sûre (voir [configuration](configuration.md#metadata-sources)). Vous pouvez tout remplacer avec une légende :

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

Les clés dans d’autres langues fonctionnent quand cette langue a une [liste de mots](translating.md#word-lists) (ses `caption_keys`). `Themes: dinosaurs, space` définit les thèmes ; les mots de thème des listes de mots sont aussi reconnus. Les hashtags sont un raccourci : `#en #fr` pour la langue, `#3-5` pour l’âge, `#bedtime #animals …` pour la catégorie et les thèmes, `#podcast` pour le type. Tout autre texte devient la description.

Sans légende, l’âge vient de la source de métadonnées (les étiquettes « 3 à 6 ans » de Storytel) ou de la description (« dès 4 ans », « 6-8 ans »), la série de la source ou du titre (« Moon Fox 3 - … », « … (Harbour Tales #2) », ou une série déjà présente dans la bibliothèque), et les thèmes des étiquettes de la source et du titre.

**Publier deux fois le même livre** est sans danger : les copies exactes sont ignorées automatiquement (voir le [guide d’administration](admin-guide.md#duplicates)).

**Modifier la légende plus tard** met la bibliothèque à jour automatiquement. **Supprimer la publication** masque le livre (et *Administration → Maintenance* peut faire le ménage).

Catégories : adventure, animals, bedtime, biography, childrens, christian, classics, comics, fairy-tales, fantasy, fiction, history, holidays, humor, learning, music, mystery, mythology, nonfiction, picture-books, poetry, science, science-fiction, sports, travel, young-adult, other.

## ZIP Yoto

Pour les familles qui ont des lecteurs Yoto, chaque livre audio est aussi proposé en **ZIP Yoto** : une archive que l’extension de navigateur gratuite [Yoto MYO Magic](https://chromewebstore.google.com/detail/yoto-myo-magic/iehnjhgdgfepcjlbfkpngibijmffcmpp) importe d’un coup (sur my.yotoplay.com : *Make Your Own → Import Playlist*). Après avoir traité une publication, le bot y répond avec ce ZIP. Sur la page du livre, les membres voient alors **Télécharger pour Yoto**, et le fichier d’origine reste disponible à côté.

Ce que contient le ZIP :

```
Book title/
├── cover.jpg            the book's cover, large enough for the extension to use it as card art
├── 01 - Track title.mp3 the tracks in order (formats Yoto can't play are converted to MP3)
├── 02 - …
└── icons/01.png …       a 16×16 icon per track
```

- **Icônes** : une piste dont le titre nomme clairement quelque chose (un dragon, la lune, un train…, en anglais ou dans la langue du livre quand elle a une [liste de mots](translating.md#word-lists)) reçoit l’icône correspondante de la bibliothèque publique d’icônes de Yoto ; toutes les autres pistes reçoivent un chiffre en pixels. La bibliothèque d’icônes est un pack facultatif dans `DATA_DIR/yoto-icons` (voir [configuration](configuration.md#yoto-icon-pack)) ; sans lui, toutes les pistes reçoivent des chiffres.
- **Un seul long fichier** (un M4B par exemple) est découpé à ses chapitres, ou en parties d’environ une heure s’il n’en a pas.
- **Plus de 100 pistes** (la limite d’une carte Yoto) ou plus grand que `YOTO_MAX_ZIP_MB` : le livre est réparti sur plusieurs ZIP, *partie 1 sur 2* et ainsi de suite.
- **Déjà un bon ZIP Yoto ?** Si le ZIP envoyé a déjà une icône numérotée pour chaque piste et une couverture, il n’est pas réemballé : *Télécharger pour Yoto* pointe vers la publication d’origine.
- Si l’audio change (un nouveau fichier dans la publication), un nouveau ZIP est créé et l’ancien supprimé. *Administration → Livres → Refaire le ZIP Yoto* le fait à la main, aussi pour plusieurs livres à la fois ; la vue d’ensemble indique quels livres n’en ont pas encore.
- Les publications du bot lui-même ne sont jamais importées comme livres.
