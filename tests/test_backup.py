"""Verifica que la utilidad produce una copia SQLite íntegra."""

import sqlite3
import sys
import tempfile
import unittest
import zipfile
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend import backup_database
from backend import backup_scheduler


class DatabaseBackupTests(unittest.TestCase):
    def test_creates_integrity_checked_copy(self):
        with tempfile.TemporaryDirectory(prefix="travelsnap_backup_test_") as temp:
            root = Path(temp)
            source = root / "data" / "travelsnap.sqlite3"
            source.parent.mkdir()
            with closing(sqlite3.connect(source)) as db:
                db.execute("CREATE TABLE sample (value TEXT NOT NULL)")
                db.execute("INSERT INTO sample VALUES ('TravelSnap')")
                db.commit()
            backup_dir = root / "backups"
            uploads = root / "data" / "uploads"
            uploads.mkdir()
            (uploads / "photo.png").write_bytes(b"sample image data")
            with patch.object(backup_database, "SOURCE", source), patch.object(backup_database, "BACKUP_DIR", backup_dir), patch.object(backup_database, "UPLOAD_DIR", uploads):
                self.assertEqual(backup_database.main(), 0)
            copies = list(backup_dir.glob("travelsnap-*.sqlite3"))
            self.assertEqual(len(copies), 1)
            with closing(sqlite3.connect(copies[0])) as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                self.assertEqual(db.execute("SELECT value FROM sample").fetchone()[0], "TravelSnap")
            photo_archives = list(backup_dir.glob("travelsnap-*-uploads.zip"))
            self.assertEqual(len(photo_archives), 1)
            with zipfile.ZipFile(photo_archives[0]) as archive:
                self.assertEqual(archive.namelist(), ["photo.png"])

    def test_scheduler_prunes_backup_pairs_together(self):
        with tempfile.TemporaryDirectory() as temp:
            backup_dir = Path(temp)
            for index in range(3):
                database = backup_dir / f"travelsnap-2026121{index}-120000.sqlite3"
                photos = backup_dir / f"{database.stem}-uploads.zip"
                database.write_bytes(b"database")
                photos.write_bytes(b"photos")
            with patch.object(backup_scheduler, "BACKUP_DIR", backup_dir), patch.object(backup_scheduler, "KEEP", 1):
                backup_scheduler.prune_old_backups()
            self.assertEqual(len(list(backup_dir.glob("*.sqlite3"))), 1)
            self.assertEqual(len(list(backup_dir.glob("*-uploads.zip"))), 1)


if __name__ == "__main__":
    unittest.main()
