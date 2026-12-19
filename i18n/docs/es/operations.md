# Operación

## Copias de seguridad

Lo que importa:

| Ruta | Por qué | ¿Se puede reconstruir? |
|---|---|---|
| `data/library.db` | miembros, libros (incl. cambios manuales), reseñas, favoritos | **No, haz copia** |
| `data/telegram.session` | inicio de sesión del bot | Sí (vuelve a iniciar sesión solo) |
| `data/media/` | portadas y avances | Sí (*Procesar de nuevo*); las portadas subidas se pierden |

**Copia nocturna (cualquier host Docker):**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

Esto escribe `library-YYYY-MM-DD.db` con la copia en caliente de SQLite, así que es coherente aunque la app esté en marcha. Después copia `/opt/story-shelf/backups` **fuera del servidor y cifrado**, por ejemplo con restic a un almacenamiento compatible con S3. Las copias contienen datos personales y hashes de contraseñas.

También puedes descargar una copia en cualquier momento desde **Administración → Mantenimiento**.

**Restaurar**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## Actualizar

Script de Traefik: vuelve a ejecutarlo. Descarga el código, reconstruye (con las últimas actualizaciones de seguridad de la imagen base) y reinicia:

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose:

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

El esquema de la base de datos se crea y actualiza solo al arrancar. Reconstruye al menos una vez al mes, aunque no haya cambios de código, para que la imagen base y ffmpeg reciban parches de seguridad. Dependabot abre pull requests para nuevos paquetes de Python, imágenes base de Docker y GitHub Actions.

## Supervisión

- `GET /health` devuelve `{"ok": true}`. Apunta Uptime Kuma (o similar) a `https://HOST/health`.
- El contenedor tiene un `HEALTHCHECK` de Docker; `docker ps` muestra *healthy*.
- Registros: `docker logs -f story-shelf`. Los inicios de sesión fallidos y los bloqueos de cuenta se registran como avisos.
- **Administración → Resumen** muestra avisos de todo lo que necesita atención.

## Solución de problemas

| Síntoma | Solución |
|---|---|
| El contenedor se cierra con *SECRET_KEY must be set* | Pon un `SECRET_KEY` de 32+ caracteres en `.env`. |
| *Permission denied* en `/data` | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| Canal *No conectado*: `ChannelPrivateError` / `ChannelInvalidError` | El bot no es administrador del canal, o `TG_CHANNEL` es incorrecto (debe empezar por `-100`). Con varios canales, solo se omiten los que el bot no puede abrir; *Administración → Canal* los muestra. |
| Canal *No conectado*: `ApiIdInvalidError` | `TG_API_ID`/`TG_API_HASH` incorrectos. |
| Canal *No conectado*: `AccessTokenInvalidError` | Token del bot incorrecto o revocado. |
| Las publicaciones nuevas no aparecen | Revisa *Administración → Canal*. ¿La cola está atascada o falló la publicación? Pulsa *Escanear el canal ahora*. |
| *Abrir en Telegram* dice que la publicación no existe | El miembro no está en el canal. Envíale el enlace de invitación. |
| Se cerró la sesión de todo el mundo | Cambió `SECRET_KEY`. |
| Bloqueado siendo el único administrador | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`. Luego inicia sesión y cámbiala. |
