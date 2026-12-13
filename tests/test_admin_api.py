"""Pruebas del panel de administrador."""

import unittest

from tests import test_api_core as core


class AdminApiTests(unittest.TestCase):
    setUpClass = classmethod(core.CoreApiIntegrationTests.setUpClass.__func__)
    tearDownClass = classmethod(core.CoreApiIntegrationTests.tearDownClass.__func__)
    req = classmethod(core.CoreApiIntegrationTests.req.__func__)
    register = core.CoreApiIntegrationTests.register

    def test_permissions_moderation_and_persistence(self):
        _, traveler = self.register("plain")
        self.assertEqual(self.req("/api/admin/overview", cookie=traveler)[0], 403)
        self.assertEqual(self.req("/api/posts/p1", "DELETE", cookie=traveler)[0], 404)
        status, data, admin = self.req("/api/login", "POST", {"email": core.server.ADMIN_EMAIL, "password": core.server.ADMIN_PASSWORD})
        self.assertEqual((status, data["user"]["role"]), (200, "admin"))
        post = {"image": "https://example.test/a.jpg", "title": "Editado", "description": "d", "city": "c", "country": "p"}
        self.assertEqual(self.req("/api/posts/p2", "PATCH", post, admin)[0], 200)
        self.assertEqual(self.req("/api/posts/p1", "DELETE", cookie=admin)[0], 200)
        self.assertEqual(self.req("/api/admin/users/seed_sofia", "DELETE", cookie=admin)[0], 200)
        core.server.init_db()  # un reinicio no debe restaurar lo eliminado
        overview = self.req("/api/admin/overview", cookie=admin)[1]
        self.assertEqual([p["id"] for p in overview["posts"]], ["p2"])
        self.assertNotIn("seed_sofia", [u["id"] for u in overview["users"]])
