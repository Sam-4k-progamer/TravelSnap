# Seguridad de TravelSnap

## Controles implementados

- Contraseñas con PBKDF2-HMAC-SHA256, sal aleatoria individual y comparación constante.
- Sesión con token aleatorio; solo se guarda el SHA-256, con vencimiento y revocación al cerrar sesión.
- Cookie `HttpOnly` y `SameSite=Strict`; el modo de producción añade `Secure`.
- Las solicitudes de escritura rechazan `Origin` distinto del host y `Sec-Fetch-Site: cross-site`.
- Diez fallos de login por IP en una ventana de 60 segundos generan una espera temporal. Es un límite por proceso y sirve para el prototipo; en producción debe reforzarse en el proxy o con un limitador compartido.
- API valida sesión, rol, propiedad del recurso y campos. SQL parametrizado, claves foráneas y `X-Content-Type-Options: nosniff`.
- Los archivos admitidos se limitan a PNG/JPG/WebP de 5 MB, se validan por firma, se guardan con nombre aleatorio y se sirven con tipo MIME fijo desde `/media/`.
- `.env`, datos, fotos subidas, copias y logs no se guardan en Git.

## Verificación automatizada

`python -m unittest discover -s tests -v` verifica autorización por propietario/rol, rechazo de solicitudes con Origin externo, vencimiento y revocación de sesiones, validación de URL/firma, paginación y operaciones HTTP con SQLite temporal. GitHub Actions también comprueba la sintaxis de Python y JavaScript.

Estas comprobaciones son una revisión técnica básica del prototipo, no una certificación ni una prueba de penetración externa. Antes de uso público, deben revisar límites del proxy, copias y restauración, política de datos y vulnerabilidades con las herramientas del proveedor elegido.

## Operación en producción

El contenedor corre como usuario sin privilegios, activa cookies `Secure`, registra solicitudes/errores en `logs/travelsnap.log` con rotación y publica `/api/health` para un healthcheck. En producción el administrador inicial es opcional: si no se configura, el panel queda desactivado; para habilitarlo, define juntas `TRAVELSNAP_ADMIN_EMAIL` y una contraseña única de al menos 16 caracteres. El administrador de demostración no se debe usar en producción.

El rate limit actual vive en memoria de un solo proceso. Si el hosting ejecuta varias réplicas, el proveedor debe aplicar controles compartidos para login y registro. El proceso escucha HTTP dentro del contenedor y requiere un proxy TLS delante; falta elegir proveedor, configurar dominio y certificado.
