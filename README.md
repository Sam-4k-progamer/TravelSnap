# TravelSnap

Estamos construyendo TravelSnap como una red social sencilla para viajeros. La idea es compartir fotos de lugares visitados, contar algo de cada destino y descubrir viajes a partir de lo que publican otras personas.

## Cómo empezó el proyecto

La primera versión la organizamos en siete épicas y quince historias de usuario. Empezamos por el acceso, los perfiles, las publicaciones y el feed. Después hicimos la portada con fotos cambiantes y conectamos la interfaz con una API y una base de datos local. En esta etapa ampliamos las historias y el plan de trabajo.

## Equipo del proyecto

Somos **Samuel Arias, Santiago Mejía, Juan Sebastián Molina y Andrés Velásquez**. Nos organizamos alrededor de las historias y tareas del backlog para avanzar en conjunto.

## Avances que llevamos

- La portada presenta destinos con un carrusel automático de fotografías.
- El registro, el inicio de sesión y el cierre de sesión usan la API del servidor.
- Las cuentas se guardan en SQLite y las contraseñas se almacenan con PBKDF2-HMAC-SHA256.
- El feed muestra publicaciones con foto, autor y datos del destino.
- Se pueden crear publicaciones con una URL HTTPS o subir una imagen PNG, JPG o WebP de hasta 5 MB; la foto se muestra completa sin recorte.
- El feed indica cuántos comentarios tiene cada publicación y actualiza el contador al agregar uno. Las notificaciones muestran el avatar del viajero sin deformarlo.
- Quien publicó una historia puede editar su foto, título, descripción y destino; el servidor valida la sesión y comprueba que sea la publicación propia.
- Ahora también se pueden leer y publicar comentarios. El servidor valida el texto y lo relaciona con la cuenta y la publicación.
- En la HU06 implementamos una vista previa para la URL HTTPS: mostramos si la imagen carga, avisamos cuando falla y permitimos revisar la publicación antes de confirmarla.
- En **Mi perfil** se pueden editar nombre visible, biografía y foto. Los perfiles públicos muestran esos datos y las publicaciones recientes.
- El perfil ahora presenta el total de publicaciones, seguidores y cuentas seguidas. Cada persona puede editar una descripción de hasta 500 caracteres, que también aparece en su perfil público.
- **Compartir** copia el enlace o envía una publicación dentro de TravelSnap a cuentas seguidas; el envío queda visible en la conversación de **Chats** y también en notificaciones.
- La sección **Chats** permite conversar en privado con otros viajeros, consultar mensajes recibidos y abrir desde el chat las publicaciones que nos comparten.
- En los perfiles públicos se puede seguir/dejar de seguir a la persona o abrir un mensaje privado.
- Los contadores de seguidores y seguidos se pueden abrir para consultar las cuentas de cada lista y entrar a sus perfiles.
- La foto de perfil también aparece en el panel lateral de bienvenida. El selector de apariencia permite usar tema claro u oscuro y recuerda la preferencia en ese navegador.
- Los nombres de **Viajeros para seguir** abren el perfil público de cada persona.
- Desde **Buscar** se puede explorar por tendencias de destinos, usuarios, fotos y videos. Los videos aparecen como una categoría informativa porque aún no se pueden publicar en TravelSnap.
- En la HU15 se pueden buscar por ciudad, país, título o descripción desde la API, sin distinguir mayúsculas ni tildes. También hay opción para limpiar la búsqueda y un mensaje cuando no hay resultados.
- La HU20 agrega una bandeja interna para avisos de seguidores, likes y comentarios en publicaciones propias. El contador se actualiza periódicamente mientras la sesión está activa; no envía correos ni notificaciones push del navegador.
- Dejamos el esquema de la base en SQL y dibujamos el modelo entidad-relación.
- El feed prioriza las publicaciones de viajeros seguidos y permite cargar más resultados por páginas.
- En los formularios de crear y editar publicaciones, el país sugiere países disponibles y las ciudades sugeridas cambian según el país elegido; también se puede escribir un lugar que no esté en la lista.
- Cada publicación tiene una vista de detalle con URL compartible, autor, destino, likes y comentarios.
- Añadimos un panel de administración con permisos de servidor para moderar publicaciones, comentarios y cuentas.
- Preparamos Docker Compose con volúmenes, healthcheck, logs rotativos y respaldos diarios verificados.
- El flujo de GitHub Actions ejecuta las pruebas, verifica sintaxis, valida Python con Ruff y JavaScript con ESLint, y revisa la construcción de Docker.
- Al integrar cambios en `main`, GitHub Actions construye la imagen y la publica en GitHub Container Registry (GHCR).
- `render.yaml` describe el servicio de producción con comprobación de salud y disco persistente para SQLite y las fotografías.

TravelSnap es nuestro prototipo académico. En las secciones siguientes dejamos el estado actual y los próximos pasos del proyecto.

El tablero público para seguir el backlog, prioridades y estado de las issues está en [GitHub Projects](https://github.com/users/Sam-4k-progamer/projects/5). Su organización y reglas están documentadas en [`docs/PROJECT_BOARD.md`](docs/PROJECT_BOARD.md).

## Estructura actual

- `frontend/`: portada, interfaz autenticada y estilos (`index.html`, `app.js`, `styles.css`).
- `backend/`: servidor y API (`server.py`), esquema SQL (`database.sql`) y utilidad de respaldos.
- `tests/`: pruebas HTTP y SQLite.
- `docs/`: arquitectura, diagramas y documentos de gestión ágil.
- `data/` y `backups/`: datos y copias locales, excluidos de Git.

Retiramos la copia antigua que estaba dentro de `TravelSnap/`; la raíz del repositorio contiene una sola versión activa.

## Tecnologías

- **Frontend:** HTML, CSS y JavaScript sin framework.
- **Servidor y API:** Python usando su biblioteca estándar.
- **Base de datos:** SQLite. El esquema está en [`backend/database.sql`](backend/database.sql) y los datos locales se crean en `data/travelsnap.sqlite3` al iniciar el servidor.
- **Fotografías:** URL HTTPS externas o una imagen local PNG/JPG/WebP de hasta 5 MB por publicación, guardada en `data/uploads/` y fuera de Git. En una publicación a hosting hay que escoger almacenamiento persistente u objeto.
- **Tipografías:** Google Fonts; se usan como recurso externo.

Las sesiones usan una cookie `HttpOnly` y `SameSite=Strict`, `Secure` al activar producción y controles de Origin en escrituras. El frontend no guarda sesiones, cuentas, likes ni publicaciones en `localStorage`. La base local, las fotos, los respaldos, los logs y `.env` están excluidos de Git.

## API disponible

| Método y ruta | Uso |
|---|---|
| `POST /api/register` | Crear una cuenta y abrir sesión. |
| `POST /api/login` / `POST /api/logout` | Iniciar o cerrar sesión. |
| `GET /api/me` | Consultar la cuenta de la sesión actual. |
| `PATCH /api/me` | Actualizar nombre, biografía y avatar de la cuenta autenticada. |
| `GET /api/posts?limit=20&cursor=...&q=...` | Consultar el feed paginado, priorizado por seguidos y filtrado por texto. |
| `GET /api/discover?type=trends&q=...` / `type=users` / `type=photos` / `type=videos` | Buscar destinos en tendencia, usuarios y fotos; videos muestra el estado de esa categoría. |
| `GET /api/posts/{id}` | Consultar una publicación individual. |
| `GET /api/users/{handle}` | Consultar el perfil público y sus publicaciones recientes. |
| `GET /api/users/{handle}/followers` / `GET /api/users/{handle}/following` | Consultar las listas de seguidores y cuentas seguidas de un perfil. |
| `POST /api/posts` | Crear una publicación con URL HTTPS o imagen cargada. |
| `POST /api/posts/{id}/shares` | Compartir una publicación con cuentas seguidas; genera notificaciones internas. |
| `GET /api/chats` | Consultar conversaciones de la comunidad y sus mensajes sin leer. |
| `GET /api/chats/{handle}/messages` | Consultar una conversación privada y marcar sus mensajes recibidos como leídos. |
| `POST /api/chats/{handle}/messages` | Enviar texto o una publicación a una cuenta de la comunidad. |
| `PATCH /api/posts/{id}` | Editar foto URL, título, descripción, ciudad y país de una publicación propia. |
| `DELETE /api/posts/{id}` | Eliminar una publicación propia. |
| `POST` / `DELETE /api/posts/{id}/likes` | Añadir o quitar el like de la sesión. |
| `GET /api/posts/{id}/comments` | Consultar comentarios de una publicación. |
| `POST /api/posts/{id}/comments` | Crear un comentario con sesión iniciada. |
| `POST` / `DELETE /api/follows/{handle}` | Seguir o dejar de seguir a un viajero. |
| `GET /api/following` | Consultar las cuentas seguidas por la sesión para compartir publicaciones. |
| `GET /api/notifications` | Consultar notificaciones propias y el contador de avisos sin leer. |
| `PATCH /api/notifications/{id}` | Marcar una notificación propia como leída o pendiente. |
| `PATCH /api/notifications/read-all` | Marcar como leídas todas las notificaciones propias. |
| `GET /api/health` | Comprobación de salud para el alojamiento. |

La API se sirve desde el mismo origen que el frontend para mantener sencilla la configuración local.

## Ejecutar en el computador

Se necesita Python 3.10 o superior. Desde la carpeta del proyecto:

```powershell
python backend/server.py
```

Luego abre <http://localhost:8000>. Para detener el servidor, usa `Ctrl+C` en la terminal.

Para generar respaldos verificados de la base y de las fotos ejecuta `python backend/backup_database.py`. Las instrucciones de recuperación y mantenimiento están en [`docs/MANTENIMIENTO.md`](docs/MANTENIMIENTO.md); datos, imágenes, logs y copias se excluyen de Git.

## Desarrollo con Docker en Linux o WSL

Sigue [`docs/ENTORNO_DOCKER_WSL.md`](docs/ENTORNO_DOCKER_WSL.md) para instalar o conectar Docker, configurar las variables locales e iniciar TravelSnap con Compose en modo desarrollo.

## Imagen de contenedor en GHCR

El workflow [`publish-ghcr.yml`](.github/workflows/publish-ghcr.yml) construye y publica `ghcr.io/sam-4k-progamer/travelsnap` al integrar cambios en `main` y al crear una etiqueta `v*`. Usa `GITHUB_TOKEN`; no guardamos credenciales de Docker Hub ni tokens personales en el repositorio. La primera publicación puede quedar privada: para que el profesor la descargue sin iniciar sesión, cambia la visibilidad del paquete a **Public** en la configuración de Packages de GitHub.

## Despliegue en Render

El Blueprint [`render.yaml`](render.yaml) configura el contenedor Docker, despliegues automáticos después de que pasen los checks y la ruta de salud `/api/health`. Para crearlo, conecta el repositorio en Render y selecciona **New → Blueprint**. Si quieres habilitar el panel de administración, configura `TRAVELSNAP_ADMIN_EMAIL` y `TRAVELSNAP_ADMIN_PASSWORD` con valores propios; ambas variables son opcionales y deben configurarse juntas.

TravelSnap guarda su base SQLite y fotografías en disco local. El Blueprint reserva un disco persistente de 1 GB montado en `/app/data`, que requiere un servicio y almacenamiento de pago en Render; ese disco permite conservar los datos entre reinicios y despliegues. Mantiene una instancia para evitar escrituras concurrentes de SQLite. Revisa el precio mostrado por Render antes de crear el servicio.

## Docker Compose para producción autogestionada

La configuración inicial está en `Dockerfile` y `compose.yaml`. Copia `.env.example` como `.env`, cambia el correo y crea una contraseña administrativa aleatoria de al menos 16 caracteres; no subas `.env` al repositorio. Luego ejecuta `docker compose up --build -d`. Compose conserva datos, fotos, logs y respaldos en volúmenes y crea respaldos diarios verificados.

El contenedor requiere estar detrás de un proveedor o proxy que termine TLS antes de abrirlo a internet. Todavía falta configurar el proveedor, dominio, certificado y almacenamiento persistente que el equipo elija. No se debe publicar el puerto HTTP directamente como si ya tuviera HTTPS.

## Probar HU06: vista previa y confirmación

1. Inicia el servidor con `python backend/server.py`, abre `http://localhost:8000` e inicia sesión.
2. Haz clic en **Publicar**. Puedes usar una URL HTTPS o escoger un archivo PNG, JPG o WebP de hasta 5 MB.
3. Si la URL no es HTTPS o el archivo excede el límite/tipo permitido, aparecerá un error y no podrás avanzar.
4. Completa título, descripción, ciudad y país, y pulsa **Revisar publicación**. Todavía no se habrá guardado nada.
5. Puedes **Volver a editar** o pulsar **Confirmar y publicar**. Solo la segunda acción envía `POST /api/posts`.

La vista previa comprueba desde el navegador si la URL se puede cargar. Los archivos seleccionados se validan en el servidor y se guardan con un nombre aleatorio en `data/uploads/`.

## Probar el perfil

1. Inicia sesión y entra en **Mi perfil** → **Editar perfil**.
2. Cambia nombre, biografía y foto y revisa que se reflejen en tu perfil.
3. Comprueba que el nombre y la biografía se validan en el servidor y que la API usa la identidad de la cookie.
4. Cierra sesión y vuelve a iniciar sesión para comprobar que el nuevo nombre quedó guardado.

## Probar HU15: buscar por ciudad o país

1. Entra en **Inicio**. Usa el campo **Buscar publicaciones por ciudad o país**.
2. Escribe `colombia`, `COLOMBIA` o `italia`. La API busca entre las publicaciones guardadas y no diferencia mayúsculas ni tildes. También puedes buscar palabras del título o la descripción.
3. Escribe un lugar sin publicaciones: se muestra **Sin resultados**.
4. Pulsa **Limpiar**: reaparece el feed completo.

## Probar HU20: notificaciones sociales

1. Inicia sesión con dos cuentas en navegadores diferentes (por ejemplo, Chrome y Edge) para simular dos viajeros.
2. Con la primera cuenta, publica una foto. Con la segunda, da like y deja un comentario en esa publicación; también puedes seguir la cuenta desde **Viajeros para seguir**.
3. Vuelve a la primera cuenta. En **Notificaciones** aparecerán el like, el comentario y el seguimiento. Si la aplicación ya estaba abierta, el contador se actualiza automáticamente.
4. Pulsa una notificación para marcarla como leída y abrir la publicación relacionada; en las de comentario se abre también la conversación. Usa **Marcar todo leído** para limpiar los avisos pendientes.

Las notificaciones son internas y dependen de que TravelSnap esté abierto en el navegador. La API consulta y actualiza únicamente las notificaciones de la sesión activa.

## Pruebas automatizadas

Para comprobar los flujos HTTP y SQLite (registro y correo duplicado, logout, comentarios, likes repetidos, seguimiento, edición/borrado de publicaciones propias y edición del perfil), desde la carpeta del proyecto ejecuta:

```powershell
python -m unittest discover -s tests -v
```

GitHub Actions ejecuta estas pruebas y las comprobaciones de sintaxis en cada push o pull request a `main` y `develop`; la salida queda disponible como evidencia del workflow por 30 días. Ver [ci.yml](.github/workflows/ci.yml).

La suite incluye casos de seguridad básicos (permisos, Origin, sesión, cursores y fotos). Siguen pendientes pruebas automatizadas de navegador, pruebas de carga, auditoría de seguridad externa y verificación en una matriz de dispositivos/navegadores. Los límites están en [`docs/SEGURIDAD.md`](docs/SEGURIDAD.md).

## Diagramas

En [`docs/DIAGRAMAS.md`](docs/DIAGRAMAS.md) incluimos diagramas de arquitectura, casos de uso, secuencia y entidad-relación que se pueden ver directamente en GitHub. El ER también está disponible como archivo editable de draw.io en [`docs/diagrams/TravelSnap_ER.drawio`](docs/diagrams/TravelSnap_ER.drawio).

## Requisitos y arquitectura

La definición de visitantes y viajeros, requisitos funcionales/no funcionales, historias de usuario, prioridades y auditoría de los 52 puntos está en [`docs/REQUISITOS_Y_ESTADO.md`](docs/REQUISITOS_Y_ESTADO.md). La comunicación entre navegador, servidor Python y SQLite, el flujo de una solicitud, las restricciones de datos y los límites del prototipo están en [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md).

En [`docs/gestion-agil/`](docs/gestion-agil/) organizamos nuestro trabajo: [bitácora de acuerdos y avances](docs/gestion-agil/00_BITACORA_DEL_PROYECTO.md), épicas y backlog de 52 objetivos, [historias de usuario](docs/gestion-agil/06_HISTORIAS_DE_USUARIO.md), criterios Gherkin, requerimientos y DoD, historias técnicas y cuatro planes de Sprint Planning con sus objetivos y backlogs.

Los objetivos también están organizados en [issues del repositorio](https://github.com/Sam-4k-progamer/TravelSnap/issues): B01–B52 corresponden a los issues #4–#55. Las historias HU05, HU15 y HU06 están en los issues #1–#3; HU20 y HU21, en los issues #56 y #57.

## Qué sigue

Quedan pendientes el alojamiento real, dominio y certificado TLS, una matriz de compatibilidad en dispositivos/navegadores, pruebas automatizadas de navegador, mediciones de rendimiento en producción, alertas externas y almacenamiento de objetos si el proveedor requiere separar los archivos del servidor.

La meta de este repositorio es que el equipo pueda revisar lo que ya construimos y escoger tareas pequeñas para seguir avanzando.

## Historias implementadas

- [HU05: editar el nombre del perfil](https://github.com/Sam-4k-progamer/TravelSnap/issues/1) — implementada y cerrada.
- [HU15: buscar por ciudad o país](https://github.com/Sam-4k-progamer/TravelSnap/issues/2) — implementada y cerrada.
- [HU06: previsualizar la foto antes de publicar](https://github.com/Sam-4k-progamer/TravelSnap/issues/3) — implementada y cerrada.
- [HU20: notificaciones sociales](https://github.com/Sam-4k-progamer/TravelSnap/issues/56) — implementada.

## Issues completadas en esta actualización

- [#11 (B08): tabla de usuarios](https://github.com/Sam-4k-progamer/TravelSnap/issues/11) y [#12 (B09): tabla de publicaciones](https://github.com/Sam-4k-progamer/TravelSnap/issues/12) — esquema con perfiles, publicaciones e índices.
- [#17 (B14): navegación](https://github.com/Sam-4k-progamer/TravelSnap/issues/17), [#20 (B17): perfil de usuario](https://github.com/Sam-4k-progamer/TravelSnap/issues/20), [#21 (B18): feed](https://github.com/Sam-4k-progamer/TravelSnap/issues/21) y [#22 (B19): formulario de publicación](https://github.com/Sam-4k-progamer/TravelSnap/issues/22) — pantallas y flujos conectados.
- [#34 (B31): carga de fotos](https://github.com/Sam-4k-progamer/TravelSnap/issues/34) — archivo local validado y guardado en volumen persistente.
- [#35 (B32): perfil](https://github.com/Sam-4k-progamer/TravelSnap/issues/35) — edición de nombre, biografía y avatar, más perfiles públicos.
- [#36 (B33): detalle de publicación](https://github.com/Sam-4k-progamer/TravelSnap/issues/36), [#37 (B34): feed personalizado](https://github.com/Sam-4k-progamer/TravelSnap/issues/37) y [#39 (B36): paginación](https://github.com/Sam-4k-progamer/TravelSnap/issues/39) — vista enlazable, seguidos primero y cursor de carga.
- [#42 (B39): seguridad de sesión](https://github.com/Sam-4k-progamer/TravelSnap/issues/42) — cookie segura en producción, validación de Origin y límite de intentos fallidos.
- [#44 (B41): pruebas unitarias](https://github.com/Sam-4k-progamer/TravelSnap/issues/44) y [#46 (B43): pruebas de seguridad](https://github.com/Sam-4k-progamer/TravelSnap/issues/46) — nuevos tests de utilidades, carga, sesión y permisos.
- [#49 (B46): respaldos](https://github.com/Sam-4k-progamer/TravelSnap/issues/49) — proceso diario, verificación, retención y recuperación documentados.
- [#50 (B47): entorno de producción](https://github.com/Sam-4k-progamer/TravelSnap/issues/50) — Docker, Compose, volúmenes y secretos de entorno.
- [#38 (B35): búsqueda de destinos y publicaciones](https://github.com/Sam-4k-progamer/TravelSnap/issues/38) — la API encuentra coincidencias en ciudad, país, título y descripción, sin diferenciar tildes ni mayúsculas.
- [#54 (B51): documentación técnica y funcional](https://github.com/Sam-4k-progamer/TravelSnap/issues/54) — README, estructura, instalación, API, arquitectura, SQL y diagramas enlazados.
- [#55 (B52): proceso de mantenimiento y evolución](https://github.com/Sam-4k-progamer/TravelSnap/issues/55) — flujo por cambio, asignación por Sprint Planning, respaldo, revisión y recuperación documentados.
- [#56 (HU20): notificaciones sociales](https://github.com/Sam-4k-progamer/TravelSnap/issues/56) — avisos internos por seguidores, comentarios y likes.

## Organización de ramas

Usamos `main` para la versión estable y `develop` para integrar el trabajo del equipo. Creamos una rama por tarea desde `develop`, con el número del issue en el nombre, y abrimos un pull request al terminar. Las ramas preparadas son [`feature/56-notificaciones`](https://github.com/Sam-4k-progamer/TravelSnap/tree/feature/56-notificaciones) y [`docs/57-sesiones-equipo`](https://github.com/Sam-4k-progamer/TravelSnap/tree/docs/57-sesiones-equipo). La convención para nuevas tareas es `feature/<issue>-<nombre>`, `docs/<issue>-<nombre>` o `fix/<issue>-<nombre>`.

## Panel de administrador

Inicia sesión desde el formulario normal con `admin@travelsnap.demo` y la contraseña `Admin12345!`. El panel permite editar y eliminar publicaciones, y eliminar comentarios y usuarios.

La cuenta de demostración se crea al arrancar localmente si no existe ningún administrador. En producción el panel de administración queda desactivado si no defines las credenciales. Si lo habilitas, configura juntas `TRAVELSNAP_ADMIN_EMAIL` y `TRAVELSNAP_ADMIN_PASSWORD` con una contraseña única de al menos 16 caracteres; nunca uses la cuenta de demostración.
