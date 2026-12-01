# TravelSnap

TravelSnap es una red social académica para compartir fotos y experiencias de viaje, conocer destinos y conversar con otros viajeros. El prototipo usa HTML, CSS y JavaScript en el frontend, Python para el servidor y la API, y SQLite para guardar los datos localmente.

## Estructura del repositorio

```text
frontend/      Interfaz: index.html, styles.css y app.js
backend/       Servidor/API, esquema SQL y herramienta de respaldo
tests/         Pruebas automatizadas de API, SQLite y respaldos
docs/          Arquitectura, diagramas y gestión ágil
data/          Base SQLite local, creada al iniciar (no se sube a Git)
```

El servidor entrega los archivos de `frontend/` y procesa la API en el mismo origen. La base se crea en `data/travelsnap.sqlite3` a partir de [`backend/database.sql`](backend/database.sql). La carpeta `TravelSnap/` que contenía una copia anterior se retiró; mantenemos una sola versión del programa.

## Qué tenemos

- Portada con carrusel de destinos, registro, inicio y cierre de sesión.
- Perfiles y feed de publicaciones con foto mediante URL HTTPS, título, descripción y destino.
- Crear, editar y borrar publicaciones propias; comentar, dar/quitar likes y seguir/dejar de seguir viajeros.
- Edición del nombre del perfil, búsqueda local por ciudad o país y vista previa de la foto antes de confirmar una publicación.
- Contraseñas con PBKDF2-HMAC-SHA256 y sesiones en cookie `HttpOnly`.
- Diagramas de arquitectura, casos de uso, secuencia y entidad-relación en [`docs/diagrams/`](docs/diagrams/).

Las fotos se referencian por URL; todavía no se cargan archivos al servidor. El prototipo no implementa aún notificaciones sociales, paginación del feed ni despliegue de producción. La lista completa de avances y pendientes está en [`docs/REQUISITOS_Y_ESTADO.md`](docs/REQUISITOS_Y_ESTADO.md) y el backlog en [`docs/gestion-agil/01_BACKLOG_Y_EPICAS.md`](docs/gestion-agil/01_BACKLOG_Y_EPICAS.md).

## Requisitos e inicio

Se necesita Python 3.10 o superior. No hace falta instalar paquetes externos.

1. Clona el repositorio y abre una terminal en la carpeta `TravelSnap`.
2. Ejecuta:

   ```powershell
   python backend/server.py
   ```

3. Abre <http://localhost:8000> en el navegador. Detén el servidor con `Ctrl+C`.

La primera ejecución crea `data/` y la base SQLite automáticamente. Los datos permanecen en esa carpeta entre ejecuciones y no forman parte del repositorio. No se necesita ni se incluye el antiguo archivo `INICIAR_TRAVELSNAP.bat`.

### Comprobar algunas funciones desde el navegador

- **HU05, cambiar el nombre:** inicia sesión, ve a **Mi perfil → Editar nombre**, guarda un nombre entre 2 y 80 caracteres y vuelve a iniciar sesión para comprobar que quedó guardado.
- **HU15, buscar destinos:** en **Inicio**, escribe una ciudad o país en el buscador. La búsqueda actual filtra publicaciones que ya entregó la API; no consulta el servidor completo.
- **HU06, vista previa:** en **Publicar**, usa una URL HTTPS accesible, revisa la imagen y el formulario, y confirma la publicación. La vista previa no sube el archivo ni garantiza que el enlace siga activo después.

Estas son instrucciones de ejecución y revisión que antes estaban en `COMO_PROBAR.txt` y el archivo `.bat`; quedan aquí para tener un solo punto de entrada.

## Pruebas y respaldo

Ejecuta desde la raíz:

```powershell
python -m unittest discover -s tests -v
```

GitHub Actions ejecuta las pruebas y comprobaciones de sintaxis en cada push o pull request a `main`; revisa el resultado en [Actions](https://github.com/Sam-4k-progamer/TravelSnap/actions).

Para crear una copia verificada de la base local:

```powershell
python backend/backup_database.py
```

El respaldo se guarda en `backups/`. Para recuperarlo y ver detalles de mantenimiento, consulta [`docs/MANTENIMIENTO.md`](docs/MANTENIMIENTO.md).

## Organización del equipo y ramas

Trabajamos Samuel Arias, Santiago Mejía, Juan Sebastián Molina y Andrés Velásquez. Usamos `main` para la versión estable y `develop` para integrar el trabajo antes de entregar. Para cada tarea creamos una rama desde `develop` con el número del issue y un nombre corto:

```text
feature/56-notificaciones
docs/57-sesiones-equipo
fix/numero-descripcion
```

Al terminar, abrimos un pull request hacia `develop`, revisamos que pase CI y luego integramos la versión aprobada en `main`. No abrimos ramas permanentes por integrante; cada rama de tarea se elimina después de integrarla.

Las historias de usuario, historias técnicas, criterios Gherkin, DoD, actas de Sprint Planning y bitácora de acuerdos están en [`docs/gestion-agil/`](docs/gestion-agil/). Los issues están en [GitHub Issues](https://github.com/Sam-4k-progamer/TravelSnap/issues).

## Siguiente alcance acordado

Queremos agregar notificaciones dentro de la aplicación cuando alguien nos siga, comente o dé like a una publicación nuestra. También acordamos reunirnos en sesiones de seguimiento para revisar avances, decidir prioridades y dejar acuerdos y responsables en la bitácora. Ambas historias quedan documentadas en [`06_HISTORIAS_DE_USUARIO.md`](docs/gestion-agil/06_HISTORIAS_DE_USUARIO.md).
