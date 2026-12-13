"""Pruebas unitarias de normalización, validación, cursores y sesión."""

import base64
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend import server


class UtilityUnitTests(unittest.TestCase):
    def test_search_normalization_ignores_case_and_accents(self):
        self.assertEqual(server.normalize_search("Bogotá Éxito"), "bogota exito")

    def test_image_urls_require_https_and_no_credentials(self):
        self.assertTrue(server.valid_image_url("https://images.example.test/photo.jpg"))
        self.assertFalse(server.valid_image_url("http://images.example.test/photo.jpg"))
        self.assertFalse(server.valid_image_url("https://user:pass@example.test/photo.jpg"))

    def test_feed_cursor_round_trip_and_reject_malformed_value(self):
        cursor = server.cursor_encode(1, "2026-12-13 12:00:00", "post-1")
        self.assertEqual(server.cursor_decode(cursor), (1, "2026-12-13 12:00:00", "post-1"))
        with self.assertRaises(ValueError):
            server.cursor_decode("bad")

    def test_upload_rejects_mismatched_mime_signature(self):
        encoded = "data:image/png;base64," + base64.b64encode(b"not a png").decode()
        with tempfile.TemporaryDirectory() as directory, patch.object(server, "DATA_DIR", Path(directory)):
            with self.assertRaises(ValueError):
                server.save_uploaded_image(encoded)
            self.assertFalse((Path(directory) / "uploads").exists())

    def test_secure_cookie_flag_is_enabled_for_production(self):
        with tempfile.TemporaryDirectory() as directory:
            old_data, old_db, old_secure = server.DATA_DIR, server.DB_PATH, server.COOKIE_SECURE
            try:
                server.DATA_DIR = Path(directory)
                server.DB_PATH = Path(directory) / "test.sqlite3"
                server.COOKIE_SECURE = True
                server.init_db()
                handler = server.TravelSnapHandler.__new__(server.TravelSnapHandler)
                with server.connect_db() as db:
                    cookie = handler.create_session(db, "seed_lucia")
                self.assertIn("Secure", cookie)
                self.assertIn("HttpOnly", cookie)
                self.assertIn("SameSite=Strict", cookie)
            finally:
                server.DATA_DIR, server.DB_PATH, server.COOKIE_SECURE = old_data, old_db, old_secure


if __name__ == "__main__":
    unittest.main()
