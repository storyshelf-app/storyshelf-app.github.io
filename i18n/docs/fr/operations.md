# Exploitation

## Sauvegardes

Ce qui compte :

| Chemin | Pourquoi | Reconstructible ? |
|---|---|---|
| `data/library.db` | membres, livres (y compris les modifications manuelles), avis, favoris | **Non, sauvegardez-le** |
| `data/telegram.session` | connexion du bot | Oui (se reconnecte tout seul) |
| `data/media/` | couvertures et extraits | Oui (*Retraiter*) ; les couvertures envoyées sont perdues |

**Sauvegarde nocturne (tout hôte Docker) :**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

Cela écrit `library-YYYY-MM-DD.db` avec la sauvegarde à chaud de SQLite, donc cohérente même pendant que l’app tourne. Copiez ensuite `/opt/story-shelf/backups` **hors site et chiffré**, par exemple avec restic vers un stockage compatible S3. Les sauvegardes contiennent des données personnelles et des empreintes de mots de passe.

Vous pouvez aussi télécharger une sauvegarde à tout moment depuis **Administration → Maintenance**.

**Restaurer**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## Mettre à jour

Script Traefik : relancez-le. Il récupère le code, reconstruit (avec les dernières mises à jour de sécurité de l’image de base) et redémarre :

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose :

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

Le schéma de la base est créé et mis à jour automatiquement au démarrage. Reconstruisez au moins une fois par mois, même sans changement de code, pour que l’image de base et ffmpeg reçoivent les correctifs de sécurité. Dependabot ouvre des pull requests pour les nouveaux paquets Python, les images Docker de base et les GitHub Actions.

## Surveillance

- `GET /health` renvoie `{"ok": true}`. Pointez Uptime Kuma (ou équivalent) sur `https://HOST/health`.
- Le conteneur a un `HEALTHCHECK` Docker ; `docker ps` affiche *healthy*.
- Journaux : `docker logs -f story-shelf`. Les connexions échouées et les blocages de compte sont journalisés comme avertissements.
- **Administration → Vue d’ensemble** affiche des alertes pour tout ce qui demande de l’attention.

## Dépannage

| Symptôme | Solution |
|---|---|
| Le conteneur s’arrête avec *SECRET_KEY must be set* | Mettez un `SECRET_KEY` de 32+ caractères dans `.env`. |
| *Permission denied* sur `/data` | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| Canal *Non connecté* : `ChannelPrivateError` / `ChannelInvalidError` | Le bot n’est pas administrateur du canal, ou `TG_CHANNEL` est faux (doit commencer par `-100`). Avec plusieurs canaux, seuls ceux que le bot ne peut pas ouvrir sont ignorés ; *Administration → Canal* les liste. |
| Canal *Non connecté* : `ApiIdInvalidError` | `TG_API_ID`/`TG_API_HASH` incorrects. |
| Canal *Non connecté* : `AccessTokenInvalidError` | Jeton du bot incorrect ou révoqué. |
| Les nouveaux messages n’apparaissent pas | Regardez *Administration → Canal*. La file est-elle bloquée ou le message a-t-il échoué ? Cliquez sur *Analyser le canal maintenant*. |
| *Ouvrir dans Telegram* dit que le message n’existe pas | Le membre n’est pas dans le canal. Envoyez-lui le lien d’invitation. |
| Tout le monde a été déconnecté | `SECRET_KEY` a changé. |
| Bloqué en tant que seul administrateur | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`. Connectez-vous ensuite et changez-le. |
