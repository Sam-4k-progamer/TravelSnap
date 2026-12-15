"""Crea una copia consistente de la base de datos SQLite local."""

import os
import sqlite3
import sys
import zipfile
from contextlib import closing
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(os.environ.get("TRAVELSNAP_DB_PATH", ROOT / "data" / "travelsnap.sqlite3"))
BACKUP_DIR = Path(os.environ.get("TRAVELSNAP_BACKUP_DIR", ROOT / "backups"))
UPLOAD_DIR = Path(os.environ.get("TRAVELSNAP_DATA_DIR", ROOT / "data")) / "uploads"


def main() -> int:
    if not SOURCE.is_file():
        print(f"No existe la base de datos: {SOURCE}", file=sys.stderr)
        return 1
    BACKUP_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().astimezone().strftime("%Y%m%d-%H%M%S")
    destination = BACKUP_DIR / f"travelsnap-{timestamp}.sqlite3"
    files_archive = BACKUP_DIR / f"travelsnap-{timestamp}-uploads.zip"
    try:
        with closing(sqlite3.connect(SOURCE)) as source, closing(sqlite3.connect(destination)) as target:
            source.backup(target)
            target.commit()
            result = target.execute("PRAGMA integrity_check").fetchone()[0]
            if result != "ok":
                raise sqlite3.DatabaseError(f"integrity_check: {result}")
        with zipfile.ZipFile(files_archive, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            if UPLOAD_DIR.is_dir():
                for image in UPLOAD_DIR.iterdir():
                    if image.is_file() and image.suffix.lower() in {".jpg", ".png", ".webp"}:
                        archive.write(image, arcname=image.name)
        with zipfile.ZipFile(files_archive) as archive:
            if archive.testzip() is not None:
                raise zipfile.BadZipFile("La verificación del respaldo de imágenes falló.")
    except Exception as error:
        destination.unlink(missing_ok=True)
        files_archive.unlink(missing_ok=True)
        print(f"No se pudo completar la copia: {error}", file=sys.stderr)
        return 1
    print(f"Copia verificada: {destination}")
    print(f"Fotos verificadas: {files_archive}")
    print("Para recuperarla, detén el servidor y sigue docs/MANTENIMIENTO.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
