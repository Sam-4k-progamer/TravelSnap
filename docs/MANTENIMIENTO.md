# Operación local y mantenimiento

## Copia de seguridad y recuperación de SQLite

La base local está en `data/travelsnap.sqlite3` y las copias quedan en `backups/`; ambas carpetas están excluidas de Git porque pueden contener datos personales.

1. Ejecuta `python backend/backup_database.py` desde la carpeta raíz del proyecto.
2. Comprueba el mensaje `Copia verificada` y conserva la copia en otro disco o almacenamiento del equipo. Guardarla únicamente junto a la aplicación no protege contra pérdida del computador.
3. Para recuperar, detén TravelSnap con `Ctrl+C`. Renombra la base dañada como respaldo de diagnóstico, copia el archivo elegido desde `backups/` a `data/travelsnap.sqlite3` y conserva ese nombre exacto.
4. Inicia el servidor y confirma login, feed y creación/lectura de un comentario. No borres la copia recuperada hasta validar el resultado.

Al ejecutar `docker compose up`, el servicio `backup` genera cada 24 horas una copia SQLite verificada y un ZIP verificado con las imágenes subidas; conserva los 30 pares más recientes. Se puede cambiar con `TRAVELSNAP_BACKUP_INTERVAL_SECONDS` y `TRAVELSNAP_BACKUP_KEEP`. Las copias usan el volumen `travelsnap-backups`; configura una tarea de exportación a otra cuenta/disco para protegerse ante pérdida del hosting. Los archivos locales no están cifrados por la aplicación.

Para recuperar en Compose, detén la aplicación, elige un par de respaldos con el mismo sello de tiempo, copia la SQLite a `/app/data/travelsnap.sqlite3`, extrae el ZIP a `/app/data/uploads/`, valida `PRAGMA integrity_check` y vuelve a iniciar. Prueba el procedimiento periódicamente en un entorno aparte.

## Mantenimiento del proyecto

### Flujo por cambio

1. Registrar el error o mejora como issue con alcance, aceptación y prioridad. En Sprint Planning, asignar una persona responsable y dejar la tarea en el Sprint Backlog.
2. Crear una rama desde `develop`: `fix/<issue>-<nombre>`, `feature/<issue>-<nombre>` o `docs/<issue>-<nombre>`.
3. Antes de pedir revisión, ejecutar `python -m unittest discover -s tests -v`, `python -m py_compile backend/server.py backend/backup_database.py backend/backup_scheduler.py` y `node --check frontend/app.js`. El pull request debe pasar CI y explicar cómo revisar el cambio.
4. Actualizar README y documentos de arquitectura, API, requisitos, Gherkin o ER cuando cambie su contenido. Cerrar el issue solo cuando se cumplan sus criterios y quede enlazada la evidencia disponible.
5. Integrar cambios aprobados en `develop`. Llevar a `main` la versión que el equipo vaya a entregar y conservar el commit como punto de reversa.

### Revisiones y evolución

- Revisar dependencias externas al inicio de cada sprint y antes de una entrega. Ahora no hay paquetes externos de Python; sí dependemos de imágenes y Google Fonts alojadas por terceros.
- Antes de cambiar el esquema, guardar un respaldo, crear una migración SQL revisable y dejar documentado cómo volver al archivo anterior. `CREATE TABLE IF NOT EXISTS` sirve para inicializar tablas nuevas, no para migrar una tabla existente.
- En cada sprint, revisar issues abiertos, errores conocidos, enlaces de fotografías, resultado de CI y estado de respaldos. Registrar acuerdos y responsables en la bitácora o en el acta de sprint correspondiente.
- Para un fallo que afecte datos, detener el servidor, conservar una copia de diagnóstico, recuperar la última copia verificada y registrar causa y acciones de seguimiento en un issue.
- El Docker Compose deja preparado el proceso, healthcheck, logs rotativos y respaldo diario. Antes de uso público, falta configurar hosting, dominio/certificado, alertas externas, exportación externa de copias y una prueba completa de recuperación.
