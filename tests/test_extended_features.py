"""Pruebas unitarias y HTTP para paginación, perfiles, fotos y controles de acceso."""

import base64
import unittest
from urllib.request import urlopen

from tests import test_api_core as core


class ExtendedApiTests(unittest.TestCase):
    setUpClass = classmethod(core.CoreApiIntegrationTests.setUpClass.__func__)
    tearDownClass = classmethod(core.CoreApiIntegrationTests.tearDownClass.__func__)
    req = classmethod(core.CoreApiIntegrationTests.req.__func__)
    register = core.CoreApiIntegrationTests.register

    def test_feed_cursor_paginates_and_followed_authors_are_prioritized(self):
        _, cookie = self.register("pagination")
        status, _, _ = self.req("/api/follows/andresenruta", "POST", {}, cookie)
        self.assertEqual(status, 200)
        status, page1, _ = self.req("/api/posts?limit=1", cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual(page1["posts"][0]["id"], "p2")
        self.assertTrue(page1["next_cursor"])
        status, page2, _ = self.req(f"/api/posts?limit=1&cursor={page1['next_cursor']}", cookie=cookie)
        self.assertEqual(status, 200)
        self.assertNotEqual(page1["posts"][0]["id"], page2["posts"][0]["id"])

    def test_post_detail_and_public_profile_are_available(self):
        status, post_data, _ = self.req("/api/posts/p1")
        self.assertEqual(status, 200)
        self.assertEqual(post_data["post"]["handle"], "lucia.viaja")
        status, profile, _ = self.req("/api/users/lucia.viaja")
        self.assertEqual(status, 200)
        self.assertEqual(profile["profile"]["name"], "Lucía Fernández")
        self.assertIn("p1", [item["id"] for item in profile["posts"]])

    def test_profile_returns_live_post_follower_and_following_counts(self):
        traveler, cookie = self.register("socialstats")
        payload = {"image": "https://images.example.test/profile.jpg", "title": "Mi viaje", "description": "Una aventura", "city": "Cali", "country": "Colombia"}
        status, _, _ = self.req("/api/posts", "POST", payload, cookie)
        self.assertEqual(status, 201)
        follower, follower_cookie = self.register("profilefollower")
        status, _, _ = self.req(f"/api/follows/{traveler['handle']}", "POST", {}, follower_cookie)
        self.assertEqual(status, 200)
        status, _, _ = self.req("/api/follows/lucia.viaja", "POST", {}, cookie)
        self.assertEqual(status, 200)
        status, own_profile, _ = self.req("/api/me", cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual((own_profile["user"]["post_count"], own_profile["user"]["followers_count"], own_profile["user"]["following_count"]), (1, 1, 1))
        status, public_profile, _ = self.req(f"/api/users/{traveler['handle']}")
        self.assertEqual(status, 200)
        self.assertEqual((public_profile["profile"]["post_count"], public_profile["profile"]["followers_count"], public_profile["profile"]["following_count"]), (1, 1, 1))
        self.assertFalse(public_profile["profile"]["is_following"])
        status, followed_profile, _ = self.req(f"/api/users/{traveler['handle']}", cookie=follower_cookie)
        self.assertTrue(followed_profile["profile"]["is_following"])

    def test_discovery_search_categories_return_users_photos_trends_and_empty_videos(self):
        from urllib.parse import urlencode

        for kind, query, key in (("users", "lucia", "handle"), ("photos", "Cinque Terre", "title"), ("trends", "Italia", "country")):
            params = urlencode({"type": kind, "q": query})
            status, result, _ = self.req(f"/api/discover?{params}", cookie=self.register(f"discover{kind}")[1])
            self.assertEqual(status, 200)
            self.assertTrue(result["results"])
            self.assertIn("lucia" if kind == "users" else "Un rincón" if kind == "photos" else "Italia", result["results"][0][key])
        cookie = self.register("discovervideos")[1]
        status, result, _ = self.req("/api/discover?type=videos", cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual(result["results"], [])
        self.assertIn("todavía no tiene", result["message"])

    def test_post_can_be_shared_only_with_followed_accounts_and_creates_notification(self):
        sender, sender_cookie = self.register("sharesender")
        recipient, recipient_cookie = self.register("sharerecipient")
        status, created, _ = self.req("/api/posts", "POST", {"image": "https://images.example.test/share.jpg", "title": "Viaje", "description": "Una historia", "city": "Cali", "country": "Colombia"}, sender_cookie)
        self.assertEqual(status, 201)
        status, _, _ = self.req(f"/api/posts/{created['id']}/shares", "POST", {"recipient_ids": [recipient["id"]]}, sender_cookie)
        self.assertEqual(status, 403)
        status, following, _ = self.req("/api/following", cookie=sender_cookie)
        self.assertEqual(following["users"], [])
        status, _, _ = self.req(f"/api/follows/{recipient['handle']}", "POST", {}, sender_cookie)
        self.assertEqual(status, 200)
        status, following, _ = self.req("/api/following", cookie=sender_cookie)
        self.assertEqual(following["users"][0]["id"], recipient["id"])
        status, shared, _ = self.req(f"/api/posts/{created['id']}/shares", "POST", {"recipient_ids": [recipient["id"]]}, sender_cookie)
        self.assertEqual(status, 201)
        self.assertEqual(shared["shared_count"], 1)
        status, inbox, _ = self.req("/api/notifications", cookie=recipient_cookie)
        self.assertEqual(status, 200)
        share_notice = next(item for item in inbox["notifications"] if item["type"] == "share")
        self.assertEqual(share_notice["post_id"], created["id"])
        self.assertGreaterEqual(inbox["unread_count"], 1)
        status, _, _ = self.req(f"/api/notifications/{share_notice['id']}", "PATCH", {"read": True}, recipient_cookie)
        self.assertEqual(status, 200)

    def test_private_chats_show_messages_and_shared_posts_only_to_the_participants(self):
        sender, sender_cookie = self.register("chatowner")
        recipient, recipient_cookie = self.register("chatfriend")
        outsider, outsider_cookie = self.register("chatoutsider")
        self.assertEqual(self.req(f"/api/follows/{recipient['handle']}", "POST", {}, sender_cookie)[0], 200)
        status, created, _ = self.req("/api/posts", "POST", {"image": "https://images.example.test/chat.jpg", "title": "Foto compartida", "description": "Un destino", "city": "Cali", "country": "Colombia"}, sender_cookie)
        self.assertEqual(status, 201)
        status, shared, _ = self.req(f"/api/posts/{created['id']}/shares", "POST", {"recipient_ids": [recipient["id"]]}, sender_cookie)
        self.assertEqual(status, 201)
        status, following, _ = self.req("/api/chats", cookie=sender_cookie)
        self.assertEqual(status, 200)
        self.assertEqual(following["threads"][0]["handle"], recipient["handle"])
        self.assertEqual(following["threads"][0]["last_message"], "Publicación compartida")
        status, conversation, _ = self.req(f"/api/chats/{sender['handle']}/messages", cookie=recipient_cookie)
        self.assertEqual(status, 200)
        self.assertEqual(conversation["messages"][0]["post_id"], created["id"])
        status, sent, _ = self.req(f"/api/chats/{recipient['handle']}/messages", "POST", {"body": "¡Gracias por compartir!"}, sender_cookie)
        self.assertEqual(status, 201)
        status, conversation, _ = self.req(f"/api/chats/{sender['handle']}/messages", cookie=recipient_cookie)
        self.assertEqual(conversation["messages"][-1]["body"], "¡Gracias por compartir!")
        self.assertFalse(conversation["messages"][-1]["sent_by_me"])
        status, conversation, _ = self.req(f"/api/chats/{sender['handle']}/messages", cookie=outsider_cookie)
        self.assertEqual(status, 200)
        self.assertEqual(conversation["messages"], [])
        status, _, _ = self.req(f"/api/chats/{sender['handle']}/messages", "POST", {"body": "Hola desde otra cuenta"}, outsider_cookie)
        self.assertEqual(status, 201)
        status, outsider_conversation, _ = self.req(f"/api/chats/{outsider['handle']}/messages", cookie=sender_cookie)
        self.assertEqual(status, 200)
        self.assertEqual(outsider_conversation["messages"][0]["body"], "Hola desde otra cuenta")

    def test_profile_bio_and_avatar_can_be_updated_by_its_owner(self):
        user, cookie = self.register("profilefields")
        status, result, _ = self.req("/api/me", "PATCH", {"name": user["name"], "bio": "Viajo por Colombia", "avatar": "https://images.example.test/avatar.jpg"}, cookie)
        self.assertEqual(status, 200)
        self.assertEqual(result["user"]["bio"], "Viajo por Colombia")
        self.assertEqual(result["user"]["avatar"], "https://images.example.test/avatar.jpg")
        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jxK8AAAAASUVORK5CYII=")
        image_data = "data:image/png;base64," + base64.b64encode(png).decode()
        status, uploaded_profile, _ = self.req("/api/me", "PATCH", {"name": user["name"], "bio": "Viajo por Colombia", "avatar": result["user"]["avatar"], "avatar_data": image_data}, cookie)
        self.assertEqual(status, 200)
        self.assertRegex(uploaded_profile["user"]["avatar"], r"^/media/[a-f0-9]{40}\.png$")

    def test_upload_checks_image_signature_and_stores_outside_frontend(self):
        user, cookie = self.register("uploadimage")
        # PNG signature plus a valid one-pixel IHDR and a minimal payload for the storage boundary.
        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jxK8AAAAASUVORK5CYII=")
        encoded = "data:image/png;base64," + base64.b64encode(png).decode()
        payload = {"image": "", "image_data": encoded, "title": "Foto", "description": "Una imagen", "city": "Cali", "country": "Colombia"}
        status, created, _ = self.req("/api/posts", "POST", payload, cookie)
        self.assertEqual(status, 201)
        status, feed, _ = self.req("/api/posts", cookie=cookie)
        uploaded = next(item for item in feed["posts"] if item["id"] == created["id"])
        self.assertRegex(uploaded["image"], r"^/media/[a-f0-9]{40}\.png$")
        with urlopen(self.base + uploaded["image"], timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers.get_content_type(), "image/png")
        self.assertEqual(user["handle"], "traveleruploadimage")

    def test_cross_origin_writes_are_rejected(self):
        from urllib.error import HTTPError
        from urllib.request import Request, urlopen

        request = Request(self.base + "/api/register", data=b'{"name":"Test","email":"origin@example.test","password":"Password123!"}', headers={"Content-Type": "application/json", "Origin": "https://attacker.example"}, method="POST")
        try:
            urlopen(request, timeout=5)
        except HTTPError as error:
            self.assertEqual(error.code, 403)
        else:
            self.fail("La API aceptó una solicitud con origen externo.")

    def test_repeated_failed_logins_are_temporarily_limited(self):
        from backend import server

        ip = "127.0.0.1"
        server.LOGIN_ATTEMPTS.pop(ip, None)
        for _ in range(10):
            status, _, _ = self.req("/api/login", "POST", {"email": "missing@example.test", "password": "Password123!"})
            self.assertEqual(status, 401)
        self.assertEqual(self.req("/api/login", "POST", {"email": "missing@example.test", "password": "Password123!"})[0], 429)
        server.LOGIN_ATTEMPTS.pop(ip, None)

    def test_malformed_cursors_are_rejected(self):
        self.assertEqual(self.req("/api/posts?cursor=not-a-cursor")[0], 400)


if __name__ == "__main__":
    unittest.main()
