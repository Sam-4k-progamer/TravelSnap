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
- Se pueden crear publicaciones con una URL HTTPS, dar y quitar likes, seguir viajeros y eliminar publicaciones propias.
- Quien publicó una historia también puede editar su foto (URL), título, descripción y destino; el servidor valida la sesión y comprueba que sea la publicación propia.
- Ahora también se pueden leer y publicar comentarios. El servidor valida el texto y lo relaciona con la cuenta y la publicación.
- En la HU06 implementamos una vista previa para la URL HTTPS: mostramos si la imagen carga, avisamos cuando falla y permitimos revisar la publicación antes de confirmarla.
- En la HU05 se puede editar el nombre visible desde **Mi perfil**. Validamos entre 2 y 80 caracteres en el navegador y el servidor, usando la sesión de la persona que inició sesión.
- En la HU15 se pueden buscar por ciudad, país, título o descripción desde la API, sin distinguir mayúsculas ni tildes. También hay opción para limpiar la búsqueda y un mensaje cuando no hay resultados.
- La HU20 agrega una bandeja interna para avisos de seguidores, likes y comentarios en publicaciones propias. El contador se actualiza periódicamente mientras la sesión está activa; no envía correos ni notificaciones push del navegador.
- La búsqueda consulta la API y encuentra coincidencias en ciudad, país, título y descripción, ignorando mayúsculas y tildes.
- La HU20 agrega una bandeja de notificaciones dentro de la aplicación para nuevos seguidores, likes y comentarios en publicaciones propias. El contador se actualiza mientras la sesión está activa; no envía correos ni notificaciones push del navegador.
- Dejamos el esquema de la base en SQL y dibujamos el modelo entidad-relación.

TravelSnap es nuestro prototipo académico. En las secciones siguientes dejamos el estado actual y los próximos pasos del proyecto.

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
- **Fotografías y tipografías:** recursos externos; por ahora las publicaciones reciben una URL de foto en vez de subir el archivo.

Las sesiones usan una cookie `HttpOnly` y `SameSite=Strict`. El frontend no guarda sesiones, cuentas, likes ni publicaciones en `localStorage`. El archivo de base de datos queda en el equipo y está excluido de Git.

## API disponible

| Método y ruta | Uso |
|---|---|
| `POST /api/register` | Crear una cuenta y abrir sesión. |
| `POST /api/login` / `POST /api/logout` | Iniciar o cerrar sesión. |
| `GET /api/me` | Consultar la cuenta de la sesión actual. |
| `PATCH /api/me` | Actualizar el nombre de la cuenta autenticada. |
| `GET /api/posts` / `POST /api/posts` | Consultar el feed o crear una publicación. |
| `PATCH /api/posts/{id}` | Editar foto URL, título, descripción, ciudad y país de una publicación propia. |
| `DELETE /api/posts/{id}` | Eliminar una publicación propia. |
| `POST` / `DELETE /api/posts/{id}/likes` | Añadir o quitar el like de la sesión. |
| `GET /api/posts/{id}/comments` | Consultar comentarios de una publicación. |
| `POST /api/posts/{id}/comments` | Crear un comentario con sesión iniciada. |
| `POST` / `DELETE /api/follows/{handle}` | Seguir o dejar de seguir a un viajero. |
| `GET /api/notifications` | Consultar notificaciones propias y el contador de avisos sin leer. |
| `PATCH /api/notifications/{id}` | Marcar una notificación propia como leída o pendiente. |
| `PATCH /api/notifications/read-all` | Marcar como leídas todas las notificaciones propias. |
| `GET /api/posts?q={texto}` | Buscar por ciudad, país, título o descripción. |

La API se sirve desde el mismo origen que el frontend para mantener sencilla la configuración local.

## Ejecutar en el computador

Se necesita Python 3.10 o superior. Desde la carpeta del proyecto:

```powershell
python backend/server.py
```

Luego abre <http://localhost:8000>. Para detener el servidor, usa `Ctrl+C` en la terminal.

Para generar una copia verificada de la base local ejecuta `python backend/backup_database.py`. Las instrucciones de recuperación y mantenimiento están en [`docs/MANTENIMIENTO.md`](docs/MANTENIMIENTO.md); las carpetas de datos y copias se excluyen de Git.

## Probar HU06: vista previa y confirmación

1. Inicia el servidor con `python backend/server.py`, abre `http://localhost:8000` e inicia sesión.
2. Haz clic en **Publicar**. Si la URL HTTPS apunta a una imagen que el navegador puede cargar, aparecerá la vista previa y se habilitará **Revisar publicación**.
3. Cambia la URL por un enlace incorrecto o una URL `http://`: aparecerá un error y no podrás avanzar. Luego coloca una imagen HTTPS accesible.
4. Completa título, descripción, ciudad y país, y pulsa **Revisar publicación**. Todavía no se habrá guardado nada.
5. Puedes **Volver a editar** o pulsar **Confirmar y publicar**. Solo la segunda acción envía `POST /api/posts`.

La vista previa comprueba desde el navegador si la imagen se puede cargar en ese momento; no garantiza que el enlace siga funcionando en el futuro. El servidor sigue validando los campos y exige una URL HTTPS bien formada. Esta función no sube archivos ni almacena las imágenes en el servidor.

## Probar HU05: editar el nombre del perfil

1. Inicia sesión y entra en **Mi perfil** → **Editar nombre**.
2. Guarda un nombre válido (entre 2 y 80 caracteres) y comprueba que cambia en el encabezado, el perfil y las publicaciones de tu cuenta.
3. Prueba un nombre de un carácter o uno de más de 80: se rechaza. La API obtiene la identidad directamente de la cookie de sesión: no acepta un ID de otro usuario.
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

La búsqueda HU15 y las notificaciones HU20 se pueden revisar con los pasos anteriores. También nos quedan por hacer pruebas de navegador automatizadas, carga, seguridad y compatibilidad.

## Diagramas

En [`docs/DIAGRAMAS.md`](docs/DIAGRAMAS.md) incluimos diagramas de arquitectura, casos de uso, secuencia y entidad-relación que se pueden ver directamente en GitHub. El ER también está disponible como archivo editable de draw.io en [`docs/diagrams/TravelSnap_ER.drawio`](docs/diagrams/TravelSnap_ER.drawio).

## Requisitos y arquitectura

La definición de visitantes y viajeros, requisitos funcionales/no funcionales, historias de usuario, prioridades y auditoría de los 52 puntos está en [`docs/REQUISITOS_Y_ESTADO.md`](docs/REQUISITOS_Y_ESTADO.md). La comunicación entre navegador, servidor Python y SQLite, el flujo de una solicitud, las restricciones de datos y los límites del prototipo están en [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md).

En [`docs/gestion-agil/`](docs/gestion-agil/) organizamos nuestro trabajo: [bitácora de acuerdos y avances](docs/gestion-agil/00_BITACORA_DEL_PROYECTO.md), épicas y backlog de 52 objetivos, [historias de usuario](docs/gestion-agil/06_HISTORIAS_DE_USUARIO.md), criterios Gherkin, requerimientos y DoD, historias técnicas y cuatro planes de Sprint Planning con sus objetivos y backlogs.

Los objetivos también están organizados en [issues del repositorio](https://github.com/Sam-4k-progamer/TravelSnap/issues): B01–B52 corresponden a los issues #4–#55. Las historias HU05, HU15 y HU06 están en los issues #1–#3; HU20 y HU21, en los issues #56 y #57.

## Qué sigue

Todavía nos falta abrir una vista de detalle por publicación, personalizar y paginar el feed, y guardar las fotos en un almacenamiento propio. La edición del nombre, la búsqueda de publicaciones, la vista previa y las notificaciones sociales ya están en esta versión. Nos queda ampliar las pruebas, automatizar los respaldos y revisar rendimiento, seguridad y compatibilidad en distintos navegadores.

La meta de este repositorio es que el equipo pueda revisar lo que ya construimos y escoger tareas pequeñas para seguir avanzando.

## Historias implementadas

- [HU05: editar el nombre del perfil](https://github.com/Sam-4k-progamer/TravelSnap/issues/1) — implementada y cerrada.
- [HU15: buscar por ciudad o país](https://github.com/Sam-4k-progamer/TravelSnap/issues/2) — implementada y cerrada.
- [HU06: previsualizar la foto antes de publicar](https://github.com/Sam-4k-progamer/TravelSnap/issues/3) — implementada y cerrada.
- [HU20: notificaciones sociales](https://github.com/Sam-4k-progamer/TravelSnap/issues/56) — implementada.

## Issues completadas en esta actualización

- [#38 (B35): búsqueda de destinos y publicaciones](https://github.com/Sam-4k-progamer/TravelSnap/issues/38) — la API encuentra coincidencias en ciudad, país, título y descripción, sin diferenciar tildes ni mayúsculas.
- [#54 (B51): documentación técnica y funcional](https://github.com/Sam-4k-progamer/TravelSnap/issues/54) — README, estructura, instalación, API, arquitectura, SQL y diagramas enlazados.
- [#55 (B52): proceso de mantenimiento y evolución](https://github.com/Sam-4k-progamer/TravelSnap/issues/55) — flujo por cambio, asignación por Sprint Planning, respaldo, revisión y recuperación documentados.
- [#56 (HU20): notificaciones sociales](https://github.com/Sam-4k-progamer/TravelSnap/issues/56) — avisos internos por seguidores, comentarios y likes.

## Organización de ramas

Usamos `main` para la versión estable y `develop` para integrar el trabajo del equipo. Creamos una rama por tarea desde `develop`, con el número del issue en el nombre, y abrimos un pull request al terminar. Las ramas preparadas son [`feature/56-notificaciones`](https://github.com/Sam-4k-progamer/TravelSnap/tree/feature/56-notificaciones) y [`docs/57-sesiones-equipo`](https://github.com/Sam-4k-progamer/TravelSnap/tree/docs/57-sesiones-equipo). La convención para nuevas tareas es `feature/<issue>-<nombre>`, `docs/<issue>-<nombre>` o `fix/<issue>-<nombre>`.

## Panel de administrador

Inicia sesión desde el formulario normal con `admin@travelsnap.demo` y la contraseña `Admin12345!`. El panel permite editar y eliminar publicaciones, y eliminar comentarios y usuarios.

La cuenta se crea al arrancar el servidor si no existe ningún administrador. Para usar otras credenciales, define `TRAVELSNAP_ADMIN_EMAIL` y `TRAVELSNAP_ADMIN_PASSWORD` **antes del primer arranque**. Cambia las predeterminadas antes de publicar el proyecto en internet.
