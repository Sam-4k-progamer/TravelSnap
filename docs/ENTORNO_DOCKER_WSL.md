# Entorno de desarrollo con Docker en Linux o WSL

## Requisitos

- Linux con Docker Engine y el complemento `docker compose`, o Windows con WSL 2 y Docker Desktop con integración habilitada para la distribución Linux.
- Git instalado en el entorno Linux/WSL.
- Python 3.12 y Node.js 24 para ejecutar localmente las comprobaciones del código.
- Una copia del repositorio dentro del sistema de archivos Linux. En WSL es recomendable trabajar desde `~/TravelSnap` en vez de `/mnt/c` para mejorar el rendimiento de Docker.

En Windows comprueba que WSL 2 esté activo con `wsl --status`, instala una distribución Ubuntu si hace falta (`wsl --install -d Ubuntu`) y habilita la integración de esa distribución en Docker Desktop. Después abre Ubuntu desde el menú Inicio y ejecuta los siguientes comandos ahí.

## Preparar el proyecto

```bash
git clone https://github.com/Sam-4k-progamer/TravelSnap.git
cd TravelSnap
cp .env.example .env
nano .env
```

En `.env`, configura `TRAVELSNAP_ADMIN_EMAIL` y `TRAVELSNAP_ADMIN_PASSWORD` con valores propios. El ejemplo trae un texto de referencia, no una contraseña para producción. No subas `.env` a Git.

## Iniciar la aplicación

```bash
docker compose -f compose.yaml -f compose.dev.yaml up --build -d app
docker compose -f compose.yaml -f compose.dev.yaml ps
curl http://localhost:8000/api/health
```

La respuesta esperada del último comando es `{"status": "ok"}`. Abre <http://localhost:8000> en el navegador de Windows; Docker Desktop publica el puerto de WSL en el host.

El archivo `compose.dev.yaml` desactiva el requisito de cookie HTTPS para uso local y deja fuera el programador de respaldos. Los datos de prueba se conservan en un volumen de Docker.

## Ver logs y detener el entorno

```bash
docker compose -f compose.yaml -f compose.dev.yaml logs -f app
docker compose -f compose.yaml -f compose.dev.yaml down
```

`down` detiene y elimina los contenedores, pero conserva los volúmenes con la base de datos y las fotografías. No uses `down --volumes` salvo que quieras borrar esos datos.

## Validación automática

GitHub Actions corre Ruff para Python, ESLint para JavaScript, la suite de pruebas existente y una construcción Docker en cada push y pull request a `main` o `develop`. El workflow de GHCR publica la imagen al integrar en `main` o crear una etiqueta de versión.

Para ejecutar los linters localmente desde la raíz del repositorio:

```bash
python -m pip install ruff==0.17.7
ruff check backend tests
npx --yes eslint@10.16.0 --config eslint.config.mjs frontend/app.js frontend/admin.js
```
