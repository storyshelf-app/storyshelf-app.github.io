# Seguridad

Story Shelf está hecho para ser seguro por defecto para un grupo pequeño y privado. Esta página explica qué se protege y cómo. También da consejos prácticos para **la persona que aloja el sitio**, que es quien carga con la mayor parte del riesgo.

- [Qué hace la app para protegerte](#what-the-app-does-to-protect-you)
- [Modelo de amenazas](#threat-model)
- [Consejos para quien aloja el sitio](#advice-for-the-person-hosting-the-site)
- [Lista de comprobación de seguridad](#hardening-checklist)
- [Informar de un problema](#reporting-a-problem)

---

## Qué hace la app para protegerte

### Cuentas y sesiones
- **Solo con invitación.** Nadie entra sin que un administrador apruebe la solicitud. No hay ningún contenido público; todas las páginas salvo iniciar sesión/solicitar acceso requieren una cuenta, incluidas las portadas y los avances.
- Las **contraseñas** se guardan con hash **scrypt** (N=2¹⁵, r=8, p=1, sal aleatoria). La longitud mínima es de 10 caracteres (12 para el primer administrador), y se rechazan las contraseñas fáciles de adivinar.
- **Protección contra fuerza bruta**: 20 intentos por IP cada 15 minutos, y una cuenta se bloquea 15 minutos tras 8 contraseñas erróneas. Las direcciones de correo conocidas y desconocidas tardan lo mismo y reciben la misma respuesta, así que un atacante no puede averiguar qué cuentas existen. Solicitar acceso no revela si una dirección ya está registrada.
- Las **sesiones** están firmadas, son `HttpOnly`, `Secure` (con HTTPS) y `SameSite=Lax`. La sesión se regenera al iniciar sesión (sin fijación de sesión). Sin "Mantener la sesión iniciada" caduca a las 12 horas.
- **Revocar sesiones**: cambiar o restablecer la contraseña, bloquear o "Cerrar sesión en todas partes" invalida al instante todas las sesiones de ese miembro.
- **CSRF**: toda petición que cambia algo necesita un token por sesión.
- Las **páginas de administración** requieren una cuenta de administrador. Pon un inicio de sesión adicional con 2FA delante de `/admin` en tu proxy inverso (ver abajo); el script de Traefik le da a `/admin` su propio router para ello. Los administradores no pueden bloquearse, degradarse ni eliminarse a sí mismos, y el último administrador no puede eliminar su cuenta.
- **Registro de actividad** de cada acción administrativa.

### Refuerzo web
- **Content-Security-Policy** estricta: solo los scripts, estilos, imágenes y medios propios del sitio. Sin scripts en línea, sin recursos de terceros, sin CDN y sin fuentes externas, así que sin rastreo. `frame-ancestors 'none'` bloquea el clickjacking.
- `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` (Telegram y otros sitios nunca ven de qué página venía un enlace), una `Permissions-Policy` restrictiva, `Cross-Origin-Opener/Resource-Policy`, HSTS con HTTPS.
- **Sin indexar**: `X-Robots-Tag: noindex, nofollow, noarchive` en cada respuesta, `robots.txt` lo prohíbe todo, y `<meta name="robots">`. El sitio no aparece en buscadores.
- Las páginas HTML se envían con `Cache-Control: no-store`, para que los ordenadores compartidos no guarden páginas de miembros en su caché.
- Toda la salida se escapa con el autoescapado de Jinja. Todo el SQL está parametrizado; los nombres de columna dinámicos se comprueban contra el esquema.
- Protección contra redirecciones abiertas en los enlaces `next=`; no se exponen endpoints de documentación de la API.

### Archivos del canal (entrada no confiable)
Todo lo que se publica en el canal se trata como hostil:
- Límite de tamaño antes de descargar (`MAX_FILE_MB`).
- Archivos comprimidos: el tamaño total descomprimido y el número de archivos se comprueban **antes** de extraer (protección contra bombas zip). Las entradas que saldrían de la carpeta de trabajo (`../`, rutas absolutas) se omiten, los enlaces simbólicos se eliminan, y una cabecera ZIP engañosa aborta la extracción.
- Las imágenes se decodifican con un límite de píxeles (protección contra bombas de descompresión) y se **recodifican** a un JPEG nuevo. Los metadatos y cualquier cosa oculta en el original desaparecen.
- ffmpeg recodifica los avances sin metadatos. Los subprocesos tienen tiempo límite.
- Las carpetas de trabajo se borran después de cada archivo. Los audiolibros en sí **nunca se guardan** en el servidor, solo metadatos, una portada y un avance de 30 segundos. Los ZIP de Yoto se generan en la carpeta de trabajo, se suben al canal y luego se borran (solo las importaciones locales de *prueba* conservan los suyos, en `yoto-local/`, hasta que elimines el libro).
- El bot solo necesita el permiso *Post messages*: puede publicar y eliminar **sus propios** mensajes (los ZIP de Yoto y los libros subidos en el sitio), nunca los de otros. Sus ZIP de Yoto se reconocen y nunca se procesan como libros.
- ***Upload a book*** (solo administradores, con comprobación CSRF): solo archivos de audio, de libro y comprimidos, nombres sin rutas ni caracteres inseguros, tamaño total dentro de `MAX_FILE_MB`, cada trozo de 16 MB como máximo y añadido solo en la posición exacta que el servidor espera. Los trozos van a `DATA_DIR/uploads/<random id>/` y se borran en cuanto el bot publica el archivo (las subidas sin terminar, a las 24 horas). El archivo publicado pasa después por las mismas comprobaciones que cualquier publicación del canal.

### Descargar desde el sitio
- Desactivado en todas las cuentas hasta que un administrador lo activa por cuenta (Administración → Miembros). Sin eso, `/book/<id>/download` responde 403.
- El archivo se lee del canal con la sesión de Telegram de la app y se envía al navegador a medida que llega; no se escribe nada en disco. Solo se pueden obtener publicaciones del propio libro (la publicación original y sus ZIP de Yoto), nunca un mensaje cualquiera.
- Cada descarga queda registrada (registro de actividad, `book.download`); los miembros pueden hacer 25 al día.

### Importar desde un enlace
- Solo administradores (con comprobación CSRF). Los inicios de sesión de las tiendas se cifran con una clave derivada de `SECRET_KEY` (Fernet) y nunca se envían a una página; para una descarga, solo el inicio de sesión de esa tienda se escribe en un archivo de configuración dentro de una carpeta de trabajo privada (`0700`/`0600`) que se borra después. La salida del programa se registra con los datos de inicio de sesión ocultos.
- Con Storytel, la app también inicia sesión con esos datos, solo para poner el libro importado en la estantería y quitarlo después (`app/store_shelf.py`); no se lee ni se cambia nada más.
- audiobook-dl se ejecuta como el usuario de la app en su propio entorno de Python, con un entorno mínimo y un tiempo límite. Sus archivos pasan por la misma importación del canal que cualquier publicación y se borran una vez publicados.

### Peticiones salientes
- La app solo contacta con Telegram y con las fuentes de metadatos que actives (Storytel, BookBeat, Spotify, Apple, Muziekweb, LibriVox, Open Library; ver `METADATA_SOURCES`). Las búsquedas envían **solo el título y el autor** de un libro, nunca nada sobre los miembros, y tienen límite por fuente. Los resultados se tratan como no confiables: se elimina el HTML, solo se conservan enlaces a las webs de las propias fuentes, y las portadas solo se descargan de sus servidores de imágenes conocidos.
- Al obtener cualquier imagen (URL de portada, portada de metadatos) se rechazan direcciones privadas, de loopback, link-local y reservadas, también tras redirecciones (protección contra SSRF), se limita el tamaño y se recodifica el resultado. Las vistas previas de portadas en la administración las obtiene y recodifica el servidor, así que el navegador nunca carga imágenes externas y la CSP estricta se mantiene.
- Las notificaciones al administrador nunca contienen direcciones de correo ni contraseñas.
- **Poner en mi Yoto** (solo con `YOTO_CLIENT_ID`): los miembros inician sesión en la propia Yoto (código de autorización OAuth con PKCE y comprobación de `state`); la app nunca ve contraseñas de Yoto. Los tokens se guardan **cifrados** (Fernet, clave derivada de `SECRET_KEY`), se renuevan con un bloqueo (los tokens de renovación de Yoto son de un solo uso) y se borran con *Disconnect Yoto*, al eliminar la cuenta o cuando Yoto los rechaza. El servidor solo llama a `login.yotoplay.com` y `api.yotoplay.com` y **nunca descarga ni maneja audio**: el navegador del miembro lee el ZIP de Yoto de su propio dispositivo y sube las pistas directamente a la dirección de un solo uso que da Yoto. El servidor solo transmite direcciones del servidor de subida de Yoto (`YOTO_UPLOAD_ORIGIN`), que también es la única dirección externa a la que la CSP deja conectarse a la página. Los tokens nunca llegan al navegador. Solo crea tarjetas en la cuenta del propio miembro.
- Los **iconos de pista** que suben los miembros se decodifican con Pillow (máx. 5 MB, límite contra bombas de descompresión), se recodifican a un PNG de 16x16 y se guardan con un nombre hash; los bytes subidos nunca se conservan ni se sirven. Cada cambio queda en el registro de actividad.
- **Telegram en el navegador del miembro** (para *Poner en mi Yoto*): los miembros inician sesión en Telegram con su propia cuenta, en su propio navegador, directamente con los servidores de Telegram. El código de acceso, la contraseña y la sesión nunca llegan al servidor de la biblioteca; la sesión se guarda en el IndexedDB de ese navegador y solo se usa para leer las publicaciones de los libros que el miembro pone en Yoto. El id de la app (`TG_WEB_API_ID`/`TG_WEB_API_HASH`) es visible para los miembros con sesión iniciada, como en cualquier cliente web de Telegram; no da acceso al bot ni a ninguna cuenta. Como un script del sitio puede usar esa sesión, la CSP estricta (`script-src 'self'`, sin scripts en línea) importa todavía más aquí; `'wasm-unsafe-eval'` solo permite WebAssembly, no el `eval` de JavaScript.
- **Telegram para miembros**: el bot vincula un chat privado a una cuenta solo con un código de un solo uso (válido 15 minutos, comparado en tiempo constante) de la página de ajustes de ese miembro. Solo responde a `/start` y `/stop`.

### Contenedor
- Se ejecuta como usuario sin privilegios (uid 10001), con **sistema de archivos raíz de solo lectura**, **todas las capacidades de Linux eliminadas**, `no-new-privileges`, límites de memoria y procesos, y `tini` como init.
- Sin socket de Docker y sin rutas del host aparte de su propia carpeta de datos.
- El puerto nunca se publica en internet: Compose lo enlaza a `127.0.0.1`, el script de Traefik solo usa la red interna de Docker.
- `X-Forwarded-For` solo se acepta desde la red del proxy inverso (`FORWARDED_ALLOW_IPS`), así que los límites no se pueden saltar falsificando cabeceras.

### Privacidad (RGPD)
- Minimización de datos: nombre, correo, nombre de usuario de Telegram opcional, nombres/apodos de los niños, favoritos, descargas, reseñas, comentarios. Sin rastreo, sin analítica, sin peticiones a terceros desde el navegador.
- Los miembros pueden **descargar todos sus datos** (JSON) y **eliminar su cuenta** por sí mismos.

---

## Modelo de amenazas

| Amenaza | Mitigación |
|---|---|
| Alguien de fuera adivina contraseñas | Límites, bloqueo de cuenta, hash robusto, solo con invitación, bloqueo opcional de IP en el proxy (CrowdSec, fail2ban) |
| Cookie de sesión robada | Cookies HttpOnly/Secure, solo HTTPS, "Cerrar sesión en todas partes", sesiones cortas sin "Mantener la sesión iniciada" |
| Miembro malintencionado (XSS vía una reseña, etc.) | Autoescapado + CSP estricta sin scripts en línea |
| Cuenta de administrador comprometida | Inicio de sesión adicional con 2FA delante de `/admin` en el proxy; registro de actividad; pocos administradores |
| Archivo malicioso publicado en el canal | Límites, extracción segura, recodificación, contenedor sin privilegios y de solo lectura |
| Toma del servidor a través de la app | Sin root, sin capacidades, sistema de archivos de solo lectura, sin socket de Docker, red aislada |
| Fuga de datos por las copias | Las copias solo contienen hashes; guárdalas cifradas y fuera del servidor |
| Buscadores / vistas previas de enlaces que exponen el sitio | noindex en todas partes, `no-referrer`, cada página exige iniciar sesión |
| Que se vea la IP de tu casa | Usa un proxy/CDN y no publiques la IP del servidor |

Fuera de alcance: proteger el propio canal de Telegram (se aplica la seguridad de Telegram) y los administradores malintencionados.

---

## Consejos para quien aloja el sitio

Tú gestionas el servidor, eres dueño del dominio, administras el canal y tienes los datos de todos. Eso te convierte en la persona más expuesta, legal y técnicamente. Tómate en serio estos puntos.

### 1. Contenido y derechos de autor: tú eres responsable
- **Comparte solo audio que puedas compartir**: tus propias grabaciones, obras de dominio público o material cuya licencia permita compartirlo en tu grupo. Los audiolibros comerciales y el audio de reproductores infantiles suelen estar protegidos por derechos de autor. Comprar una copia rara vez te da derecho a compartirla con otras familias, ni siquiera en privado.
- Compartir material protegido puede acarrear solicitudes de retirada, perder tu cuenta o canal de Telegram, reclamaciones de los titulares de derechos y, en algunos países, multas o responsabilidad penal. "Era un grupo cerrado" por lo general **no** es una defensa legal.
- El sitio no aloja los archivos, pero gestionar el catálogo, el bot y el canal te convierte igualmente en quien facilita el intercambio.
- Retira contenido rápidamente cuando te lo pidan, y conserva el *Registro de actividad* para poder demostrar lo que hiciste.
- Si tienes dudas, consulta con un abogado de tu país antes de invitar a nadie.

### 2. Mantén tu identidad separada
- Plantéate usar una **cuenta de Telegram aparte** (con su propio número de teléfono) como propietaria del canal y para crear las claves de API, en lugar de tu cuenta personal.
- En el canal, deja **"Sign messages" desactivado**. Usa un nombre y una descripción de canal neutros, sin tu nombre.
- Usa un dominio/subdominio que no contenga tu nombre. Activa la **privacidad WHOIS** en tu registrador.
- No uses tu correo personal para la cuenta de administrador si quieres mantener la separación.

### 3. Protege tu red y tu servidor
- **Nunca expongas directamente el puerto de la app.** Solo tu proxy inverso HTTPS debe ser accesible.
- Pon un proxy/CDN delante (por ejemplo Cloudflare con el proxy activado). Así los visitantes y cualquiera que consulte el dominio ven la IP del CDN, no la de tu casa. Tampoco publiques la IP del servidor en otro sitio: nada de registros DNS sin proxy para el mismo host ni enlaces directos.
- En un servidor doméstico, ejecuta el sitio en una máquina/VM que no tenga tus archivos personales. Lo ideal es ponerla en un segmento de red aparte (VLAN/DMZ).
- Mantén el sistema operativo, Docker y la imagen **actualizados** (reconstruye cada mes; Dependabot ayuda). Activa las actualizaciones de seguridad automáticas en el host.
- En el proxy: bloquea IP abusivas (por ejemplo con **CrowdSec** o **fail2ban**) y pon un **inicio de sesión con 2FA** delante de `/admin` (por ejemplo Authelia o Authentik como forward-auth).
- Dale al bot solo **Post messages** en el canal (para los ZIP de Yoto) y desactiva "join groups" en @BotFather.

### 4. Protege los datos que tienes de otras personas
- Según el RGPD eres el **responsable del tratamiento** de los datos de tus miembros. Recoge lo mínimo posible (la app ya lo hace), di a los miembros qué guardas (la página de Ajustes lo hace) y elimina cuentas cuando te lo pidan.
- **Cifra las copias de seguridad** y guárdalas fuera del servidor. Una copia robada revela nombres, correos y lo que escuchaban las familias.
- Limita el número de administradores. Todos los que tienen permisos de administración ven correos e historial de descargas.
- No compartas capturas de pantalla de la administración.

### 5. Secretos
- `.env` tiene `chmod 600`, nunca se sube al repositorio y nunca se pega en chats ni issues.
- Si se filtra un secreto:
  - `SECRET_KEY`: cámbialo. Se cierra la sesión de todo el mundo.
  - `TG_BOT_TOKEN`: en @BotFather usa `/revoke` y después actualiza `.env`.
  - `TG_API_HASH`: en my.telegram.org, y después actualiza `.env`.
  - En todos los casos, revisa también el *Registro de actividad*.
- Elimina `SETUP_TOKEN` después de crear el primer administrador.
- Usa un gestor de contraseñas y una contraseña única para la cuenta de administrador; activa 2FA en el acceso del proxy, GitHub, tu registrador, tu proveedor de DNS/CDN y Telegram (verificación en dos pasos).

### 6. Ten un plan de salida
Sabe cómo retirarlo todo rápidamente:
1. Para el contenedor: `docker rm -f story-shelf`.
2. Elimina el canal o revoca el enlace de invitación en Telegram.
3. Elimina el registro DNS.
4. Borra `data/` y las copias de seguridad si hace falta.

---

## Lista de comprobación de seguridad

- [ ] Solo HTTPS; HTTP redirige; el puerto de la app no es accesible desde fuera
- [ ] El proxy/CDN oculta la IP de origen; privacidad WHOIS activada
- [ ] `/admin` detrás de un inicio de sesión adicional con 2FA en el proxy
- [ ] CrowdSec o fail2ban activo en el proxy
- [ ] `SECRET_KEY` aleatorio y privado; `SETUP_TOKEN` eliminado
- [ ] `.env` y `data/` tienen modo 600/700 y pertenecen a uid 10001
- [ ] Identidad de Telegram separada para el canal; "Sign messages" desactivado; bot solo con *Post messages*; `/setjoingroups` desactivado
- [ ] Copias de seguridad cifradas, fuera del servidor y probadas
- [ ] Reconstrucción/actualizaciones mensuales; PR de Dependabot revisadas
- [ ] Solo contenido que puedes compartir

## Informar de un problema

¿Has encontrado un problema de seguridad? No abras un issue público. Contacta directamente con quien es dueño del repositorio. Consulta [SECURITY.md](../SECURITY.md).
