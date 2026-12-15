# Requisitos, usuarios, historias y estado de TravelSnap

En [`gestion-agil/`](gestion-agil/) dejamos nuestras épicas, el backlog de 52 objetivos, los criterios Gherkin, requisitos y DoD, historias de usuario/técnicas y planes de Sprint Planning.

En este documento registramos el alcance y el estado actual de TravelSnap. Comparamos cada punto con el código: **Hecho** significa que está implementado; **Parcial** significa que solo está cubierta una parte; **Pendiente** significa que todavía debemos desarrollarlo.

## 1. Alcance y tipos de usuario

| Tipo | Estado | Capacidades previstas |
|---|---|---|
| Visitante | Implementado parcialmente | Ver portada y enlaces directos a publicaciones; puede registrarse e iniciar sesión. Las interacciones requieren cuenta. |
| Viajero registrado | Implementado | Crear y cerrar sesión, consultar feed paginado y priorizado por seguidos, publicar URL o archivo de imagen, comentar, dar/quitar likes, seguir cuentas, editar perfil completo y publicaciones propias. |
| Administrador | Implementado | Rol persistido, panel de moderación de usuarios/publicaciones/comentarios y permisos verificados en la API. Las credenciales de producción se definen en variables de entorno. |

Los roles se persisten en `users.role`. La API verifica tanto la sesión como la propiedad del recurso o el rol de administrador.

## 2. Requisitos funcionales

### Visitante

- **RF-V01:** Al abrir TravelSnap, ver una portada identificable con fotografías de destinos que cambian automáticamente y controles para avanzar o registrarse/iniciar sesión.
- **RF-V02:** Consultar publicaciones públicas con fotografía, título, descripción, destino, autor y contador de likes.
- **RF-V03:** Crear cuenta indicando nombre, correo y contraseña; rechazar datos inválidos o correos duplicados.
- **RF-V04:** Iniciar sesión con correo y contraseña válidos y recibir una sesión de servidor.
- **RF-V05:** No poder publicar, comentar, dar likes, seguir cuentas ni cambiar datos de cuenta sin autenticarse.

### Viajero autenticado

- **RF-U01:** Cerrar sesión y revocar la sesión del servidor.
- **RF-U02:** Consultar y editar nombre, biografía y foto de perfil.
- **RF-U03:** Crear una publicación con URL HTTPS o imagen local PNG/JPG/WebP (máximo 5 MB), título, descripción, ciudad y país; revisar antes de confirmar.
- **RF-U04:** Eliminar publicaciones propias; no eliminar publicaciones de otra persona.
- **RF-U05:** Consultar y escribir comentarios asociados a la publicación y al autor autenticado.
- **RF-U06:** Dar y quitar un like por cuenta y publicación; mantener el contador coherente.
- **RF-U07:** Seguir/dejar de seguir a otra cuenta, sin duplicados ni auto-seguimiento.
- **RF-U08:** Buscar publicaciones cargadas por ciudad o país.
- **RF-U09:** Compartir una publicación copiando su enlace o enviarla en TravelSnap a una o más cuentas seguidas; quien la recibe obtiene una notificación interna.
- **RF-U10:** Buscar tendencias de destinos, usuarios y fotos desde un buscador general. La categoría de videos informa que todavía no hay contenido de video.
- **RF-U11:** Abrir perfiles públicos, seguir/dejar de seguir a cada viajero y empezar una conversación privada; los envíos de publicaciones deben quedar visibles en la conversación.
- **RF-U12:** Elegir tema claro u oscuro para toda la interfaz y conservar la preferencia en el navegador.
- **RF-U13:** Consultar desde el perfil las listas de seguidores y cuentas seguidas, y abrir los perfiles de esas personas.

### Requisitos funcionales ampliados

- **RF-P01:** Hecho: editar publicaciones propias, incluyendo destino, texto y fotografía.
- **RF-P02:** Hecho: abrir el detalle de una publicación con enlace compartible.
- **RF-P03:** Hecho: priorizar el feed de seguidos y cargar más resultados por cursor.
- **RF-P04:** Hecho: buscar en servidor por título, descripción, país y ciudad, con paginación.
- **RF-P05:** Hecho para el prototipo local: subir PNG/JPG/WebP y almacenarlo en `data/uploads/`; en un alojamiento público se debe elegir almacenamiento de objetos persistente.
- **RF-P06:** Hecho: consultar perfiles públicos y sus publicaciones recientes.
- **RF-P07:** Recuperación de contraseña y verificación de correo.
- **RF-P08:** Hecho: hay rol, panel y controles de autorización para moderación.
- **RF-P09:** Hecho: el buscador general permite consultar destinos populares, perfiles y publicaciones fotográficas; los resultados de perfil abren la vista pública.
- **RF-P10:** Hecho: el envío interno valida que cada destinatario sea una cuenta seguida y registra el aviso en la bandeja propia.

## 3. Requisitos no funcionales

- **RNF-01 Seguridad:** contraseñas con PBKDF2-HMAC-SHA256, sales aleatorias y comparación constante; consultas SQL parametrizadas; validación en servidor; cookie de sesión `HttpOnly` y `SameSite=Strict`.
- **RNF-02 Integridad:** claves foráneas activadas por conexión, claves primarias y únicas, límites `CHECK`, cascada al borrar cuentas y claves compuestas para evitar likes/seguimientos duplicados.
- **RNF-03 Privacidad:** la base local y secretos no se incluyen en Git; las respuestas autenticadas no se cachean.
- **RNF-04 Facilidad de uso:** interfaz adaptable, navegación consistente, formularios con mensajes comprensibles y confirmación previa a publicar o borrar.
- **RNF-05 Rendimiento:** feed limitado a 20 por página con cursor, índices, lazy loading y caché de fotos locales; falta medir con carga real.
- **RNF-06 Disponibilidad/recuperación:** healthcheck, logs rotativos y respaldo diario verificable en Compose; falta monitoreo externo y copia fuera del hosting.
- **RNF-07 Compatibilidad:** verificar navegadores modernos y móvil mediante pruebas reales antes de declarar compatibilidad.

## 4. Historias de usuario

| ID | Historia | Criterios de aceptación resumidos | Estado |
|---|---|---|---|
| HU01 | Como visitante, quiero ver una portada de viajes para entender la identidad del servicio. | Carrusel visible, cambia automáticamente y ofrece acceso a registro/login. | Hecha |
| HU02 | Como visitante, quiero explorar publicaciones para descubrir destinos. | Feed público muestra foto, destino, autor y contenido. | Hecha |
| HU03 | Como visitante, quiero crear una cuenta para participar. | Nombre, correo y clave validados; correo único; sesión iniciada al registrarme. | Hecha |
| HU04 | Como viajero, quiero entrar y salir de mi cuenta para proteger mi acceso. | Login correcto crea cookie; datos erróneos fallan; logout revoca cookie/sesión. | Hecha para el prototipo; Secure se activa en producción. |
| HU05 | Como viajero, quiero cambiar mi nombre visible para mantener actualizado mi perfil. | 2–80 caracteres; solo modifica la cuenta de la sesión. | Hecha |
| HU06 | Como viajero, quiero previsualizar una imagen HTTPS antes de publicar. | Carga, error visible, revisión y confirmación explícita antes de guardar. | Hecha en esta copia |
| HU07 | Como viajero, quiero publicar una historia de viaje para compartirla. | URL, título, descripción, ciudad y país validados y guardados con autor. | Hecha (URL externa) |
| HU08 | Como viajero, quiero borrar mis publicaciones para administrar mi contenido. | Confirmación en UI; API verifica propietario; contenido asociado se elimina por cascada. | Hecha |
| HU09 | Como viajero, quiero comentar una publicación para conversar sobre el destino. | Comentario 1–1000 caracteres asociado al autor y al post. | Hecha |
| HU10 | Como viajero, quiero dar/quitar likes para expresar interés. | Una relación por usuario y publicación y contador actualizado. | Hecha |
| HU11 | Como viajero, quiero seguir o dejar de seguir a otros viajeros. | No seguirse a sí mismo; no duplicar vínculos; solo operación autenticada. | Hecha |
| HU12 | Como viajero, quiero filtrar el feed por ciudad o país. | Búsqueda sin distinguir mayúsculas/tildes y estado sin resultados. | Hecha en servidor; resultados paginados |
| HU13 | Como viajero, quiero ver y editar mi perfil completo. | Mostrar publicaciones, avatar y biografía; permitir actualizar los campos propios. | Hecha |
| HU14 | Como viajero, quiero editar mis publicaciones para corregir datos. | Autor puede editar campos; otro usuario recibe rechazo; cambios persisten. | Hecha en esta copia |
| HU15 | Como viajero, quiero encontrar destinos y publicaciones por palabras clave. | Búsqueda en servidor por ciudad, país y texto con resultados paginados. | Hecha |
| HU16 | Como viajero, quiero abrir una publicación individual para consultar su conversación. | Vista de detalle con enlace, autor, destino, imagen, likes y comentarios. | Hecha |
| HU17 | Como viajero, quiero priorizar a quienes sigo en el feed. | Cuentas seguidas primero; resto como alternativa con cursor estable. | Hecha |
| HU18 | Como visitante/usuario, quiero una interfaz adaptable para usar el sitio en móvil y escritorio. | Navegación y formularios utilizables en tamaños comunes y navegadores seleccionados. | Parcial; falta matriz de pruebas |
| HU19 | Como viajero, quiero compartir una publicación con las cuentas que sigo o copiar el enlace. | El envío solo acepta cuentas seguidas y genera una notificación que abre la publicación; si no sigue a nadie, solo se ofrece copiar el enlace. | Hecha |
| HU21 | Como viajero, quiero buscar tendencias, usuarios, fotos y videos desde un solo lugar. | Las tendencias abren fotos del destino, los usuarios permiten abrir sus perfiles, las fotos muestran publicaciones y videos informan que aún no hay contenido audiovisual. | Hecha para categorías disponibles; falta desarrollar publicaciones de video |
| HU22 | Como viajero, quiero abrir perfiles sugeridos, seguirlos y conversar en privado para comunicarme y volver a encontrar publicaciones que me compartieron. | Desde el perfil puedo seguir/dejar de seguir y enviar mensaje; textos y publicaciones aparecen en la conversación y solo sus participantes pueden consultarlos. | Implementada en esta actualización |

## 5. Priorización por valor y esfuerzo

Escala: prioridad **P0** bloquea seguridad o uso básico; **P1** aporta el núcleo social; **P2** mejora descubrimiento/escala; **P3** requiere operación o una decisión de producto. Esfuerzo: **S** pequeño, **M** mediano, **L** grande, **XL** infraestructura/servicio externo.

| Orden | Épica / entrega | Prioridad | Esfuerzo | Dependencias |
|---|---|---:|---:|---|
| 1 | Requisitos, roles, historias, arquitectura, ER y restricciones documentados | P0 | S | Ninguna |
| 2 | Registro, login/logout, sesiones y permisos por propiedad | P0 | M | Esquema users/sessions |
| 3 | Feed básico, crear/borrar publicación, comentarios y likes | P0 | M | Backend y esquema |
| 4 | Perfil completo y edición de publicaciones propias | P1 | M | API de usuarios/posts |
| 5 | Detalle de publicación y navegación por perfiles | P1 | M | Frontend y rutas API |
| 6 | Búsqueda en servidor, feed por seguidos y paginación | P1 | M/L | Índices y cursor estable |
| 7 | Carga real de imágenes | P2 | L/XL | Elegir almacenamiento, límites y configuración |
| 8 | Pruebas unitarias/integración/seguridad y compatibilidad | P1 | M/L | Flujos terminados |
| 9 | Copias, registros, monitoreo y mantenimiento | P2 | M | Entorno de operación |
| 10 | Producción, dominio, HTTPS y despliegue | P3 | XL | Hosting, secretos y dominio del equipo |

## 6. Estado auditado de los 52 puntos

| Nº | Estado actual | Evidencia o brecha principal |
|---:|---|---|
| 1 | Hecho | Requisitos funcionales y no funcionales descritos arriba. |
| 2 | Hecho | Visitante, viajero y administrador definidos; permisos de administrador implementados. |
| 3 | Hecho | Historias con criterios resumidos y estado. |
| 4 | Hecho | Priorización por valor, prioridad, esfuerzo y dependencias. |
| 5 | Hecho | Arquitectura actual documentada en `ARQUITECTURA.md` y `DIAGRAMAS.md`. |
| 6 | Hecho | SQLite local, inicializada desde `backend/database.sql`; no hay servidor DB remoto. |
| 7 | Hecho | ER descrito en `DIAGRAMAS.md` y editable en draw.io. |
| 8 | Hecho para el alcance actual | `users` guarda nombre, email, handle, avatar, biografía, rol y fechas; los campos editables tienen validación. |
| 9 | Hecho | `posts` guarda campos del viaje y referencias HTTPS o `/media/...` a archivos persistidos fuera del frontend. |
| 10 | Hecho | `comments` relaciona autor y publicación con claves foráneas. |
| 11 | Hecho | `likes` y `follows`, claves compuestas; contador de likes guardado en posts. |
| 12 | Hecho | PK, FK, UNIQUE, CHECK y `PRAGMA foreign_keys=ON`; revisar integridad en pruebas. |
| 13 | Hecho | Portada con marca TravelSnap, mensaje y carrusel. |
| 14 | Hecho | Navegación SPA entre feed, perfil, perfil público y administración; enlaces de detalle conservan el ID en la URL. |
| 15 | Hecho | Formulario de registro con nombre/correo/clave y validación de servidor. |
| 16 | Hecho | Formulario de login con validación. |
| 17 | Hecho | Perfil propio y público con nombre, avatar, biografía y publicaciones. |
| 18 | Hecho | Feed con carga por cursor, búsqueda y lazy loading para imágenes. |
| 19 | Hecho | Formulario valida URL HTTPS o archivo PNG/JPG/WebP, previsualiza y confirma antes de guardar; país y ciudad tienen sugerencias relacionadas en crear y editar. |
| 20 | Hecho | Modal de lectura y creación de comentarios. |
| 21 | Hecho como prototipo y configuración base | Servidor Python HTTP local y contenedor listo para proxy TLS; aún falta elegir hosting y configurar el dominio. |
| 22 | Hecho | `sqlite3`, conexión por solicitud, inicialización desde SQL. |
| 23 | Hecho | Valida correo/nombre/clave y unicidad en DB; handle generado. |
| 24 | Hecho | Verifica PBKDF2 y usa comparación constante. |
| 25 | Hecho para el prototipo | Token aleatorio hash, vencimiento, revocación al salir, cookie HttpOnly/SameSite y Secure cuando `TRAVELSNAP_ENV=production`. |
| 26 | Hecho para CRUD | API permite consultar feed, crear, editar y eliminar con controles de propietario; paginación y detalle se controlan en los puntos 33 y 36. |
| 27 | Hecho básico | GET y POST de comentarios con sesión para crear. |
| 28 | Hecho | POST/DELETE, clave única evita likes repetidos y contador se ajusta. |
| 29 | Hecho básico | POST/DELETE y control de duplicados/autoseguimiento. |
| 30 | Hecho para rutas actuales | Validaciones, sesión, permisos de propiedad/rol, rechazo de Origin externo y rate limit de fallos de login. |
| 31 | Hecho para almacenamiento local persistente | Acepta PNG/JPG/WebP hasta 5 MB, verifica tipo y firma, asigna nombre aleatorio y guarda en `data/uploads/`. Un servicio de objetos externo queda por elegir para producción. |
| 32 | Hecho | PATCH actualiza nombre, biografía y avatar; el perfil propio y el público muestran publicaciones, seguidores y seguidos con contadores calculados desde SQLite. Valida sesión y datos en servidor. |
| 33 | Hecho | GET `/api/posts/{id}` y detalle enlazable muestran publicación y comentarios. |
| 34 | Hecho | El feed coloca primero contenido de cuentas seguidas y después el resto. |
| 35 | Hecho | API busca en ciudad, país, título y descripción de todas las publicaciones; ignora tildes y mayúsculas. |
| 36 | Hecho | `GET /api/posts` admite cursor y límite acotado; hay botón “Cargar más historias”. |
| 37 | Hecho | Edición y borrado propios validan sesión y propiedad; los campos editables se validan en cliente y servidor. |
| 38 | Hecho | PBKDF2-HMAC-SHA256, sal individual aleatoria de 16 bytes y 310.000 iteraciones. |
| 39 | Hecho para el prototipo | Cookies HttpOnly/SameSite, Secure en producción, revocación, expiración, validación de Origin y límite temporal de intentos fallidos de login. |
| 40 | Hecho en endpoints cubiertos | La API deriva la identidad de la sesión, comprueba propiedad/rol y rechaza escrituras desde otro Origin. |
| 41 | Hecho para validadores y utilidades cubiertas | Tests unitarios de búsqueda, URL de imágenes, cursores y cookie segura; integración cubre flujos HTTP principales. |
| 42 | Parcial | Suite HTTP atraviesa API y SQLite temporal; todavía no hay pruebas automatizadas de navegador/frontend real. |
| 43 | Hecho como revisión básica automatizada | Pruebas de Origin, autorización, sesión, cursor, carga de imagen y validación; no sustituye una auditoría externa. |
| 44 | Parcial | Se añadieron índice de cursor, consultas limitadas, keyset pagination, lazy loading y cache de medios; falta benchmark de producción. |
| 45 | Parcial | CSS responsive para escritorio/móvil; la matriz de verificación en dispositivos y navegadores queda pendiente. |
| 46 | Hecho para un despliegue Compose de una instancia | Servicio programado genera respaldos diarios verificados y rota a 30; restauración documentada y manual. Configurar una copia externa adicional para producción. |
| 47 | Hecho como configuración base | Dockerfile/Compose, volúmenes persistentes, variables de entorno, proceso no-root, healthcheck, logs y cookie segura. Falta configurar el proveedor elegido. |
| 48 | Pendiente | El proyecto queda listo para ir detrás de un proxy TLS; falta dominio y certificado del equipo. |
| 49 | Pendiente | No hay proveedor ni dominio definidos; Docker prepara el artefacto, pero la aplicación aún no está publicada. |
| 50 | Parcial | Log rotativo y endpoint `/api/health` con healthcheck; faltan métricas y alertas externas. |
| 51 | Hecho para el prototipo | README, instalación, API, requisitos, historias, arquitectura, esquema, ER, pruebas y límites están documentados. |
| 52 | Hecho para el proceso del prototipo | `MANTENIMIENTO.md` define revisión, ramas, CI, asignación de responsable por sprint, respaldos y respuesta ante fallos; tareas de producción siguen pendientes en sus issues. |

## 7. Decisiones y límites de alcance

- El prototipo usa SQLite porque es local, no requiere instalación de un servicio y permite demostrar relaciones y restricciones. Para producción con múltiples instancias habría que migrar y probar un motor servidor.
- Las fotos pueden ser URL HTTPS o archivos PNG/JPG/WebP hasta 5 MB. El prototipo las conserva en un volumen local persistente; un despliegue escalable requiere elegir almacenamiento de objetos, política de retención y credenciales.
- Dominio, certificado, hosting y almacenamiento externo requieren que el equipo elija y configure sus cuentas; no se marcan como desplegados sin esa configuración real.
- No subimos la base local al repositorio; `backend/database.sql` crea el esquema y los datos de demostración.
