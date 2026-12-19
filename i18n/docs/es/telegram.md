# Configurar Telegram

Story Shelf lee uno o varios canales de Telegram a través de un **bot**. El bot solo publica allí un tipo de mensaje: un **ZIP de Yoto** para cada audiolibro, como respuesta a la publicación original (ver [ZIP de Yoto](#yoto-zips)). Nunca edita ni borra publicaciones de otras personas. Necesitas cuatro valores: `TG_API_ID`, `TG_API_HASH`, `TG_BOT_TOKEN` y `TG_CHANNEL`.

> ¿Por qué claves de API *y* un bot? La Bot API normal no puede descargar archivos de más de 20 MB. Story Shelf usa el protocolo MTProto de Telegram (con Telethon) con inicio de sesión de bot, que admite archivos de hasta 2 GB. MTProto necesita un id/hash de app, pero quien inicia sesión es el bot, no tu cuenta personal.

## 1. Id y hash de la API

1. Ve a <https://my.telegram.org> e inicia sesión con tu número de teléfono.
2. Abre **API development tools** y crea una app (cualquier nombre, p. ej. "Story Shelf"; plataforma "Other").
3. Copia **App api_id** → `TG_API_ID` y **App api_hash** → `TG_API_HASH`.

Trata el hash como una contraseña. Está ligado a tu cuenta de Telegram.

## 2. Crea el bot

1. Abre **@BotFather** en Telegram y envía `/newbot`.
2. Elige un nombre y un nombre de usuario (debe terminar en `bot`).
3. Copia el token → `TG_BOT_TOKEN`.
4. Refuerzo recomendado, también en @BotFather:
   - `/setjoingroups` → **Disable**, para que nadie pueda añadir tu bot a otros grupos
   - `/setprivacy` → **Enable**

## 3. Crea el canal

1. Nuevo canal → elige un nombre → **Privado**.
2. Ajustes del canal:
   - **Firmar mensajes: desactivado.** Así tu nombre no aparece bajo las publicaciones.
   - **Restringir el guardado de contenido: desactivado.** Si no, los miembros no pueden descargar.
   - Crea un **enlace de invitación** (Enlaces de invitación → Crear). Puedes crear uno que requiera aprobación de un administrador ("Request admin approval") para tener más control. Ponlo en `TG_CHANNEL_INVITE`.
3. **Añade el bot como administrador**: Canal → Administradores → Añadir administrador → busca tu bot. Dale solo estos permisos y desactiva todos los demás:
   - **Publicar mensajes**, para los ZIP de Yoto. Sin él todo sigue funcionando, pero no se generan ZIP de Yoto (el libro muestra el error en *Administración → Libros*).
   - **Invitar usuarios mediante enlace**, para que los miembros entren por sí mismos (ver *Los miembros y el canal* más abajo).
   - **Expulsar usuarios**, para que alguien a quien eliminas o bloqueas en la biblioteca también salga del canal.

   Deja *Editar mensajes de otros* y *Eliminar mensajes de otros* **desactivados**: el bot puede seguir quitando sus propias publicaciones, y nada más. Un bot solo recibe las publicaciones del canal si es administrador. *Administración → Canal* avisa cuando falta un permiso.

### Los miembros y el canal

Un miembro que conecta Telegram (*Ajustes → Notifications → Connect Telegram*, un toque en un enlace que abre el bot) es conocido por el bot a través de su cuenta de Telegram. Nadie tiene que escribir un nombre de usuario de Telegram.

- El bot le envía entonces un **enlace de invitación personal** para cada canal de la biblioteca. El enlace pide unirse, y el bot **le deja entrar al instante** porque conoce la cuenta. Una solicitud de cualquier otra persona espera a que la apruebes, como antes.
- Cuando **bloqueas**, **eliminas** o **rechazas** a alguien en *Administración → Miembros*, o esa persona elimina su propia cuenta, el bot la saca de cada canal de la biblioteca y anula sus enlaces de invitación personales. Queda expulsada allí, así que un enlace antiguo no la devuelve; desbloquearla o aprobarla de nuevo lo levanta y le envía una invitación nueva.
- Un miembro que se une sin el bot (con el enlace general `TG_CHANNEL_INVITE`) también está bien, pero la biblioteca no sabe qué cuenta de Telegram es la suya: la página del miembro lo indica, y tú lo sacas del canal manualmente. Pide a esos miembros que conecten Telegram en *Ajustes*; cuando todos lo hayan hecho, puedes revocar el enlace general en Telegram.

## 4. Busca el id del canal

Lo más fácil: reenvía cualquier publicación del canal a **@userinfobot** o **@RawDataBot**. Te mostrará un id como `-1001234567890`. Ponlo en `TG_CHANNEL`.

Para un canal público puedes usar `@channelname` en su lugar.

### Más de un canal

Indica varios canales separados por comas. Da los enlaces de invitación en el mismo orden (deja un hueco vacío para un canal sin enlace):

```
TG_CHANNEL=-1001234567890,-1009876543210,@publicchannel
TG_CHANNEL_INVITE=https://t.me/+AbCd,,https://t.me/publicchannel
```

- Haz los pasos 2–3 en **cada** canal: el bot tiene que ser administrador de todos. Un canal que el bot no puede abrir se omite y aparece en *Administración → Canal*; los demás siguen funcionando.
- Todos los canales llenan una sola biblioteca. El mismo archivo publicado en dos canales se importa una vez (la segunda publicación es un *duplicado omitido*).
- El ZIP de Yoto se publica en el canal del que vino el libro, y *Abrir en Telegram* enlaza allí. Los miembros tienen que unirse a ese canal para abrir la publicación; *Ajustes* muestra todos los enlaces de invitación.
- El primer canal es el principal: los libros importados antes de la versión 1.4 le pertenecen, así que mantén tu canal actual en primer lugar.

### Copiar libros de un canal de solo lectura

Si ya guardas audiolibros en un canal propio y quieres que el bot no lo toque, ponlo en `TG_SOURCE_CHANNEL` (separados por comas si son varios):

```
TG_CHANNEL=-1001234567890          # the library channel (members join this one)
TG_SOURCE_CHANNEL=-1005555555555   # your own channel: read only
```

- El bot **nunca publica, edita ni borra nada** en un canal de origen. Copia cada publicación de libro de allí (el archivo, su texto y su foto de portada) al primer `TG_CHANNEL` como publicación normal, sin la cabecera *Reenviado de*, así que los miembros nunca ven el canal de origen. La copia se importa como cualquier otra publicación y recibe allí su ZIP de Yoto.
- Al arrancar, el bot copia todos los libros que ya están en el canal de origen (los más antiguos primero, cada uno una vez, con unos segundos entre ellos para respetar los límites de Telegram), y después copia las publicaciones nuevas a medida que llegan. Editar un texto en el canal de origen actualiza la copia. Borrar una publicación en el canal de origen **no** elimina la copia.
- Solo se copian archivos de audiolibros y libros (con la foto de portada que les corresponde), no mensajes de chat ni otras fotos. Los archivos se reenvían por referencia, así que no se descarga nada para la copia y no hay límite de tamaño.
- Usa solo canales cuyos archivos puedas compartir con tus miembros: todo lo que haya en un canal de origen acaba en el canal de la biblioteca.
- Añade el bot al canal de origen como administrador (un bot solo ve las publicaciones del canal siendo administrador). Allí **no necesita ningún permiso**: desactívalos todos.

### Copia única de un canal al que no puedes añadir el bot

Si solo eres miembro de un canal (así que el bot no puede unirse), `tools/copy_channel.py` copia una vez sus publicaciones de libros a tu canal de la biblioteca con **tu propia cuenta**, en tu propio ordenador:

```
python tools/copy_channel.py --from @somechannel --to -1001234567890 --dry-run   # list first
python tools/copy_channel.py --from @somechannel --to -1001234567890
```

Te pide `TG_API_ID`/`TG_API_HASH` (o los lee del entorno), tu número de teléfono y el código de acceso. La sesión solo se guarda en memoria y se cierra cuando termina el script; no se guarda nada en el servidor. Si lo vuelves a ejecutar, solo copia las publicaciones nuevas. Copia solo material que puedas compartir con tus miembros.

## 5. Notificaciones (opcional)

Para recibir un mensaje con las nuevas solicitudes de acceso y los comentarios:
1. Envía cualquier mensaje a **@userinfobot** para ver tu propio id de usuario → `TG_ADMIN_CHAT`.
2. Abre *tu* bot y pulsa **Start** una vez; si no, el bot no tiene permiso para escribirte.
3. Pruébalo en **Administración → Canal → Enviar notificación de prueba**.

### Notificaciones para miembros

Los miembros pueden conectar Telegram en *Ajustes → Notifications*: reciben un enlace de un solo uso a tu bot, pulsan **Start**, y desde entonces el bot les envía sus notificaciones (libros nuevos de series y autores que siguen, novedades sobre sus solicitudes, un libro que ya está en su Yoto). `/stop` en el bot lo desactiva. El bot solo responde a `/start` y `/stop`; no lee ningún otro mensaje privado.

## 6. Reinicia y comprueba

Reinicia el contenedor. **Administración → Canal** debería mostrar *Conectado*, y se importan todos los archivos que ya hay en el canal. Un canal grande puede tardar un rato: cada archivo se descarga una vez para leer sus pistas y crear un avance, y luego se borra.

La sesión de Telegram se guarda en `data/telegram.session`. Mantenla en privado, porque funciona como el inicio de sesión del bot.

---

## Publicar libros

Sube el archivo al canal, o usa **Administración → Upload a book** en el sitio: el bot lo publica por ti (ver la [guía de administración](admin-guide.md#upload-a-book)).

| Qué | Resultado |
|---|---|
| ZIP / 7Z / RAR con pistas MP3/M4A/… | Lista de pistas a partir de los archivos (orden natural), portada de la imagen incrustada o de una imagen del archivo |
| Un MP3 / M4B / M4A | Capítulos del archivo (si los tiene), portada incrustada |
| ZIP con pistas **y** un PDF/EPUB | Tipo *Audio + libro* |
| Solo PDF / EPUB | Tipo *Libro* |

**Portada**: publica una foto justo *antes* del archivo, en el mismo álbum, o como *respuesta* al archivo. Si no hay, la app usa la portada de una coincidencia segura en una de las [fuentes de metadatos](configuration.md#metadata-sources), y si no, la portada incrustada o una imagen del archivo.

**Título y autor** salen del nombre de archivo `Author - Title.zip` y de las etiquetas de audio. Narrador, descripción, serie, editorial, ISBN y categoría se completan con las fuentes de metadatos cuando la coincidencia es segura (ver [configuración](configuration.md#metadata-sources)). Puedes sobrescribir lo que quieras con un texto:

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

Las claves en otros idiomas funcionan cuando ese idioma tiene una [lista de palabras](translating.md#word-lists) (sus `caption_keys`). `Themes: dinosaurs, space` fija los temas; las palabras de tema de las listas de palabras también se reconocen. Los hashtags son un atajo: `#en #fr` para el idioma, `#3-5` para la edad, `#bedtime #animals …` para la categoría y los temas, `#podcast` para el tipo. Cualquier otro texto se convierte en la descripción.

Sin texto, la edad sale de la fuente de metadatos (las etiquetas "de 3 a 6 años" de Storytel) o de la descripción ("a partir de 4 años", "de 6 a 8 años"), la serie de la fuente o del título ("Moon Fox 3 - …", "… (Harbour Tales #2)", o una serie que ya está en la biblioteca), y los temas de las etiquetas de la fuente y del título.

**Publicar el mismo libro dos veces** no pasa nada: las copias exactas se omiten automáticamente (ver la [guía de administración](admin-guide.md#duplicates)).

**Editar el texto después** actualiza la biblioteca automáticamente. **Borrar la publicación** oculta el libro (y *Administración → Mantenimiento* puede limpiarlos).

Categorías: adventure, animals, bedtime, biography, childrens, christian, classics, comics, fairy-tales, fantasy, fiction, history, holidays, humor, learning, music, mystery, mythology, nonfiction, picture-books, poetry, science, science-fiction, sports, travel, young-adult, other.

## ZIP de Yoto

Para las familias con reproductores Yoto, cada audiolibro se ofrece también como **ZIP de Yoto**: un archivo que la extensión gratuita para navegador [Yoto MYO Magic](https://chromewebstore.google.com/detail/yoto-myo-magic/iehnjhgdgfepcjlbfkpngibijmffcmpp) importa de una vez (en my.yotoplay.com: *Make Your Own → Import Playlist*). Después de procesar una publicación, el bot responde a ella con ese ZIP. En la página del libro, los miembros ven entonces **Descargar para Yoto**, y el archivo original sigue disponible al lado.

Qué contiene el ZIP:

```
Book title/
├── cover.jpg            the book's cover, large enough for the extension to use it as card art
├── 01 - Track title.mp3 the tracks in order (formats Yoto can't play are converted to MP3)
├── 02 - …
└── icons/01.png …       a 16×16 icon per track
```

- **Iconos**: una pista cuyo título nombra claramente algo (un dragón, la luna, un tren…, en inglés o en el idioma del libro si tiene una [lista de palabras](translating.md#word-lists)) recibe el icono correspondiente de la biblioteca pública de iconos de Yoto; las demás pistas reciben un número en píxeles. La biblioteca de iconos es un paquete opcional en `DATA_DIR/yoto-icons` (ver [configuración](configuration.md#yoto-icon-pack)); sin él, todas las pistas reciben números.
- **Un archivo largo** (un M4B, por ejemplo) se corta por sus capítulos, o en partes de una hora aproximadamente si no tiene.
- **Más de 100 pistas** (el límite de una tarjeta Yoto) o más grande que `YOTO_MAX_ZIP_MB`: el libro se reparte en varios ZIP, *parte 1 de 2*, etc.
- **¿Ya es un buen ZIP de Yoto?** Si el ZIP subido ya tiene un icono numerado para cada pista y una portada, no se vuelve a empaquetar: *Descargar para Yoto* apunta a la publicación original.
- Si cambia el audio (un archivo nuevo en la publicación), se crea un ZIP nuevo y se borra el antiguo. *Administración → Libros → Volver a crear el ZIP de Yoto* lo hace a mano, también para muchos libros a la vez; el resumen indica qué libros aún no tienen uno.
- Las publicaciones del propio bot nunca se importan como libros.
