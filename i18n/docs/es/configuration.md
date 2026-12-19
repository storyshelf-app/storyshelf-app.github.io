# Configuración

Todos los ajustes son variables de entorno, normalmente en `.env` (ver `.env.example`). Reinicia el contenedor después de cambiarlos.

| Variable | Obligatoria | Por defecto | Descripción |
|---|---|---|---|
| `SITE_URL` | sí | – | URL pública incl. `https://`. Activa las cookies seguras y HSTS, y se usa en los enlaces de las notificaciones. |
| `SECRET_KEY` | sí | – | ≥ 32 caracteres aleatorios (`openssl rand -hex 32`). Firma las cookies de sesión. Cambiarla cierra la sesión de todo el mundo. La app no arranca sin ella. |
| `SETUP_TOKEN` | primera vez | – | Token de un solo uso para `/setup`. Quítalo cuando exista el primer administrador. |
| `SITE_NAME` | | `Story Shelf` | Nombre que se muestra en todas partes y en la app instalada. |
| `SITE_TAGLINE` | | – | Línea bajo el nombre en la página de inicio de sesión. |
| `DEFAULT_UI_LANG` | | `en` | Idioma de la interfaz para visitantes que no han elegido uno y cuyo navegador no pide ninguno de los idiomas disponibles (`en`, o cualquier idioma de `app/locales`, ver [traducir](translating.md)). |
| `DEFAULT_LANGUAGE` | | `en` | Idioma del libro cuando una publicación no lo indica. Los miembros nuevos también empiezan con este idioma y el inglés como idiomas de libros preferidos. |
| `TG_API_ID` / `TG_API_HASH` | para Telegram | – | De my.telegram.org. |
| `TG_BOT_TOKEN` | para Telegram | – | De @BotFather. |
| `TG_CHANNEL` | para Telegram | – | Id `-100…` (privado) o `@name` (público). Varios canales: sepáralos con comas; el primero es el principal ([detalles](telegram.md#more-than-one-channel)). |
| `TG_SOURCE_CHANNEL` | | – | Canal(es) de solo lectura cuyos libros se copian al primer `TG_CHANNEL` ([detalles](telegram.md#copy-books-from-a-read-only-channel)). El bot nunca publica allí. |
| `TG_CHANNEL_INVITE` | | – | Enlace de invitación que se muestra en las páginas de libros y en Ajustes. Con varios canales: uno por canal, separados por comas, en el mismo orden que `TG_CHANNEL`. |
| `TG_ADMIN_CHAT` | | – | Tu id de usuario de Telegram para las notificaciones. |
| `AUDIOBOOK_DL` | | `/opt/audiobook-dl/bin/audiobook-dl` | El programa audiobook-dl para *Import from a link* (instalado en la imagen de Docker). Vacío: la función está desactivada. |
| `IMPORT_TIMEOUT_MIN` | | `180` | La descarga de una importación se detiene tras estos minutos. |
| `SPOTDL` | | `/opt/spotdl/bin/spotdl` | spotDL, para enlaces de Spotify en *Import from a link* (instalado en la imagen de Docker). Cada miembro importa con las claves de su propia app de Spotify (guardadas en *Logins*); los administradores pueden usar `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` en su lugar. |
| `SPOTDL_COOKIES` | | `<DATA_DIR>/spotdl-cookies.txt` | Archivo opcional de cookies de YouTube (formato Netscape) para canciones que YouTube solo da a visitantes con sesión iniciada. Se usa si el archivo existe, solo para administradores (los demás miembros pueden guardar las suyas en *Logins*). |
| `SPOTDL_TIMEOUT_MIN` | | `10` | La descarga de una canción se detiene tras estos minutos (y se intenta una vez más). |
| `MAX_FILE_MB` | | `2000` | Los archivos más grandes no se descargan (se marcan como fallidos). |
| `MAX_EXTRACT_MB` | | `6000` | Se rechazan los archivos comprimidos que se descomprimirían a más (protección contra bombas zip). |
| `MAX_EXTRACT_FILES` | | `3000` | Se rechazan los archivos comprimidos con más entradas. |
| `METADATA_SOURCES` | | `storytel,bookbeat,spotify,apple,muziekweb,librivox,openlibrary` | Dónde se buscan los datos de los libros, por orden de preferencia. Déjalo vacío para desactivar las búsquedas en línea. Los administradores también pueden activar y desactivar fuentes y cambiar su orden en *Administración → Metadata sources*; esa elección prevalece sobre este ajuste hasta que se pulse *Use the server setting*. Ver más abajo. |
| `METADATA_COUNTRY` | | `us` | Código de país de dos letras cuyas tiendas se consultan (Storytel, Spotify, Apple). |
| `BOOKBEAT_MARKET` | | – | El nombre que da BookBeat al mercado de tu país, como `germany` o `sweden`. Sin él, BookBeat se omite. |
| `PREVIEW_SECONDS` | | `30` | Duración del avance. |
| `YOTO_ZIPS` | | `1` | `0` impide que el bot publique [ZIP de Yoto](telegram.md#yoto-zips). |
| `YOTO_MAX_ZIP_MB` | | `1900` | ZIP de Yoto más grande; los libros mayores se dividen en partes. Los bots de Telegram pueden subir como mucho 2000 MB. |
| `YOTO_CLIENT_ID` | | – | Client ID de tu app en [dashboard.yoto.dev](https://dashboard.yoto.dev). Activa **Poner en mi Yoto**; ver [más abajo](#put-on-my-yoto). |
| `YOTO_CLIENT_SECRET` | | – | Solo si tu app de Yoto tiene un secret. Las apps que usan PKCE (lo habitual) no lo tienen. |
| `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` | | – | Una app de [developer.spotify.com](https://developer.spotify.com/dashboard) (cualquier nombre, sin URL de redirección) para usar Spotify como [fuente de metadatos](#metadata-sources). Solo inicia sesión la app; no se vincula ninguna cuenta de Spotify. |
| `TG_WEB_API_ID` / `TG_WEB_API_HASH` | | `TG_API_ID` / `TG_API_HASH` | Id de app con el que los navegadores de los miembros inician sesión en Telegram con su propia cuenta para *Poner en mi Yoto*. Puedes crear una app aparte para ello en [my.telegram.org](https://my.telegram.org). |
| `YOTO_UPLOAD_ORIGIN` | | el host de subida de Yoto | Adónde suben los navegadores las pistas; cámbialo solo si Yoto lo traslada (ver [más abajo](#put-on-my-yoto)). |
| `FORWARDED_ALLOW_IPS` | | `127.0.0.1` | Direcciones de proxy cuyo `X-Forwarded-For` es de confianza (para limitar peticiones por IP). Pon la dirección/subred de tu proxy, nunca `*` si el puerto de la app es accesible. |
| `DATA_DIR` | | `/data` | Dónde están la base de datos y los archivos multimedia (dentro del contenedor). |
| `DEV_MODE` | | – | `1` permite arrancar sin `SECRET_KEY`. **Solo para desarrollo.** |

## Fuentes de metadatos

| Fuente | Útil para | Notas |
|---|---|---|
| `storytel` | Audiolibros en muchos idiomas: narrador, serie y número, descripción, editorial, ISBN, portada de 640 px | Punto de búsqueda público, no es una API oficial |
| `bookbeat` | El mismo tipo de datos; una segunda opinión | Punto de búsqueda público, máx. 10 búsquedas por minuto (la app espera) |
| `spotify` | Música infantil y radioteatro como álbumes (número de canciones, año, portada de 640 px) y audiolibros (autor, narrador, descripción) | Web API oficial; necesita `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` (sin ellas se omite) |
| `apple` | Álbumes de música infantil (canciones, con número de canciones, género y portada de 1000 px) y audiolibros de la tienda de Apple en `METADATA_COUNTRY` | iTunes Search API pública y oficial, sin clave; unas 20 búsquedas por minuto (la app espera) |
| `librivox` | Grabaciones gratuitas de dominio público | API oficial |
| `openlibrary` | Libros en general, sobre todo en inglés | API oficial |

Los puntos de búsqueda de Storytel y BookBeat son los que usan sus propias webs. Pueden cambiar sin aviso. Cuando una fuente falla, las demás siguen funcionando y las importaciones nunca se detienen. Al importar se hace una búsqueda por libro, más lo que un administrador busque a mano.

Cada fuente, incluidas las de arriba, es un archivo JSON que describe dónde buscar y dónde están los datos en la respuesta. Los archivos propios de la app están en [`app/metadata_sources/`](../app/metadata_sources).

### Muziekweb

Muziekweb, la biblioteca musical de los Países Bajos, tiene CD de canciones infantiles, cuentos y radioteatro con sus listas de pistas. Los álbumes se encuentran a través de sus datos abiertos (data.muziekweb.nl, licencia ODC-By: los datos proceden de Muziekweb); la lista de pistas se lee de la página del álbum. Se ofrece en *Buscar datos* (portada, año, duración) y en *Get track titles*, pero nunca rellena por sí sola los datos de un libro: un CD con el mismo título suele ser otra grabación. Se omiten las listas de pistas que solo repiten el título del álbum.

### Arreglar una fuente que ha cambiado

Cuando una web cambia sus respuestas y una fuente deja de encontrar cosas, no necesitas una nueva versión de la app: copia el archivo de la fuente de `app/metadata_sources/` a `DATA_DIR/sources/` (mismo nombre de archivo), arréglalo allí y reinicia. Un archivo en `DATA_DIR/sources/` siempre prevalece sobre el archivo de la app con el mismo nombre; si tiene un error, se usa el archivo propio de la app y el error queda registrado. Un pull request con el arreglo es bienvenido, así lo recibe todo el mundo.

### Añadir tus propias fuentes

Un catálogo de biblioteca o una tienda que solo existe en tu país se añade de la misma forma: descríbelo en un archivo JSON `DATA_DIR/sources/<name>.json` y añade `<name>` a `METADATA_SOURCES` (o actívalo en *Administración → Metadata sources*). Los archivos se leen al arrancar; un archivo con un error se omite y queda registrado. Ejemplo (un catálogo inventado):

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

- **`name`** se muestra en *Buscar datos*; **`interval`** es el número mínimo de segundos entre dos peticiones; **`language`** es el idioma de sus libros cuando un resultado no lo dice; **`gives_ages`** la convierte en una de las fuentes a las que *Complete missing details* pide edades; **`themes_from_text`** también saca temas de palabras del título y la descripción (si no, salen de los temas y etiquetas de la fuente); **`requires`** enumera ajustes (como `BOOKBEAT_MARKET`) sin los cuales la fuente se omite.
- **`hosts`**: los únicos hosts a los que puede conectarse la fuente: `site` (búsquedas, y los enlaces que ven los miembros), `api` (solo búsquedas) y `covers` (imágenes). Todo va por https.
- **`search`**: una petición, o una lista de peticiones cuyos resultados se juntan.
  - `url` y `params`. Los parámetros pueden usar `{title}`, `{author}`, `{simple_title}` (el título sin palabras de relleno), `{norm_title}` (en minúsculas, sin puntuación), `{author_slug}` (el primer autor tal como las webs escriben los nombres en las direcciones: `annie-m-g-schmidt`), `{country}` / `{COUNTRY}` (`METADATA_COUNTRY`) y `{setting:NAME}` (un ajuste de `.env`; los secretos se rechazan). Un parámetro que queda vacío se omite. La ruta de `url` puede usar los mismos valores salvo los ajustes, para webs que listan libros por autor (`https://shop.example.org/author/{author_slug}`); la petición se omite si alguno está vacío. Los valores nunca van en el nombre del host ni en la query de `url`: pon los valores de query en `params`.
  - `retry_params` se prueban cuando no se encuentra nada; las peticiones con `"fallback": true` solo después; `"if": "author"` omite una petición cuando no hay autor.
  - `type` es `html` o `json`. `items` divide la respuesta en resultados: una expresión regular (su primer grupo es un resultado) para HTML, una ruta como `results` para JSON; `limit` es cuántos resultados se usan. Con varios tipos de resultados en una respuesta, indica `results`: una lista de `{"items": …, "fields": …}`.
- **`fields`** (al principio del archivo): campos que comparten todas las peticiones de la fuente.
- **`details`** (opcional): para los `max` mejores resultados se lee la página de la `url` del resultado para obtener más campos. Con `"lazy": true` solo se lee para una coincidencia que está a punto de usarse (las etiquetas de Storytel funcionan así).
- **`tracks`** (opcional): cómo listar las pistas (episodios, capítulos, canciones) del elemento al que se asoció un libro, para *Get track titles* en la administración. Una lista de entradas; se usa la primera cuyo patrón `link` coincide con el enlace del libro y que devuelve pistas. Cada entrada tiene `link` (una expresión regular con un grupo llamado `id`), `url` y `params` (JSON; pueden usar `{id}`, `{country}` y `{COUNTRY}`), `items` (la ruta a la lista), `fields` (`title`, y opcionalmente `duration` en segundos, `date` y `number`), opcionalmente `next` (la ruta a la dirección de la página siguiente, en los propios hosts de la fuente) y `sort` (`date` o `number`). Los títulos se asocian a las pistas del libro por título y duración, nunca por orden:

  ```json
  "tracks": [{"link": "podcasts\\.example\\.org/show/(?P<id>\\d+)", "url": "https://api.example.org/shows/{id}/episodes",
              "items": "episodes", "next": "next", "sort": "date",
              "fields": {"title": "name", "duration": {"path": "length_ms", "divide": 1000}, "date": "published"}}]
  ```
- **Campos**: `id`, `title`, `author`, `narrator`, `description`, `series`, `series_part`, `publisher`, `isbn`, `language` (un código, un nombre de idioma o un código MARC), `year`, `cover_url`, `url`, `category`, `tracks`, `duration` (segundos), además de `age_groups` y `subjects` (listas: edades como `2-4`, y temas o etiquetas que se convierten en temas, una categoría y una edad). Un campo es
  - una expresión regular (HTML; el primer grupo, o la coincidencia completa),
  - una ruta (JSON): `name`, `authors[].name`, `people[role=author].name` (solo los elementos de la lista cuyo `role` es, o contiene, `author`),
  - `{"after_label": "Age"}` (HTML): las líneas de texto tras esa etiqueta en la página, hasta la siguiente de las `labels`; una lista de etiquetas las lee todas,
  - o una lista de estos: se usa el primero que encuentra algo.

  Un campo escrito como objeto también puede tener: `pattern` (quedarse solo con lo que coincide; su primer grupo si lo tiene), `before` (cortar en un carácter), `replace` (una lista de `[pattern, replacement]`), `format` (`"https://example.org{}"`, o `"{first_name} {last_name}"` para un objeto), `join` (`true` para `", "`, o un separador), `limit` (los primeros valores), `single` (solo cuando hay exactamente un valor), `largest` + `take` (el objeto con el mayor valor de una clave, y luego una de sus claves: la imagen más grande), `divide` (milisegundos a segundos) y `json` (el texto es una lista JSON).
- **`auth`** (opcional) para API que necesitan clave: `{"type": "client_credentials", "token_url": "https://…", "id_env": "EXAMPLE_ID", "secret_env": "EXAMPLE_SECRET"}`; la clave y el secret se leen de esos ajustes, nunca del archivo.

Los archivos de [`app/metadata_sources/`](../app/metadata_sources) muestran todas las opciones en uso, y en [`examples/sources/`](../examples/sources) hay archivos listos para algunos países. Las edades, los temas y la categoría se derivan igual para todas las fuentes. Lee las condiciones de una web antes de añadirla, y mantén un `interval` amable.

## Paquete de iconos de Yoto

Los iconos de pista de los ZIP de Yoto proceden de la biblioteca pública de iconos de Yoto (unos 500 iconos de píxeles de animales, vehículos, la luna…). El servidor no necesita una cuenta de Yoto: descargas el paquete una vez en cualquier ordenador y lo copias al directorio de datos.

```bash
# any Yoto API access token, e.g. from a Yoto MYO tool you already use; it is not stored
YOTO_TOKEN=… python tools/fetch_yoto_icons.py ./yoto-icons
scp -r yoto-icons server:/opt/story-shelf/data/      # → DATA_DIR/yoto-icons/index.json + *.png
```

Sin el paquete, cada pista recibe un número en píxeles. Los iconos son de Yoto; solo se usan dentro de los ZIP para tus propias tarjetas Yoto.

## Poner en mi Yoto

Con `YOTO_CLIENT_ID` configurado, los miembros pueden conectar su **propia** cuenta de Yoto (Ajustes → Yoto, o el botón de la página de un libro) y poner un libro en ella con un toque, sin extensión de navegador. **El servidor nunca descarga ni maneja el audio**, ni siquiera temporalmente:

- La primera vez, el miembro inicia sesión en Telegram **en su navegador, con su propia cuenta** (número de teléfono, código y su contraseña de verificación en dos pasos si la tiene). El navegador habla directamente con Telegram; la sesión se guarda solo en ese navegador (IndexedDB) y nunca llega al servidor. *Sign out of Telegram on this device* la cierra.
- Con **Poner en mi Yoto**, el navegador lee por partes el ZIP de Yoto del libro desde el canal (o la propia publicación si es un ZIP o un único archivo de audio) y sube cada pista directamente a Yoto. El miembro tiene que estar en el canal; si no lo está, la página lo indica. Las publicaciones RAR y 7z sin ZIP de Yoto no se pueden leer en el navegador.
- Los miembros también pueden elegir en su lugar un ZIP de Yoto o archivos de audio guardados en su dispositivo.

El cliente del navegador es [mtcute](https://github.com/mtcute/mtcute) (MIT), empaquetado en `app/static/vendor/` por `tools/tg-client/build.sh`; solo se carga cuando alguien pulsa el botón. Solo pide a Yoto las direcciones de subida de un solo uso, luego sube la portada y un icono por pista y crea la tarjeta *Make Your Own*. Los libros de más de 100 pistas se convierten en varias tarjetas. El miembro vincula la tarjeta a una tarjeta Yoto en blanco en la app de Yoto. El progreso aparece en la página del libro y el miembro recibe una notificación cuando termina.

La Content-Security-Policy de la página permite entonces al navegador conectarse a la dirección de subida de Yoto (`YOTO_UPLOAD_ORIGIN`, por defecto `https://yoto-media-api-prod-uploads.s3.eu-west-2.amazonaws.com`) y a los servidores web de Telegram (`wss://*.web.telegram.org`), además de WebAssembly (`'wasm-unsafe-eval'`, para el cifrado de Telegram), y nada más. Si Yoto la cambiara alguna vez, las subidas fallarían con "Yoto gave an unexpected upload address" en el registro; pon entonces la nueva dirección en `YOTO_UPLOAD_ORIGIN`.

1. Inicia sesión en [dashboard.yoto.dev](https://dashboard.yoto.dev) y crea una app (o usa la que ya tienes).
2. Añade `https://<your SITE_URL>/yoto/callback` como **Allowed Callback URL**.
3. Pon su client ID en `.env` como `YOTO_CLIENT_ID` y reinicia.

Los miembros inician sesión en la propia Yoto (OAuth con PKCE); la biblioteca nunca ve su contraseña de Yoto. Solo pide `user:content:manage offline_access`, guarda los tokens cifrados con una clave derivada de `SECRET_KEY` (cambiar `SECRET_KEY` obliga a todos a conectarse de nuevo) y los usa solo para las tarjetas de ese miembro; nunca llegan al navegador. *Disconnect Yoto* los borra. Cada miembro puede tener tres libros en camino a la vez; una subida que el navegador no termina se abandona tras 6 horas.

Iconos de pista: el icono que un editor o administrador eligió para esa pista (toca un icono en la lista de pistas de un libro; un colaborador puede hacerlo en los libros que añadió: un icono de la biblioteca de Yoto, o una imagen propia), si no, un icono adecuado de la biblioteca pública de Yoto cuando el paquete de iconos está instalado (no hace falta subirlo), si no, el icono que la web muestra para esa pista, y si no, un número en píxeles. Cada icono propio se sube una vez por miembro.

**Una tarjeta con varios libros (My cards).** Los miembros pueden poner varios libros en una tarjeta: una serie entera (*Make one Yoto card of this series* en la página de una serie), o unos cuantos cuentos cortos (*Add to a card with more books* en la página de un libro). Cada libro se convierte en un capítulo con sus pistas, así que el botón de saltar del reproductor pasa al libro siguiente. Un miembro también puede elegir algunas pistas de un libro (*Or choose tracks*), por ejemplo unas canciones de un álbum: cada pista elegida se convierte en un capítulo propio, y solo las pistas elegidas se ponen en el Yoto del miembro. La descripción de la tarjeta enumera sus libros y las pistas elegidas. Nada se sube dos veces (la página de la tarjeta pregunta al servidor justo antes de subir qué falta todavía, pista por pista). Yoto no dice cuánto tiempo guarda las subidas que no están en ninguna tarjeta, así que antes de poner una tarjeta en Yoto el servidor pregunta a Yoto, como mucho una vez al día por pista, si las pistas que usa siguen ahí; las que ya no están se suben antes otra vez: la tarjeta reutiliza las pistas que *Poner en mi Yoto* dejó en la cuenta del miembro. Un libro que todavía no está en el Yoto del miembro se pone allí primero cuando pone la tarjeta en Yoto, desde su navegador con su propia cuenta de Telegram (sin una tarjeta del propio libro); sin Telegram en el navegador, primero lo pone en Yoto desde la página del libro. Yoto permite 100 pistas por tarjeta. Cambiar la tarjeta (orden, libros, portada) y pulsar *Actualizar la tarjeta en mi Yoto* modifica la misma tarjeta. Al borrar una tarjeta se pregunta si borrarla también de la cuenta de Yoto del miembro (marcado por defecto); las pistas subidas se quedan en su cuenta, así que una tarjeta nueva puede volver a usarlas.

Cuando alguien cambia un icono de pista, las tarjetas que los miembros hicieron con *Poner en mi Yoto* se envían de nuevo a Yoto con los iconos nuevos, un minuto después del último cambio. Solo cambian los iconos; el audio se queda en Yoto. Esto también sobrescribe los cambios que un miembro hizo en esa tarjeta desde la app de Yoto (título, orden). Las tarjetas hechas con el ZIP de Yoto y la extensión MYO Magic no se pueden alcanzar: esos miembros vuelven a importar el ZIP (un administrador puede regenerarlo con *Volver a crear el ZIP de Yoto*).

## Directorio de datos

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

Propiedad de uid/gid `10001`, modo `700`.
