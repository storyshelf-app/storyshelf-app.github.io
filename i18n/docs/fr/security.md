# Sécurité

Story Shelf est conçu pour être sûr par défaut pour un petit groupe privé. Cette page explique ce qui est protégé et comment. Elle donne aussi des conseils pratiques à **la personne qui héberge le site**, qui porte l’essentiel du risque.

- [Ce que fait l’app pour vous protéger](#what-the-app-does-to-protect-you)
- [Modèle de menace](#threat-model)
- [Conseils pour la personne qui héberge le site](#advice-for-the-person-hosting-the-site)
- [Liste de contrôle de durcissement](#hardening-checklist)
- [Signaler un problème](#reporting-a-problem)

---

## Ce que fait l’app pour vous protéger

### Comptes et sessions
- **Sur invitation uniquement.** Personne n’entre sans qu’un administrateur approuve la demande. Il n’y a aucun contenu public ; chaque page sauf la connexion/la demande d’accès exige un compte, y compris les couvertures et les extraits.
- Les **mots de passe** sont hachés avec **scrypt** (N=2¹⁵, r=8, p=1, sel aléatoire). La longueur minimale est de 10 caractères (12 pour le premier administrateur), et les mots de passe trop faciles sont refusés.
- **Protection contre la force brute** : 20 tentatives par IP par 15 minutes, et un compte se verrouille 15 minutes après 8 mauvais mots de passe. Les adresses connues et inconnues prennent le même temps et reçoivent la même réponse, pour qu’un attaquant ne puisse pas savoir quels comptes existent. La demande d’accès ne révèle pas si une adresse est déjà inscrite.
- Les **sessions** sont signées, `HttpOnly`, `Secure` (en HTTPS) et `SameSite=Lax`. La session est régénérée à la connexion (pas de fixation de session). Sans « Rester connecté », elle expire après 12 heures.
- **Révocation des sessions** : changer ou réinitialiser un mot de passe, bloquer ou « Se déconnecter partout » invalide immédiatement toutes les sessions de ce membre.
- **CSRF** : chaque requête qui modifie quelque chose exige un jeton par session.
- Les **pages d’administration** exigent un compte administrateur. Placez une connexion supplémentaire avec 2FA devant `/admin` dans votre proxy inverse (voir plus bas) ; le script Traefik donne à `/admin` son propre routeur pour cela. Les administrateurs ne peuvent pas se bloquer, se rétrograder ni se supprimer eux-mêmes, et le dernier administrateur ne peut pas supprimer son compte.
- **Journal d’activité** de chaque action d’administration.

### Durcissement web
- **Content-Security-Policy** stricte : uniquement les scripts, styles, images et médias du site lui-même. Pas de scripts en ligne, pas de ressources tierces, pas de CDN ni de polices externes, donc pas de pistage. `frame-ancestors 'none'` bloque le clickjacking.
- `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` (Telegram et les autres sites ne voient jamais de quelle page vient un lien), une `Permissions-Policy` restrictive, `Cross-Origin-Opener/Resource-Policy`, HSTS en HTTPS.
- **Non indexé** : `X-Robots-Tag: noindex, nofollow, noarchive` sur chaque réponse, `robots.txt` interdit tout, et `<meta name="robots">`. Le site n’apparaît pas dans les moteurs de recherche.
- Les pages HTML sont envoyées avec `Cache-Control: no-store`, pour que les ordinateurs partagés ne gardent pas les pages des membres en cache.
- Toute sortie est échappée par l’auto-échappement de Jinja. Tout le SQL est paramétré ; les noms de colonnes dynamiques sont vérifiés par rapport au schéma.
- Protection contre les redirections ouvertes sur les liens `next=` ; aucun point d’accès de documentation d’API n’est exposé.

### Fichiers du canal (entrée non fiable)
Tout ce qui est publié dans le canal est traité comme hostile :
- Limite de taille avant le téléchargement (`MAX_FILE_MB`).
- Archives : la taille totale décompressée et le nombre de fichiers sont vérifiés **avant** l’extraction (protection contre les bombes zip). Les entrées qui sortiraient du dossier de travail (`../`, chemins absolus) sont ignorées, les liens symboliques supprimés, et un en-tête ZIP mensonger interrompt l’extraction.
- Les images sont décodées avec une limite de pixels (protection contre les bombes de décompression) et **réencodées** en un JPEG neuf. Les métadonnées et tout ce qui était caché dans l’original disparaissent.
- Les extraits sont réencodés par ffmpeg, sans métadonnées. Les sous-processus ont des délais.
- Les dossiers de travail sont supprimés après chaque fichier. Les livres audio eux-mêmes ne sont **jamais stockés** sur le serveur, seulement les métadonnées, une couverture et un extrait de 30 secondes. Les ZIP Yoto sont construits dans le dossier de travail, envoyés dans le canal puis supprimés (seuls les imports locaux de *test* gardent les leurs, dans `yoto-local/`, jusqu’à ce que vous supprimiez le livre).
- Le bot n’a besoin que du droit *Post messages* : il peut publier et supprimer **ses propres** messages (les ZIP Yoto et les livres envoyés sur le site), jamais ceux des autres. Ses ZIP Yoto sont reconnus et jamais traités comme des livres.
- ***Upload a book*** (administrateurs uniquement, avec vérification CSRF) : uniquement des fichiers audio, de livre et d’archive, noms débarrassés des chemins et des caractères dangereux, taille totale dans la limite de `MAX_FILE_MB`, chaque morceau de 16 Mo au plus et ajouté uniquement à la position exacte attendue par le serveur. Les morceaux vont dans `DATA_DIR/uploads/<random id>/` et sont supprimés dès que le bot a publié le fichier (les envois inachevés après 24 heures). Le fichier publié passe ensuite par les mêmes contrôles que toute publication du canal.

### Télécharger depuis le site
- Désactivé pour chaque compte jusqu’à ce qu’un administrateur l’active compte par compte (Administration → Membres). Sans cela, `/book/<id>/download` répond 403.
- Le fichier est lu dans le canal avec la session Telegram de l’app et transmis au navigateur au fur et à mesure ; rien n’est écrit sur le disque. Seules les publications du livre lui-même (la publication d’origine et ses ZIP Yoto) peuvent être récupérées, jamais un message quelconque.
- Chaque téléchargement est enregistré (journal d’activité, `book.download`) ; les membres peuvent en faire 25 par jour.

### Importer depuis un lien
- Administrateurs uniquement (avec vérification CSRF). Les identifiants des boutiques sont chiffrés avec une clé dérivée de `SECRET_KEY` (Fernet) et jamais envoyés à une page ; pour un téléchargement, seul l’identifiant de cette boutique est écrit dans un fichier de configuration, dans un dossier de travail privé (`0700`/`0600`) supprimé ensuite. La sortie du programme est journalisée avec les identifiants masqués.
- Pour Storytel, l’app se connecte aussi elle-même avec cet identifiant, uniquement pour mettre le livre importé dans la bibliothèque puis l’en retirer (`app/store_shelf.py`) ; rien d’autre n’est lu ni modifié.
- audiobook-dl tourne en tant qu’utilisateur de l’app dans son propre environnement Python, avec un environnement minimal et une limite de temps. Ses fichiers passent par le même import de canal que toute publication, et sont supprimés une fois publiés.

### Requêtes sortantes
- L’app ne contacte que Telegram et les sources de métadonnées que vous activez (Storytel, BookBeat, Spotify, Apple, Muziekweb, LibriVox, Open Library ; voir `METADATA_SOURCES`). Les recherches n’envoient **que le titre et l’auteur** d’un livre, jamais rien sur les membres, et sont limitées par source. Les résultats sont traités comme non fiables : le HTML est retiré, les liens ne sont gardés que vers les sites des sources elles-mêmes, et les couvertures ne sont téléchargées que depuis leurs hôtes d’images connus.
- La récupération d’une image (URL de couverture, couverture de métadonnées) refuse les adresses privées, de bouclage, link-local et réservées, même après redirection (protection contre la SSRF), limite la taille et réencode le résultat. Les aperçus de couverture dans l’administration sont récupérés et réencodés par le serveur, si bien que le navigateur ne charge jamais d’images extérieures et que la CSP stricte reste intacte.
- Les notifications à l’administrateur ne contiennent jamais d’adresses e-mail ni de mots de passe.
- **Mettre sur ma Yoto** (uniquement avec `YOTO_CLIENT_ID`) : les membres se connectent chez Yoto elle-même (code d’autorisation OAuth avec PKCE et vérification de `state`) ; l’app ne voit jamais les mots de passe Yoto. Les jetons sont stockés **chiffrés** (Fernet, clé dérivée de `SECRET_KEY`), renouvelés sous verrou (les jetons de rafraîchissement Yoto sont à usage unique) et supprimés lors de *Disconnect Yoto*, de la suppression du compte, ou quand Yoto les refuse. Le serveur n’appelle que `login.yotoplay.com` et `api.yotoplay.com` et **ne télécharge ni ne manipule jamais d’audio** : le navigateur du membre lit le ZIP Yoto sur son propre appareil et envoie les pistes directement à l’adresse à usage unique fournie par Yoto. Le serveur ne transmet que des adresses sur l’hôte d’envoi de Yoto (`YOTO_UPLOAD_ORIGIN`), qui est aussi la seule adresse extérieure à laquelle la CSP autorise la page à se connecter. Les jetons n’atteignent jamais le navigateur. Elle ne crée des cartes que sur le propre compte du membre.
- Les **icônes de piste** envoyées par les membres sont décodées avec Pillow (5 Mo max., limite contre les bombes de décompression), réencodées en PNG 16x16 et stockées sous un nom haché ; les octets envoyés ne sont jamais conservés ni servis. Chaque modification figure dans le journal d’activité.
- **Telegram dans le navigateur du membre** (pour *Mettre sur ma Yoto*) : les membres se connectent à Telegram avec leur propre compte, dans leur propre navigateur, directement auprès des serveurs de Telegram. Le code de connexion, le mot de passe et la session n’atteignent jamais le serveur de la bibliothèque ; la session est stockée dans l’IndexedDB de ce navigateur et sert uniquement à lire les publications des livres que le membre met sur Yoto. L’identifiant de l’app (`TG_WEB_API_ID`/`TG_WEB_API_HASH`) est visible des membres connectés, comme pour tout client web Telegram ; il ne donne accès ni au bot ni à aucun compte. Comme un script du site peut utiliser cette session, la CSP stricte (`script-src 'self'`, pas de scripts en ligne) compte encore plus ici ; `'wasm-unsafe-eval'` n’autorise que WebAssembly, pas l’`eval` de JavaScript.
- **Telegram pour les membres** : le bot ne lie une discussion privée à un compte qu’avec un code à usage unique (valable 15 minutes, comparé en temps constant) issu de la page de réglages du membre. Il ne répond qu’à `/start` et `/stop`.

### Conteneur
- Tourne en tant qu’utilisateur non privilégié (uid 10001), avec un **système de fichiers racine en lecture seule**, **toutes les capacités Linux retirées**, `no-new-privileges`, des limites de mémoire et de processus, et `tini` comme init.
- Pas de socket Docker et aucun chemin de l’hôte en dehors de son propre dossier de données.
- Le port n’est jamais publié sur internet : Compose se lie à `127.0.0.1`, le script Traefik n’utilise que le réseau Docker interne.
- `X-Forwarded-For` n’est pris en compte que depuis le réseau du proxy inverse (`FORWARDED_ALLOW_IPS`), pour que les limites ne puissent pas être contournées avec des en-têtes falsifiés.

### Vie privée (RGPD)
- Minimisation des données : nom, e-mail, nom d’utilisateur Telegram facultatif, prénoms/surnoms des enfants, favoris, téléchargements, avis, retours. Pas de pistage, pas de statistiques, pas de requêtes tierces depuis le navigateur.
- Les membres peuvent eux-mêmes **télécharger toutes leurs données** (JSON) et **supprimer leur compte**.

---

## Modèle de menace

| Menace | Parade |
|---|---|
| Quelqu’un de l’extérieur devine des mots de passe | Limites, verrouillage de compte, hachage robuste, invitation uniquement, blocage d’IP facultatif au proxy (CrowdSec, fail2ban) |
| Cookie de session volé | Cookies HttpOnly/Secure, HTTPS uniquement, « Se déconnecter partout », sessions courtes sans « Rester connecté » |
| Membre malveillant (XSS via un avis, etc.) | Auto-échappement + CSP stricte sans scripts en ligne |
| Compte administrateur compromis | Connexion supplémentaire avec 2FA devant `/admin` au proxy ; journal d’activité ; peu d’administrateurs |
| Fichier malveillant publié dans le canal | Limites, extraction sûre, réencodage, conteneur non privilégié en lecture seule |
| Prise de contrôle du serveur via l’app | Pas de root, aucune capacité, système de fichiers en lecture seule, pas de socket Docker, réseau isolé |
| Fuite de données via les sauvegardes | Les sauvegardes ne contiennent que des empreintes ; stockez-les chiffrées et hors site |
| Moteurs de recherche / aperçus de liens qui exposent le site | noindex partout, `no-referrer`, chaque page exige une connexion |
| Votre IP personnelle exposée | Utilisez un proxy/CDN et ne publiez pas l’IP du serveur |

Hors périmètre : la protection du canal Telegram lui-même (la sécurité de Telegram s’applique) et les administrateurs malveillants.

---

## Conseils pour la personne qui héberge le site

Vous faites tourner le serveur, possédez le domaine, administrez le canal et détenez les données de tout le monde. Vous êtes donc la personne la plus exposée, juridiquement et techniquement. Prenez ces points au sérieux.

### 1. Contenu et droit d’auteur : vous êtes responsable
- **Ne partagez que l’audio que vous avez le droit de partager** : vos propres enregistrements, des œuvres du domaine public ou du contenu dont la licence permet le partage dans votre groupe. Les livres audio commerciaux et l’audio des lecteurs pour enfants sont généralement protégés. Acheter un exemplaire donne rarement le droit de le partager avec d’autres familles, même en privé.
- Partager du contenu protégé peut entraîner des demandes de retrait, la perte de votre compte ou canal Telegram, des réclamations des ayants droit et, dans certains pays, des amendes ou une responsabilité pénale. « C’était un groupe fermé » n’est en général **pas** une défense juridique.
- Le site n’héberge pas les fichiers, mais faire tourner le catalogue, le bot et le canal fait tout de même de vous la personne qui facilite le partage.
- Retirez rapidement un contenu quand on vous le demande, et gardez le *Journal d’activité* pour pouvoir montrer ce que vous avez fait.
- En cas de doute, consultez un avocat de votre pays avant d’inviter qui que ce soit.

### 2. Gardez votre identité séparée
- Envisagez un **compte Telegram distinct** (avec son propre numéro de téléphone) pour posséder le canal et créer les clés d’API, plutôt que votre compte personnel.
- Dans le canal, laissez **« Sign messages » désactivé**. Utilisez un nom et une description de canal neutres, sans votre nom.
- Utilisez un domaine/sous-domaine qui ne contient pas votre nom. Activez la **confidentialité WHOIS** chez votre registraire.
- N’utilisez pas votre adresse e-mail personnelle pour le compte administrateur si vous voulez garder les choses séparées.

### 3. Protégez votre réseau et votre serveur
- **N’exposez jamais directement le port de l’app.** Seul votre proxy inverse HTTPS doit être joignable.
- Placez un proxy/CDN devant (par exemple Cloudflare avec le proxy activé). Les visiteurs et quiconque consulte le domaine voient alors l’IP du CDN, pas votre IP personnelle. Ne publiez pas non plus l’IP du serveur ailleurs : pas d’enregistrements DNS sans proxy pour le même hôte, ni de liens directs.
- Sur un serveur domestique, faites tourner le site sur une machine/VM qui ne contient pas vos fichiers personnels. Idéalement dans un segment réseau séparé (VLAN/DMZ).
- Tenez le système hôte, Docker et l’image **à jour** (reconstruction mensuelle ; Dependabot aide). Activez les mises à jour de sécurité automatiques sur l’hôte.
- Au proxy : bloquez les IP abusives (par exemple avec **CrowdSec** ou **fail2ban**) et placez une **connexion avec 2FA** devant `/admin` (par exemple Authelia ou Authentik en forward-auth).
- Ne donnez au bot que **Post messages** dans le canal (pour les ZIP Yoto) et désactivez « join groups » dans @BotFather.

### 4. Protégez les données que vous détenez sur les autres
- Au sens du RGPD, vous êtes le **responsable du traitement** des données de vos membres. Collectez le moins possible (l’app le fait déjà), dites aux membres ce que vous stockez (la page Réglages le fait), et supprimez les comptes sur demande.
- **Chiffrez les sauvegardes** et gardez-les hors site. Une sauvegarde volée révèle des noms, des adresses e-mail et ce que les familles ont écouté.
- Limitez le nombre d’administrateurs. Toute personne ayant les droits d’administration voit les adresses e-mail et l’historique des téléchargements.
- Ne partagez pas de captures d’écran de l’administration.

### 5. Secrets
- `.env` est en `chmod 600`, jamais commité, jamais collé dans des discussions ou des issues.
- Si un secret fuite :
  - `SECRET_KEY` : remplacez-le. Tout le monde est déconnecté.
  - `TG_BOT_TOKEN` : dans @BotFather, utilisez `/revoke`, puis mettez `.env` à jour.
  - `TG_API_HASH` : sur my.telegram.org, puis mettez `.env` à jour.
  - Dans tous les cas, vérifiez aussi le *Journal d’activité*.
- Supprimez `SETUP_TOKEN` après la création du premier administrateur.
- Utilisez un gestionnaire de mots de passe et un mot de passe unique pour le compte administrateur ; activez la 2FA sur la connexion du proxy, GitHub, votre registraire, votre fournisseur DNS/CDN et Telegram (validation en deux étapes).

### 6. Ayez un plan de sortie
Sachez comment tout arrêter rapidement :
1. Arrêtez le conteneur : `docker rm -f story-shelf`.
2. Supprimez le canal ou révoquez le lien d’invitation dans Telegram.
3. Supprimez l’enregistrement DNS.
4. Supprimez `data/` et les sauvegardes si nécessaire.

---

## Liste de contrôle de durcissement

- [ ] HTTPS uniquement ; HTTP redirige ; port de l’app non joignable de l’extérieur
- [ ] Le proxy/CDN masque l’IP d’origine ; confidentialité WHOIS activée
- [ ] `/admin` derrière une connexion supplémentaire avec 2FA au proxy
- [ ] CrowdSec ou fail2ban actif sur le proxy
- [ ] `SECRET_KEY` aléatoire et privé ; `SETUP_TOKEN` supprimé
- [ ] `.env` et `data/` en mode 600/700 et appartenant à l’uid 10001
- [ ] Identité Telegram distincte pour le canal ; « Sign messages » désactivé ; bot avec seulement *Post messages* ; `/setjoingroups` désactivé
- [ ] Sauvegardes chiffrées, hors site et testées
- [ ] Reconstruction/mises à jour mensuelles ; PR Dependabot relues
- [ ] Uniquement du contenu que vous avez le droit de partager

## Signaler un problème

Vous avez trouvé un problème de sécurité ? N’ouvrez pas d’issue publique. Contactez directement la personne propriétaire du dépôt. Voir [SECURITY.md](../SECURITY.md).
