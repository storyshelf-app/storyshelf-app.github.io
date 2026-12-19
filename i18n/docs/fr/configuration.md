# Configuration

Tous les réglages sont des variables d’environnement, normalement dans `.env` (voir `.env.example`). Redémarrez le conteneur après les avoir modifiés.

| Variable | Obligatoire | Par défaut | Description |
|---|---|---|---|
| `SITE_URL` | oui | – | URL publique, `https://` compris. Active les cookies sécurisés et HSTS, et sert dans les liens des notifications. |
| `SECRET_KEY` | oui | – | ≥ 32 caractères aléatoires (`openssl rand -hex 32`). Signe les cookies de session. La changer déconnecte tout le monde. L’app refuse de démarrer sans elle. |
| `SETUP_TOKEN` | premier lancement | – | Jeton à usage unique pour `/setup`. À retirer dès que le premier administrateur existe. |
| `SITE_NAME` | | `Story Shelf` | Nom affiché partout et dans l’app installée. |
| `SITE_TAGLINE` | | – | Ligne sous le nom sur la page de connexion. |
| `DEFAULT_UI_LANG` | | `en` | Langue de l’interface pour les visiteurs qui n’en ont pas choisi et dont le navigateur ne demande aucune des langues disponibles (`en`, ou toute langue de `app/locales`, voir [traduire](translating.md)). |
| `DEFAULT_LANGUAGE` | | `en` | Langue du livre quand une publication ne l’indique pas. Les nouveaux membres commencent aussi avec cette langue et l’anglais comme langues de livres préférées. |
| `TG_API_ID` / `TG_API_HASH` | pour Telegram | – | Depuis my.telegram.org. |
| `TG_BOT_TOKEN` | pour Telegram | – | Depuis @BotFather. |
| `TG_CHANNEL` | pour Telegram | – | Identifiant `-100…` (privé) ou `@name` (public). Plusieurs canaux : séparez-les par des virgules ; le premier est le canal principal ([détails](telegram.md#more-than-one-channel)). |
| `TG_SOURCE_CHANNEL` | | – | Canal ou canaux en lecture seule dont les livres sont copiés dans le premier `TG_CHANNEL` ([détails](telegram.md#copy-books-from-a-read-only-channel)). Le bot n’y publie jamais. |
| `TG_CHANNEL_INVITE` | | – | Lien d’invitation affiché sur les pages des livres et dans les Réglages. Avec plusieurs canaux : un par canal, séparés par des virgules, dans le même ordre que `TG_CHANNEL`. |
| `TG_ADMIN_CHAT` | | – | Votre identifiant d’utilisateur Telegram pour les notifications. |
| `AUDIOBOOK_DL` | | `/opt/audiobook-dl/bin/audiobook-dl` | Le programme audiobook-dl pour *Import from a link* (installé dans l’image Docker). Vide : la fonction est désactivée. |
| `IMPORT_TIMEOUT_MIN` | | `180` | Le téléchargement d’un import est arrêté au bout de ce nombre de minutes. |
| `SPOTDL` | | `/opt/spotdl/bin/spotdl` | spotDL, pour les liens Spotify dans *Import from a link* (installé dans l’image Docker). Chaque membre importe avec les clés de sa propre app Spotify (enregistrées sous *Logins*) ; les administrateurs peuvent utiliser `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` à la place. |
| `SPOTDL_COOKIES` | | `<DATA_DIR>/spotdl-cookies.txt` | Fichier facultatif de cookies YouTube (format Netscape) pour les chansons que YouTube ne donne qu’à un visiteur connecté. Utilisé si le fichier existe, pour les administrateurs uniquement (les autres membres peuvent enregistrer les leurs sous *Logins*). |
| `SPOTDL_TIMEOUT_MIN` | | `10` | Le téléchargement d’une chanson est arrêté au bout de ce nombre de minutes (et retenté une fois). |
| `MAX_FILE_MB` | | `2000` | Les fichiers plus gros ne sont pas téléchargés (marqués en échec). |
| `MAX_EXTRACT_MB` | | `6000` | Les archives qui se décompresseraient au-delà sont refusées (protection contre les bombes zip). |
| `MAX_EXTRACT_FILES` | | `3000` | Les archives qui contiennent plus d’entrées sont refusées. |
| `METADATA_SOURCES` | | `storytel,bookbeat,spotify,apple,muziekweb,librivox,openlibrary` | Où chercher les détails des livres, par ordre de préférence. Laissez vide pour désactiver les recherches en ligne. Les administrateurs peuvent aussi activer et désactiver les sources et changer leur ordre dans *Administration → Metadata sources* ; ce choix l’emporte alors sur ce réglage jusqu’à ce que l’on appuie sur *Use the server setting*. Voir plus bas. |
| `METADATA_COUNTRY` | | `us` | Code pays à deux lettres dont les boutiques sont consultées (Storytel, Spotify, Apple). |
| `BOOKBEAT_MARKET` | | – | Le nom que BookBeat donne au marché de votre pays, comme `germany` ou `sweden`. Sans lui, BookBeat est ignoré. |
| `PREVIEW_SECONDS` | | `30` | Durée de l’extrait. |
| `YOTO_ZIPS` | | `1` | `0` empêche le bot de publier des [ZIP Yoto](telegram.md#yoto-zips). |
| `YOTO_MAX_ZIP_MB` | | `1900` | Taille maximale d’un ZIP Yoto ; les livres plus gros sont découpés en parties. Les bots Telegram peuvent envoyer au plus 2000 Mo. |
| `YOTO_CLIENT_ID` | | – | Client ID de votre app sur [dashboard.yoto.dev](https://dashboard.yoto.dev). Active **Mettre sur ma Yoto** ; voir [plus bas](#put-on-my-yoto). |
| `YOTO_CLIENT_SECRET` | | – | Seulement si votre app Yoto a un secret. Les apps qui utilisent PKCE (le cas habituel) n’en ont pas. |
| `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` | | – | Une app de [developer.spotify.com](https://developer.spotify.com/dashboard) (n’importe quel nom, pas d’URL de redirection) pour utiliser Spotify comme [source de métadonnées](#metadata-sources). Seule l’app se connecte ; aucun compte Spotify n’est associé. |
| `TG_WEB_API_ID` / `TG_WEB_API_HASH` | | `TG_API_ID` / `TG_API_HASH` | Identifiant d’app avec lequel les navigateurs des membres se connectent à Telegram avec leur propre compte pour *Mettre sur ma Yoto*. Vous pouvez créer une app dédiée sur [my.telegram.org](https://my.telegram.org). |
| `YOTO_UPLOAD_ORIGIN` | | l’hôte d’envoi de Yoto | Où les navigateurs envoient les pistes ; ne le changez que si Yoto le déplace (voir [plus bas](#put-on-my-yoto)). |
| `FORWARDED_ALLOW_IPS` | | `127.0.0.1` | Adresses de proxy dont le `X-Forwarded-For` est de confiance (pour la limitation par IP). Mettez l’adresse/le sous-réseau de votre proxy, jamais `*` si le port de l’app est joignable. |
| `DATA_DIR` | | `/data` | Où se trouvent la base de données et les médias (dans le conteneur). |
| `DEV_MODE` | | – | `1` permet de tourner sans `SECRET_KEY`. **Développement uniquement.** |

## Sources de métadonnées

| Source | Utile pour | Remarques |
|---|---|---|
| `storytel` | Livres audio dans de nombreuses langues : narrateur, série et tome, description, éditeur, ISBN, couverture de 640 px | Point de recherche public, pas une API officielle |
| `bookbeat` | Le même genre de données ; un second avis | Point de recherche public, 10 recherches par minute au maximum (l’app attend) |
| `spotify` | Musique pour enfants et fictions audio sous forme d’albums (nombre de chansons, année, couverture de 640 px) et livres audio (auteur, narrateur, description) | Web API officielle ; nécessite `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` (ignorée sans) |
| `apple` | Albums de musique pour enfants (chansons, avec nombre de chansons, genre et couverture de 1000 px) et livres audio de la boutique Apple de `METADATA_COUNTRY` | iTunes Search API publique et officielle, sans clé ; environ 20 recherches par minute (l’app attend) |
| `librivox` | Enregistrements gratuits du domaine public | API officielle |
| `openlibrary` | Livres en général, surtout en anglais | API officielle |

Les points de recherche de Storytel et BookBeat sont ceux qu’utilisent leurs propres sites. Ils peuvent changer sans préavis. Quand une source échoue, les autres fonctionnent toujours et les imports ne s’arrêtent jamais. À l’import, une recherche est faite par livre, plus celles qu’un administrateur lance à la main.

Chaque source, y compris celles ci-dessus, est un fichier JSON qui décrit où chercher et où se trouvent les détails dans la réponse. Les fichiers propres à l’app sont dans [`app/metadata_sources/`](../app/metadata_sources).

### Muziekweb

Muziekweb, la médiathèque musicale des Pays-Bas, possède des CD de chansons pour enfants, d’histoires et de fictions audio avec leurs listes de pistes. Les albums sont trouvés via ses données ouvertes (data.muziekweb.nl, licence ODC-By : les données proviennent de Muziekweb) ; la liste des pistes est lue sur la page de l’album. La source est proposée dans *Chercher les détails* (couverture, année, durée) et *Get track titles*, mais ne remplit jamais d’elle-même les détails d’un livre : un CD du même titre est souvent un autre enregistrement. Les listes de pistes qui ne font que répéter le titre de l’album sont ignorées.

### Réparer une source qui a changé

Quand un site change ses réponses et qu’une source ne trouve plus rien, pas besoin d’une nouvelle version de l’app : copiez le fichier de la source de `app/metadata_sources/` vers `DATA_DIR/sources/` (même nom de fichier), corrigez-le là et redémarrez. Un fichier dans `DATA_DIR/sources/` l’emporte toujours sur le fichier de l’app du même nom ; s’il contient une erreur, le fichier de l’app est utilisé et l’erreur est journalisée. Une pull request avec la correction est la bienvenue, pour que tout le monde en profite.

### Ajouter vos propres sources

Un catalogue de bibliothèque ou une boutique qui n’existe que dans votre pays s’ajoute de la même façon : décrivez-le dans un fichier JSON `DATA_DIR/sources/<name>.json` et ajoutez `<name>` à `METADATA_SOURCES` (ou activez-le dans *Administration → Metadata sources*). Les fichiers sont lus au démarrage ; un fichier contenant une erreur est ignoré et journalisé. Exemple (un catalogue inventé) :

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

- **`name`** est affiché dans *Chercher les détails* ; **`interval`** est le nombre minimal de secondes entre deux requêtes ; **`language`** est la langue de ses livres quand un résultat ne la précise pas ; **`gives_ages`** en fait l’une des sources auxquelles *Complete missing details* demande les âges ; **`themes_from_text`** tire aussi des thèmes des mots du titre et de la description (sinon ils viennent des sujets et étiquettes de la source) ; **`requires`** liste des réglages (comme `BOOKBEAT_MARKET`) sans lesquels la source est ignorée.
- **`hosts`** : les seuls hôtes que la source peut contacter : `site` (recherches, et liens montrés aux membres), `api` (recherches uniquement) et `covers` (images). Tout passe par https.
- **`search`** : une requête, ou une liste de requêtes dont les résultats sont réunis.
  - `url` et `params`. Les paramètres peuvent utiliser `{title}`, `{author}`, `{simple_title}` (le titre sans mots vides), `{norm_title}` (en minuscules, sans ponctuation), `{author_slug}` (le premier auteur tel que les sites écrivent les noms dans les adresses : `annie-m-g-schmidt`), `{country}` / `{COUNTRY}` (`METADATA_COUNTRY`) et `{setting:NAME}` (un réglage de `.env` ; les secrets sont refusés). Un paramètre qui se retrouve vide est omis. Le chemin de `url` peut utiliser les mêmes valeurs sauf les réglages, pour les sites qui listent les livres par auteur (`https://shop.example.org/author/{author_slug}`) ; la requête est ignorée si l’une d’elles est vide. Les valeurs ne vont jamais dans le nom d’hôte ni dans la query de `url` : mettez les valeurs de query dans `params`.
  - `retry_params` sont essayés quand rien n’est trouvé ; les requêtes avec `"fallback": true` seulement ensuite ; `"if": "author"` ignore une requête quand il n’y a pas d’auteur.
  - `type` vaut `html` ou `json`. `items` découpe la réponse en résultats : une expression régulière (son premier groupe est un résultat) pour le HTML, un chemin comme `results` pour le JSON ; `limit` est le nombre de résultats utilisés. Avec plusieurs sortes de résultats dans une réponse, indiquez `results` : une liste de `{"items": …, "fields": …}`.
- **`fields`** (en haut du fichier) : champs partagés par toutes les requêtes de la source.
- **`details`** (facultatif) : pour les `max` meilleurs résultats, la page à l’`url` du résultat est lue pour obtenir plus de champs. Avec `"lazy": true`, elle n’est lue que pour une correspondance sur le point d’être utilisée (les étiquettes de Storytel fonctionnent ainsi).
- **`tracks`** (facultatif) : comment lister les pistes (épisodes, chapitres, chansons) de l’élément auquel un livre a été associé, pour *Get track titles* dans l’administration. Une liste d’entrées ; la première dont le motif `link` correspond au lien du livre et qui renvoie des pistes est utilisée. Chaque entrée a `link` (une expression régulière avec un groupe nommé `id`), `url` et `params` (JSON ; ils peuvent utiliser `{id}`, `{country}` et `{COUNTRY}`), `items` (le chemin vers la liste), `fields` (`title`, et en option `duration` en secondes, `date` et `number`), en option `next` (le chemin vers l’adresse de la page suivante, sur les hôtes de la source) et `sort` (`date` ou `number`). Les titres sont associés aux pistes du livre par titre et durée, jamais par ordre :

  ```json
  "tracks": [{"link": "podcasts\\.example\\.org/show/(?P<id>\\d+)", "url": "https://api.example.org/shows/{id}/episodes",
              "items": "episodes", "next": "next", "sort": "date",
              "fields": {"title": "name", "duration": {"path": "length_ms", "divide": 1000}, "date": "published"}}]
  ```
- **Champs** : `id`, `title`, `author`, `narrator`, `description`, `series`, `series_part`, `publisher`, `isbn`, `language` (un code, un nom de langue ou un code MARC), `year`, `cover_url`, `url`, `category`, `tracks`, `duration` (secondes), plus `age_groups` et `subjects` (listes : des âges comme `2-4`, et des sujets ou étiquettes qui deviennent des thèmes, une catégorie et un âge). Un champ est
  - une expression régulière (HTML ; le premier groupe, ou la correspondance entière),
  - un chemin (JSON) : `name`, `authors[].name`, `people[role=author].name` (seulement les éléments de liste dont le `role` est, ou contient, `author`),
  - `{"after_label": "Age"}` (HTML) : les lignes de texte qui suivent ce libellé sur la page, jusqu’au suivant des `labels` ; une liste de libellés les lit tous,
  - ou une liste de ceux-ci : le premier qui trouve quelque chose est utilisé.

  Un champ écrit sous forme d’objet peut aussi avoir : `pattern` (ne garder que ce qui correspond ; son premier groupe s’il en a un), `before` (couper à un caractère), `replace` (une liste de `[pattern, replacement]`), `format` (`"https://example.org{}"`, ou `"{first_name} {last_name}"` pour un objet), `join` (`true` pour `", "`, ou un séparateur), `limit` (les premières valeurs), `single` (seulement s’il y a exactement une valeur), `largest` + `take` (l’objet ayant la plus grande valeur d’une clé, puis l’une de ses clés : la plus grande image), `divide` (millisecondes en secondes) et `json` (le texte est une liste JSON).
- **`auth`** (facultatif) pour les API qui demandent une clé : `{"type": "client_credentials", "token_url": "https://…", "id_env": "EXAMPLE_ID", "secret_env": "EXAMPLE_SECRET"}` ; la clé et le secret sont lus dans ces réglages, jamais dans le fichier.

Les fichiers de [`app/metadata_sources/`](../app/metadata_sources) montrent chaque option en usage, et des fichiers prêts à l’emploi pour quelques pays se trouvent dans [`examples/sources/`](../examples/sources). Les âges, thèmes et catégories sont déduits de la même façon pour toutes les sources. Lisez les conditions d’un site avant de l’ajouter, et gardez un `interval` raisonnable.

## Pack d’icônes Yoto

Les icônes de piste des ZIP Yoto proviennent de la bibliothèque publique d’icônes de Yoto (environ 500 icônes en pixels d’animaux, de véhicules, de la lune…). Le serveur n’a pas besoin de compte Yoto : vous téléchargez le pack une fois sur n’importe quel ordinateur et le copiez dans le dossier de données.

```bash
# any Yoto API access token, e.g. from a Yoto MYO tool you already use; it is not stored
YOTO_TOKEN=… python tools/fetch_yoto_icons.py ./yoto-icons
scp -r yoto-icons server:/opt/story-shelf/data/      # → DATA_DIR/yoto-icons/index.json + *.png
```

Sans le pack, chaque piste reçoit un chiffre en pixels. Les icônes appartiennent à Yoto ; elles ne servent que dans les ZIP pour vos propres cartes Yoto.

## Mettre sur ma Yoto

Avec `YOTO_CLIENT_ID` défini, les membres peuvent connecter leur **propre** compte Yoto (Réglages → Yoto, ou le bouton sur la page d’un livre) et y mettre un livre d’un seul geste, sans extension de navigateur. **Le serveur ne télécharge ni ne manipule jamais l’audio**, même temporairement :

- La première fois, le membre se connecte à Telegram **dans son navigateur, avec son propre compte** (numéro de téléphone, code et, s’il en a un, son mot de passe de validation en deux étapes). Le navigateur parle directement à Telegram ; la session n’est conservée que dans ce navigateur (IndexedDB) et n’atteint jamais le serveur. *Sign out of Telegram on this device* y met fin.
- Avec **Mettre sur ma Yoto**, le navigateur lit par morceaux le ZIP Yoto du livre depuis le canal (ou la publication elle-même si c’est un ZIP ou un seul fichier audio) et envoie chaque piste directement à Yoto. Le membre doit être dans le canal ; sinon, la page le lui indique. Les publications RAR et 7z sans ZIP Yoto ne peuvent pas être lues dans le navigateur.
- Les membres peuvent aussi choisir à la place un ZIP Yoto ou des fichiers audio enregistrés sur leur appareil.

Le client du navigateur est [mtcute](https://github.com/mtcute/mtcute) (MIT), empaqueté dans `app/static/vendor/` par `tools/tg-client/build.sh` ; il ne se charge que lorsque quelqu’un appuie sur le bouton. Il ne demande à Yoto que les adresses d’envoi à usage unique, puis envoie la couverture et une icône par piste et crée la carte *Make Your Own*. Les livres de plus de 100 pistes deviennent plusieurs cartes. Le membre associe la carte à une carte Yoto vierge dans l’app Yoto. La progression s’affiche sur la page du livre et le membre reçoit une notification quand c’est terminé.

La Content-Security-Policy de la page autorise alors le navigateur à se connecter à l’adresse d’envoi de Yoto (`YOTO_UPLOAD_ORIGIN`, par défaut `https://yoto-media-api-prod-uploads.s3.eu-west-2.amazonaws.com`) et aux serveurs web de Telegram (`wss://*.web.telegram.org`), plus WebAssembly (`'wasm-unsafe-eval'`, pour le chiffrement de Telegram), et rien d’autre. Si Yoto la déplaçait un jour, les envois échoueraient avec « Yoto gave an unexpected upload address » dans le journal ; mettez alors la nouvelle adresse dans `YOTO_UPLOAD_ORIGIN`.

1. Connectez-vous sur [dashboard.yoto.dev](https://dashboard.yoto.dev) et créez une app (ou utilisez celle que vous avez).
2. Ajoutez `https://<your SITE_URL>/yoto/callback` comme **Allowed Callback URL**.
3. Mettez son client ID dans `.env` sous `YOTO_CLIENT_ID` et redémarrez.

Les membres se connectent chez Yoto même (OAuth avec PKCE) ; la bibliothèque ne voit jamais leur mot de passe Yoto. Elle ne demande que `user:content:manage offline_access`, stocke les jetons chiffrés avec une clé dérivée de `SECRET_KEY` (changer `SECRET_KEY` oblige chacun à se reconnecter) et ne les utilise que pour les cartes de ce membre ; ils n’atteignent jamais le navigateur. *Disconnect Yoto* les supprime. Chaque membre peut avoir trois livres en cours d’envoi à la fois ; un envoi que le navigateur ne termine pas est abandonné au bout de 6 heures.

Icônes de piste : l’icône qu’un éditeur ou un administrateur a choisie pour cette piste (touchez une icône dans la liste des pistes d’un livre ; un contributeur peut le faire pour les livres qu’il a ajoutés : une icône de la bibliothèque Yoto, ou une image à lui), sinon une icône correspondante de la bibliothèque publique de Yoto si le pack d’icônes est installé (pas d’envoi nécessaire), sinon l’icône que le site affiche pour cette piste, sinon un chiffre en pixels. Chaque icône personnalisée est envoyée une fois par membre.

**Une carte avec plusieurs livres (My cards).** Les membres peuvent mettre plusieurs livres sur une carte : une série entière (*Make one Yoto card of this series* sur la page d’une série), ou quelques histoires courtes (*Add to a card with more books* sur la page d’un livre). Chaque livre devient un chapitre contenant ses pistes, si bien que le bouton « suivant » du lecteur passe au livre suivant. Un membre peut aussi choisir quelques pistes d’un livre (*Or choose tracks*), par exemple quelques chansons d’un album : chaque piste choisie devient un chapitre à part entière, et seules les pistes choisies sont mises sur la Yoto du membre. La description de la carte liste ses livres et les pistes choisies. Rien n’est envoyé deux fois (la page de la carte demande au serveur, juste avant l’envoi, ce qui manque encore, piste par piste). Yoto ne dit pas combien de temps il garde les envois qui ne sont sur aucune carte : avant de mettre une carte sur Yoto, le serveur demande donc à Yoto, au plus une fois par jour et par piste, si les pistes utilisées sont toujours là ; celles qui ont disparu sont d’abord renvoyées : la carte réutilise les pistes que *Mettre sur ma Yoto* a laissées sur le compte du membre. Un livre qui n’est pas encore sur la Yoto du membre y est mis d’abord quand il met la carte sur Yoto, par son navigateur avec son propre compte Telegram (sans carte du livre lui-même) ; sans Telegram dans le navigateur, il le met d’abord sur Yoto depuis la page du livre. Yoto autorise 100 pistes par carte. Modifier la carte (ordre, livres, couverture) puis appuyer sur *Mettre à jour la carte sur ma Yoto* modifie la même carte. Supprimer une carte demande s’il faut aussi la supprimer du compte Yoto du membre (coché par défaut) ; les pistes envoyées restent sur son compte, pour qu’une nouvelle carte puisse les réutiliser.

Quand quelqu’un change une icône de piste, les cartes que les membres ont créées avec *Mettre sur ma Yoto* sont renvoyées à Yoto avec les nouvelles icônes, une minute après la dernière modification. Seules les icônes changent ; l’audio reste chez Yoto. Cela écrase aussi les modifications qu’un membre a faites sur cette carte dans l’app Yoto (titre, ordre). Les cartes créées avec le ZIP Yoto et l’extension MYO Magic ne sont pas joignables : ces membres réimportent le ZIP (un administrateur peut le refaire avec *Refaire le ZIP Yoto*).

## Dossier de données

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

Propriétaire uid/gid `10001`, mode `700`.
