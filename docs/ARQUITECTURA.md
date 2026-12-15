# Arquitectura de TravelSnap (prototipo y despliegue preparado)

## Vista de despliegue

```mermaid
flowchart TB
  U[Visitante / viajero] -->|HTTPS del proveedor| TLS[Proxy TLS del hosting]
  TLS -->|HTTP privado del contenedor| H[Python ThreadingHTTPServer]
  H -->|HTML/CSS/JS y API JSON| N[Navegador]
  N -->|API JSON y cookie de sesión| H
  H -->|sqlite3, SQL parametrizado| DB[(SQLite persistente\ndata/travelsnap.sqlite3)]
  H -->|PNG/JPG/WebP locales| MEDIA[(Volumen data/uploads)]
  H -->|Logs rotativos| LOG[(Volumen logs)]
  B[Servicio de respaldo diario] --> BK[(Volumen backups)]
  N -->|HTTPS recursos externos| IMG[Google Fonts / fotos URL]
  H --> AUTH[Autenticación, sesión y autorización]
  AUTH --> DB
```

El navegador solicita las páginas estáticas y consume la API desde el mismo origen. En local, Python escucha en `127.0.0.1:8000`; en Compose espera un proxy TLS del proveedor. La base se inicializa desde `backend/database.sql`. `posts.image_url` conserva enlaces HTTPS o rutas `/media/` a fotos guardadas en volumen persistente.

## Responsabilidades y flujo

1. **Presentación (`frontend/index.html`, `frontend/styles.css`, `frontend/app.js`):** portada, navegación, feed con paginación, perfiles, detalle de publicaciones, chats privados, formularios y panel administrativo.
2. **API (`backend/server.py`):** servidor HTTP, rutas, validación, hashing de claves, emisión/validación de sesiones y controles de propiedad. La API no debe aceptar del navegador un `user_id` como autoridad: usa la sesión.
3. **Persistencia (`backend/database.sql`, `data/travelsnap.sqlite3`, `data/uploads/`):** cuentas, sesiones, perfiles, publicaciones, comentarios, likes, seguimientos, notificaciones, publicaciones compartidas, mensajes privados y fotos subidas.
4. **Operación Docker:** imagen no-root, volúmenes persistentes, healthcheck, logs rotativos y respaldos diarios con retención.
5. **Recursos externos:** URLs de imágenes y Google Fonts; su disponibilidad depende de terceros.

## Solicitud de ejemplo: crear comentario

```mermaid
sequenceDiagram
  actor U as Viajero
  participant F as app.js
  participant API as Python API
  participant DB as SQLite
  U->>F: Envía el texto del comentario
  F->>API: POST /api/posts/{id}/comments + cookie
  API->>API: Limita tamaño, valida sesión y longitud
  API->>DB: Comprueba post e inserta user_id/post_id/body
  API->>DB: Inserta notificación para el autor si comenta otra cuenta
  DB-->>API: Confirmación de inserción
  API-->>F: 201 JSON
  F->>API: GET /api/posts/{id}/comments
  API->>DB: Lee comentarios y autores
  DB-->>API: Filas ordenadas
  API-->>F: Lista JSON
  F-->>U: Muestra comentario en el modal
```

## Solicitud de ejemplo: recibir una notificación

```mermaid
sequenceDiagram
  actor A as Otro viajero
  participant F as Navegador del autor
  participant API as Python API
  participant DB as SQLite
  A->>API: Crea like, comentario o seguimiento
  API->>DB: Guarda la interacción y su notificación
  F->>API: GET /api/notifications con cookie de sesión
  API->>DB: Lee solo avisos del usuario autenticado
  DB-->>API: Avisos y contador sin leer
  API-->>F: Lista JSON
  F-->>F: Actualiza el contador de la bandeja
  F->>API: PATCH /api/notifications/{id} para marcar leído
  API->>DB: Actualiza si el aviso pertenece al usuario
```

## Persistencia y reglas

| Tabla | Propósito | Reglas destacadas |
|---|---|---|
| `users` | Cuenta, datos visibles y credenciales | ID PK; email/handle únicos sin distinguir mayúsculas; hash y sal no se devuelven por API. |
| `sessions` | Sesiones activas | Token aleatorio no reversible guardado como SHA-256; usuario FK; vencimiento. |
| `posts` | Historias y destino | Autor FK; URL/título/descripción/ciudad/país requeridos; contador no negativo. |
| `comments` | Conversación | Autor y publicación FK; cuerpo de 1–1000 caracteres; clave de solicitud única por autor para reintentos. |
| `likes` | Relación de like | PK compuesta (usuario, post) impide duplicados. |
| `follows` | Relación seguidor/seguido | PK compuesta; CHECK prohíbe auto-seguimiento. |
| `notifications` | Avisos sociales para una cuenta | Destinatario y actor FK; tipo limitado a follow/comment/like; post opcional; fecha de lectura; índice por destinatario y fecha. |
| `post_shares` | Publicaciones enviadas a cuentas seguidas | FK de publicación, remitente y destinatario; lectura y fecha; los avisos se combinan con la bandeja normal. |
| `messages` | Mensajes privados y publicaciones enviadas en un chat | Remitente y destinatario FK; texto opcional de 1–1000 caracteres o publicación; solo los dos participantes pueden leer una conversación. |

Todas las relaciones usan claves foráneas con eliminación en cascada donde corresponde. `connect_db()` activa `PRAGMA foreign_keys=ON` por conexión. Los contadores de likes se mantienen al insertar o borrar la relación.

Las notificaciones se insertan en la misma transacción que un follow, comentario o like nuevo. Los envíos se guardan en `post_shares`, en `messages` y aparecen también en la bandeja; las publicaciones compartidas solo se envían a cuentas que el usuario sigue. `GET /api/chats` y las rutas `/api/chats/{handle}/messages` validan la sesión; solo el remitente y el destinatario pueden consultar el contenido de cada conversación. La interfaz actualiza la conversación abierta periódicamente. `GET /api/notifications` y `PATCH /api/notifications/{id}` validan la sesión y el destinatario; la bandeja refresca su contador cada 15 segundos mientras permanece abierta la sesión web.

`GET /api/posts` acepta `limit`, `cursor` y `q`. Usa cursor sobre índice `(created_at,id)` y prioriza publicaciones de cuentas seguidas. `GET /api/discover` ofrece categorías para tendencias de destinos, usuarios y fotos; la categoría videos informa que aún no hay publicaciones audiovisuales. `GET /api/posts/{id}` devuelve detalle individual; `GET /api/users/{handle}` devuelve perfil público y publicaciones recientes.

`POST /api/posts` acepta URL HTTPS o imagen PNG/JPG/WebP de hasta 5 MB. El servidor valida firma, asigna nombre aleatorio y guarda el archivo en `data/uploads/`, que en Compose queda en volumen persistente.

## Sesión y seguridad actual

- El servidor genera un token criptográficamente aleatorio, persiste su SHA-256 y envía el token en cookie `HttpOnly`, `SameSite=Strict`, `Path=/` con vencimiento de 14 días. En producción añade `Secure`.
- El hash de contraseñas usa PBKDF2-HMAC-SHA256, sal individual aleatoria de 16 bytes y 310.000 iteraciones.
- Hay límite de cuerpo JSON, validaciones de campos, SQL parametrizado, cabecera CSP, Origin de escritura y límite temporal de intentos fallidos de login.
- Las operaciones de escritura requieren sesión; el ID de autor se toma de ella. Borrar publicación requiere que su `user_id` coincida con el usuario autenticado.
- La configuración Docker activa cookies `Secure` y requiere secretos administrativos propios. El rate limit es por proceso; para varias réplicas se debe aplicar un límite compartido en el proxy. El proveedor TLS y el dominio todavía deben configurarse.

## Límites y evolución recomendada

SQLite y el volumen local sirven para una instancia académica. Antes de múltiples instancias, mover la base a un servicio administrado y fotos a almacenamiento de objetos. Las copias de Compose son locales al hosting; para recuperación ante pérdida del proveedor se necesita una copia externa.

## Arranque local

```powershell
python backend/server.py
```

Abre `http://localhost:8000`. El servidor crea `data/travelsnap.sqlite3` si no existe. El motor DB no es accesible desde Google ni por una URL pública; se inspecciona localmente con un cliente SQLite.
