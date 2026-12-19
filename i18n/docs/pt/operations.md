# Operação

## Backups

O que importa:

| Caminho | Por quê | Dá para refazer? |
|---|---|---|
| `data/library.db` | membros, livros (incl. edições manuais), avaliações, favoritos | **Não, faça backup** |
| `data/telegram.session` | login do bot | Sim (entra de novo sozinho) |
| `data/media/` | capas e prévias | Sim (*Processar de novo*); capas enviadas se perdem |

**Backup noturno (qualquer host Docker):**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

Isso grava `library-YYYY-MM-DD.db` com o backup online do SQLite, então fica consistente mesmo com o app rodando. Depois copie `/opt/story-shelf/backups` **para fora do servidor e criptografado**, por exemplo com restic para um armazenamento compatível com S3. Backups contêm dados pessoais e hashes de senha.

Você também pode baixar um backup a qualquer momento em **Administração → Manutenção**.

**Restaurar**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## Atualizar

Script do Traefik: rode de novo. Ele baixa o código, reconstrói (com as atualizações de segurança mais recentes da imagem base) e reinicia:

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose:

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

O esquema do banco de dados é criado e atualizado automaticamente na inicialização. Reconstrua pelo menos uma vez por mês, mesmo sem mudanças de código, para que a imagem base e o ffmpeg recebam correções de segurança. O Dependabot abre pull requests para novos pacotes Python, imagens base do Docker e GitHub Actions.

## Monitoramento

- `GET /health` retorna `{"ok": true}`. Aponte o Uptime Kuma (ou similar) para `https://HOST/health`.
- O contêiner tem um `HEALTHCHECK` do Docker; `docker ps` mostra *healthy*.
- Logs: `docker logs -f story-shelf`. Logins com falha e bloqueios de conta são registrados como avisos.
- **Administração → Visão geral** mostra alertas de tudo que precisa de atenção.

## Solução de problemas

| Sintoma | Correção |
|---|---|
| O contêiner sai com *SECRET_KEY must be set* | Coloque um `SECRET_KEY` de 32+ caracteres no `.env`. |
| *Permission denied* em `/data` | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| Canal *Não conectado*: `ChannelPrivateError` / `ChannelInvalidError` | O bot não é administrador do canal, ou `TG_CHANNEL` está errado (deve começar com `-100`). Com vários canais, só os que o bot não consegue abrir são ignorados; *Administração → Canal* lista quais. |
| Canal *Não conectado*: `ApiIdInvalidError` | `TG_API_ID`/`TG_API_HASH` errados. |
| Canal *Não conectado*: `AccessTokenInvalidError` | Token do bot errado ou revogado. |
| Novas publicações não aparecem | Veja *Administração → Canal*. A fila travou ou a publicação falhou? Clique em *Varrer o canal agora*. |
| *Abrir no Telegram* diz que a publicação não existe | O membro não está no canal. Envie o link de convite. |
| Todo mundo foi desconectado | `SECRET_KEY` mudou. |
| Bloqueado sendo o único administrador | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`. Depois entre e troque a senha. |
