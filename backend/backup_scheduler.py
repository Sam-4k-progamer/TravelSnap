"""Genera respaldos SQLite verificados a intervalos configurables."""

from __future__ import annotations

import os
import time

try:
    from .backup_database import BACKUP_DIR, main
except ImportError:  # ejecución directa: python backend/backup_scheduler.py
    from backup_database import BACKUP_DIR, main

INTERVAL = max(3600, int(os.environ.get("TRAVELSNAP_BACKUP_INTERVAL_SECONDS", "86400")))
KEEP = max(1, int(os.environ.get("TRAVELSNAP_BACKUP_KEEP", "30")))


def prune_old_backups() -> None:
    backups = sorted(BACKUP_DIR.glob("travelsnap-*.sqlite3"), key=lambda path: path.stat().st_mtime, reverse=True)
    for old in backups[KEEP:]:
        old.unlink(missing_ok=True)
        BACKUP_DIR.joinpath(f"{old.stem}-uploads.zip").unlink(missing_ok=True)


def main_loop() -> None:
    while True:
        if main() == 0:
            prune_old_backups()
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main_loop()
