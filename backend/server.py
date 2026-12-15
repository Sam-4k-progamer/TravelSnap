"""TravelSnap demo server: static frontend, JSON API, and SQLite storage."""

from __future__ import annotations

import hashlib
import hmac
import base64
import binascii
import json
import logging
from logging.handlers import RotatingFileHandler
import os
import re
import secrets
import sqlite3
import struct
import threading
import time
import unicodedata
from contextlib import contextmanager
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

BACKEND_DIR = Path(__file__).resolve().parent
ROOT = BACKEND_DIR.parent
FRONTEND_DIR = ROOT / "frontend"
DATA_DIR = Path(os.environ.get("TRAVELSNAP_DATA_DIR", ROOT / "data")).resolve()
DB_PATH = Path(os.environ.get("TRAVELSNAP_DB_PATH", DATA_DIR / "travelsnap.sqlite3")).resolve()
HOST = os.environ.get("TRAVELSNAP_HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", os.environ.get("TRAVELSNAP_PORT", "8000")))
SESSION_COOKIE = "travelsnap_session"
SESSION_TTL = 60 * 60 * 24 * 14
PASSWORD_ROUNDS = 310_000
MAX_BODY = 36 * 1024 * 1024
PAGE_SIZE = 20
MAX_UPLOAD_BYTES = 5 * 1024 * 1024
COOKIE_SECURE = os.environ.get("TRAVELSNAP_COOKIE_SECURE", "").lower() in {"1", "true", "yes"} or os.environ.get("TRAVELSNAP_ENV", "").lower() == "production"
LOGIN_ATTEMPTS: dict[str, list[float]] = {}
LOGIN_LOCK = threading.Lock()
# Cuenta administradora inicial (solo se crea si no existe ningún administrador).
ADMIN_EMAIL = os.environ.get("TRAVELSNAP_ADMIN_EMAIL", "admin@travelsnap.demo").strip().lower()
ADMIN_PASSWORD = os.environ.get("TRAVELSNAP_ADMIN_PASSWORD", "Admin12345!")


def normalize_search(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value)
    return "".join(char for char in decomposed if not unicodedata.combining(char)).casefold()

@contextmanager
def connect_db():
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 10000")
    connection.create_function("travelsnap_normalize", 1, normalize_search, deterministic=True)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    schema = (BACKEND_DIR / "database.sql").read_text(encoding="utf-8")
    with connect_db() as db:
        db.executescript(schema)
        comment_columns = {row["name"] for row in db.execute("PRAGMA table_info(comments)")}
        if "request_key" not in comment_columns:
            db.execute("ALTER TABLE comments ADD COLUMN request_key TEXT")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS comments_user_request ON comments(user_id,request_key) WHERE request_key IS NOT NULL")
        db.execute("CREATE INDEX IF NOT EXISTS posts_feed_cursor ON posts(created_at DESC,id DESC)")
        db.execute("CREATE INDEX IF NOT EXISTS posts_by_user_cursor ON posts(user_id,created_at DESC,id DESC)")
        db.execute("CREATE INDEX IF NOT EXISTS follows_by_follower ON follows(follower_id,followed_id)")
        db.execute("CREATE INDEX IF NOT EXISTS comments_by_post ON comments(post_id,created_at,id)")
        db.execute("DELETE FROM sessions WHERE expires_at < ?", (int(time.time()),))
        user_columns = {row["name"] for row in db.execute("PRAGMA table_info(users)")}
        if "role" not in user_columns:
            db.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'")
        if "bio" not in user_columns:
            db.execute("ALTER TABLE users ADD COLUMN bio TEXT NOT NULL DEFAULT ''")
        ensure_admin(db)
        db.execute("""INSERT OR IGNORE INTO messages(id,sender_id,recipient_id,post_id,created_at,read_at)
            SELECT 'share_' || id,sender_id,recipient_id,post_id,created_at,read_at FROM post_shares""")


def ensure_admin(db: sqlite3.Connection) -> None:
    if db.execute("SELECT 1 FROM users WHERE role='admin'").fetchone():
        return
    if db.execute("SELECT 1 FROM users WHERE email=?", (ADMIN_EMAIL,)).fetchone():
        print(f"Aviso: {ADMIN_EMAIL} ya es una cuenta normal; define TRAVELSNAP_ADMIN_EMAIL con otro correo.")
        return
    handle = "admin"
    while db.execute("SELECT 1 FROM users WHERE handle=?", (handle,)).fetchone():
        handle += "_ts"
    salt, password_hash = hash_password(ADMIN_PASSWORD)
    db.execute("INSERT INTO users(id,name,email,handle,password_salt,password_hash,role) VALUES(?,?,?,?,?,?,'admin')",
               (secrets.token_hex(16), "Administrador", ADMIN_EMAIL, handle, salt, password_hash))


def user_payload(db: sqlite3.Connection, row: sqlite3.Row) -> dict:
    user_id = row["id"]
    return {
        "id": user_id, "name": row["name"], "email": row["email"], "handle": row["handle"],
        "avatar": row["avatar"], "bio": row["bio"], "role": row["role"],
        "post_count": db.execute("SELECT COUNT(*) FROM posts WHERE user_id=?", (user_id,)).fetchone()[0],
        "followers_count": db.execute("SELECT COUNT(*) FROM follows WHERE followed_id=?", (user_id,)).fetchone()[0],
        "following_count": db.execute("SELECT COUNT(*) FROM follows WHERE follower_id=?", (user_id,)).fetchone()[0],
    }


def save_uploaded_image(value: object) -> str:
    """Decode a bounded base64 image, verify its signature, then store it outside Git."""
    if not isinstance(value, str) or len(value) > (MAX_UPLOAD_BYTES * 4 // 3 + 256):
        raise ValueError("La imagen supera el límite de 5 MB.")
    match = re.fullmatch(r"data:image/(jpeg|png|webp);base64,([A-Za-z0-9+/=]+)", value)
    if not match:
        raise ValueError("Usa una imagen PNG, JPG o WebP válida.")
    ext = {"jpeg": ".jpg", "png": ".png", "webp": ".webp"}[match.group(1)]
    try:
        raw = base64.b64decode(match.group(2), validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("El archivo de imagen no es válido.")
    if not raw or len(raw) > MAX_UPLOAD_BYTES:
        raise ValueError("La imagen supera el límite de 5 MB.")
    signatures = {".jpg": raw.startswith(b"\xff\xd8\xff"), ".png": raw.startswith(b"\x89PNG\r\n\x1a\n"), ".webp": raw.startswith(b"RIFF") and raw[8:12] == b"WEBP"}
    if not signatures[ext] or not safe_image_dimensions(ext, raw):
        raise ValueError("El contenido del archivo no coincide con su formato.")
    upload_dir = DATA_DIR / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    filename = secrets.token_hex(20) + ext
    (upload_dir / filename).write_bytes(raw)
    return f"/media/{filename}"


def safe_image_dimensions(ext: str, raw: bytes) -> bool:
    """Require readable dimensions and cap decoded images to avoid pixel bombs."""
    width = height = 0
    if ext == ".png" and len(raw) >= 33 and raw[12:16] == b"IHDR":
        width, height = struct.unpack(">II", raw[16:24])
    elif ext == ".jpg" and raw.endswith(b"\xff\xd9"):
        offset = 2
        start_of_frame = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
        while offset + 4 < len(raw):
            if raw[offset] != 0xFF:
                offset += 1
                continue
            while offset < len(raw) and raw[offset] == 0xFF:
                offset += 1
            if offset >= len(raw):
                break
            marker = raw[offset]
            offset += 1
            if marker in {0xD8, 0xD9} or 0xD0 <= marker <= 0xD7:
                continue
            if offset + 2 > len(raw):
                break
            length = int.from_bytes(raw[offset:offset + 2], "big")
            if length < 2 or offset + length > len(raw):
                break
            if marker in start_of_frame and length >= 7:
                height = int.from_bytes(raw[offset + 3:offset + 5], "big")
                width = int.from_bytes(raw[offset + 5:offset + 7], "big")
                break
            if marker == 0xDA:
                break
            offset += length
    elif ext == ".webp" and len(raw) >= 30 and int.from_bytes(raw[4:8], "little") + 8 <= len(raw):
        offset = 12
        while offset + 8 <= len(raw):
            kind = raw[offset:offset + 4]
            length = int.from_bytes(raw[offset + 4:offset + 8], "little")
            start = offset + 8
            if start + length > len(raw):
                break
            if kind == b"VP8X" and length >= 10:
                width = 1 + int.from_bytes(raw[start + 4:start + 7], "little")
                height = 1 + int.from_bytes(raw[start + 7:start + 10], "little")
            elif kind == b"VP8L" and length >= 5 and raw[start] == 0x2F:
                bits = int.from_bytes(raw[start + 1:start + 5], "little")
                width = 1 + (bits & 0x3FFF)
                height = 1 + ((bits >> 14) & 0x3FFF)
            elif kind == b"VP8 " and length >= 10 and raw[start + 3:start + 6] == b"\x9d\x01\x2a":
                width = int.from_bytes(raw[start + 6:start + 8], "little") & 0x3FFF
                height = int.from_bytes(raw[start + 8:start + 10], "little") & 0x3FFF
            if width and height:
                break
            offset = start + length + (length & 1)
    return 0 < width <= 12000 and 0 < height <= 12000 and width * height <= 40_000_000


def valid_image_reference(value: object) -> bool:
    if valid_image_url(value):
        return True
    return isinstance(value, str) and bool(re.fullmatch(r"/media/[a-f0-9]{40}\.(?:jpg|png|webp)", value))


def cursor_encode(priority: int, created_at: str, post_id: str) -> str:
    raw = json.dumps([priority, created_at, post_id], separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def cursor_decode(value: str) -> tuple[int, str, str]:
    try:
        raw = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
        priority, created_at, post_id = json.loads(raw)
        if priority not in (0, 1) or not isinstance(created_at, str) or not isinstance(post_id, str):
            raise ValueError
        return priority, created_at, post_id
    except (ValueError, TypeError, json.JSONDecodeError, binascii.Error):
        raise ValueError("Cursor de paginación inválido.")


def configure_logging() -> None:
    log_dir = ROOT / "logs"
    log_dir.mkdir(exist_ok=True)
    handler = RotatingFileHandler(log_dir / "travelsnap.log", maxBytes=2_000_000, backupCount=5, encoding="utf-8")
    logging.basicConfig(level=logging.INFO, handlers=[handler, logging.StreamHandler()], format="%(asctime)s %(levelname)s %(message)s")


def delete_upload_if_unused(value: str) -> None:
    if not isinstance(value, str) or not re.fullmatch(r"/media/[a-f0-9]{40}\.(?:jpg|png|webp)", value):
        return
    with connect_db() as db:
        used = db.execute("""SELECT 1 FROM posts WHERE image_url=?
            UNION SELECT 1 FROM post_images WHERE image_url=?
            UNION SELECT 1 FROM users WHERE avatar=? LIMIT 1""", (value, value, value)).fetchone()
    if not used:
        (DATA_DIR / "uploads" / Path(value).name).unlink(missing_ok=True)


def post_image_list(db: sqlite3.Connection, post_id: str, primary_image: str) -> list[str]:
    extras = db.execute("SELECT image_url FROM post_images WHERE post_id=? ORDER BY position", (post_id,)).fetchall()
    return [primary_image, *(row["image_url"] for row in extras)]


def add_notification(db: sqlite3.Connection, recipient_id: str, actor_id: str, kind: str, post_id: str | None = None) -> None:
    if recipient_id == actor_id:
        return
    db.execute(
        "INSERT INTO notifications(id,recipient_id,actor_id,post_id,type) VALUES(?,?,?,?,?)",
        (secrets.token_hex(12), recipient_id, actor_id, post_id, kind),
    )


def hash_password(password: str, salt: bytes | None = None) -> tuple[bytes, bytes]:
    salt = salt or secrets.token_bytes(16)
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ROUNDS)
    return salt, hashed


def valid_image_url(value: object) -> bool:
    if not isinstance(value, str) or not value or len(value) > 2048 or any(char.isspace() for char in value):
        return False
    try:
        parsed = urlparse(value)
        return parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username and not parsed.password
    except ValueError:
        return False


class TravelSnapHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' https: data: blob:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")
        super().end_headers()

    def safe_write_origin(self) -> bool:
        origin = self.headers.get("Origin")
        fetch_site = self.headers.get("Sec-Fetch-Site", "").lower()
        if fetch_site == "cross-site":
            return False
        if origin:
            return urlparse(origin).netloc.lower() == self.headers.get("Host", "").lower()
        return True

    def login_rate_limited(self) -> bool:
        now = time.time()
        key = self.client_address[0]
        with LOGIN_LOCK:
            attempts = [stamp for stamp in LOGIN_ATTEMPTS.get(key, []) if now - stamp < 60]
            LOGIN_ATTEMPTS[key] = attempts
            return len(attempts) >= 10

    def record_login_failure(self, failed: bool) -> None:
        key = self.client_address[0]
        with LOGIN_LOCK:
            if failed:
                LOGIN_ATTEMPTS.setdefault(key, []).append(time.time())
            else:
                LOGIN_ATTEMPTS.pop(key, None)

    def send_json(self, status: int, data: object, extra_headers: list[tuple[str, str]] | None = None):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for name, value in extra_headers:
                self.send_header(name, value)
        self.end_headers()
        self.wfile.write(raw)

    def read_json(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ValueError("Solicitud no válida.")
        if length <= 0 or length > MAX_BODY:
            raise ValueError("El formulario está vacío o es demasiado grande.")
        try:
            payload = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise ValueError("Formato de solicitud no válido.")
        if not isinstance(payload, dict):
            raise ValueError("Formato de solicitud no válido.")
        return payload

    def cookie_token(self) -> str | None:
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
            morsel = cookie.get(SESSION_COOKIE)
            return morsel.value if morsel else None
        except Exception:
            return None

    def current_user(self, db: sqlite3.Connection) -> sqlite3.Row | None:
        token = self.cookie_token()
        if not token:
            return None
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        return db.execute(
            """SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id
               WHERE s.token_hash=? AND s.expires_at>?""",
            (digest, int(time.time())),
        ).fetchone()

    def require_user(self, db: sqlite3.Connection) -> sqlite3.Row | None:
        user = self.current_user(db)
        if user is None:
            self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "Inicia sesión para continuar."})
        return user

    def require_admin(self, db: sqlite3.Connection) -> sqlite3.Row | None:
        user = self.require_user(db)
        if user is not None and user["role"] != "admin":
            self.send_json(HTTPStatus.FORBIDDEN, {"error": "No tienes permisos de administrador."})
            return None
        return user

    def create_session(self, db: sqlite3.Connection, user_id: str) -> str:
        db.execute("DELETE FROM sessions WHERE expires_at < ?", (int(time.time()),))
        token = secrets.token_urlsafe(32)
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        db.execute("INSERT INTO sessions(token_hash,user_id,expires_at) VALUES(?,?,?)", (digest, user_id, int(time.time()) + SESSION_TTL))
        secure = "; Secure" if COOKIE_SECURE else ""
        return f"{SESSION_COOKIE}={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age={SESSION_TTL}{secure}"

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/media/"):
            filename = path.removeprefix("/media/")
            if not re.fullmatch(r"[a-f0-9]{40}\.(?:jpg|png|webp)", filename):
                return self.send_error(HTTPStatus.NOT_FOUND)
            file_path = DATA_DIR / "uploads" / filename
            try:
                raw = file_path.read_bytes()
            except OSError:
                return self.send_error(HTTPStatus.NOT_FOUND)
            content_type = {".jpg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}.get(file_path.suffix, "application/octet-stream")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "public, max-age=86400, immutable")
            self.end_headers()
            self.wfile.write(raw)
            return
        if not path.startswith("/api/"):
            public_files = {"/", "/index.html", "/app.js", "/admin.js", "/styles.css", "/admin.css", "/travel-loader-rider.png"}
            if path not in public_files:
                return self.send_error(HTTPStatus.NOT_FOUND)
            self.path = "/index.html" if path == "/" else path
            return super().do_GET()
        with connect_db() as db:
            if path == "/api/health":
                db.execute("SELECT 1").fetchone()
                return self.send_json(HTTPStatus.OK, {"status": "ok"})
            if path == "/api/me":
                user = self.current_user(db)
                if user is None:
                    return self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "No hay una sesión activa."})
                return self.send_json(HTTPStatus.OK, {"user": user_payload(db, user)})
            if path == "/api/admin/overview":
                if self.require_admin(db) is None:
                    return
                def fetch(sql):
                    return [dict(row) for row in db.execute(sql)]
                return self.send_json(HTTPStatus.OK, {
                    "users": fetch("""SELECT u.id,u.name,u.email,u.handle,u.role,
                        (SELECT COUNT(*) FROM posts p WHERE p.user_id=u.id) AS posts
                        FROM users u ORDER BY u.name COLLATE NOCASE"""),
                    "posts": fetch("""SELECT p.id,p.image_url AS image,p.title,p.description,p.city,p.country,
                        p.likes_count AS likes,u.name,u.handle FROM posts p JOIN users u ON u.id=p.user_id
                        ORDER BY p.created_at DESC,p.id"""),
                    "comments": fetch("""SELECT c.id,c.body,u.name,u.handle,p.title AS post_title
                        FROM comments c JOIN users u ON u.id=c.user_id JOIN posts p ON p.id=c.post_id
                        ORDER BY c.created_at DESC,c.id""")})
            if path == "/api/notifications":
                user = self.require_user(db)
                if user is None:
                    return
                rows = db.execute("""SELECT * FROM (
                    SELECT n.id,n.type,n.created_at,n.read_at,n.post_id,
                        actor.name AS actor_name,actor.handle AS actor_handle,actor.avatar AS actor_avatar,p.title AS post_title
                    FROM notifications n JOIN users actor ON actor.id=n.actor_id
                    LEFT JOIN posts p ON p.id=n.post_id WHERE n.recipient_id=?
                    UNION ALL
                    SELECT 'share_' || s.id AS id,'share' AS type,s.created_at,s.read_at,s.post_id,
                        actor.name AS actor_name,actor.handle AS actor_handle,actor.avatar AS actor_avatar,p.title AS post_title
                    FROM post_shares s JOIN users actor ON actor.id=s.sender_id
                    JOIN posts p ON p.id=s.post_id WHERE s.recipient_id=?
                ) ORDER BY created_at DESC,id DESC LIMIT 100""", (user["id"], user["id"])).fetchall()
                unread = db.execute("""SELECT
                    (SELECT COUNT(*) FROM notifications WHERE recipient_id=? AND read_at IS NULL) +
                    (SELECT COUNT(*) FROM post_shares WHERE recipient_id=? AND read_at IS NULL)""", (user["id"], user["id"])).fetchone()[0]
                return self.send_json(HTTPStatus.OK, {"notifications": [dict(row) for row in rows], "unread_count": unread})
            if path == "/api/discover":
                user = self.require_user(db)
                if user is None:
                    return
                query = parse_qs(parsed.query).get("q", [""])[0].strip()
                kind = parse_qs(parsed.query).get("type", ["trends"])[0]
                if len(query) > 80 or kind not in {"trends", "videos", "users", "photos"}:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisa el tipo y el texto de búsqueda."})
                escaped = normalize_search(query).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
                pattern = f"%{escaped}%"
                if kind == "videos":
                    return self.send_json(HTTPStatus.OK, {"type": kind, "results": [], "message": "TravelSnap todavía no tiene publicaciones de video; por ahora puedes descubrir fotos."})
                if kind == "users":
                    rows = db.execute("""SELECT u.id,u.name,u.handle,u.avatar,u.bio,
                        (SELECT COUNT(*) FROM posts p WHERE p.user_id=u.id) AS post_count,
                        (SELECT COUNT(*) FROM follows f WHERE f.followed_id=u.id) AS followers_count
                        FROM users u WHERE u.role<>'admin' AND (?='' OR travelsnap_normalize(u.name) LIKE ? ESCAPE '\\' OR travelsnap_normalize(u.handle) LIKE ? ESCAPE '\\')
                        ORDER BY followers_count DESC,u.name COLLATE NOCASE LIMIT 40""", (query, pattern, pattern)).fetchall()
                    return self.send_json(HTTPStatus.OK, {"type": kind, "results": [dict(row) for row in rows]})
                if kind == "trends":
                    rows = db.execute("""SELECT p.city,p.country,COUNT(*) AS post_count,COALESCE(SUM(p.likes_count),0) AS likes
                        FROM posts p WHERE (?='' OR travelsnap_normalize(p.city) LIKE ? ESCAPE '\\' OR travelsnap_normalize(p.country) LIKE ? ESCAPE '\\')
                        GROUP BY p.city,p.country ORDER BY post_count DESC,likes DESC,p.country,p.city LIMIT 20""", (query, pattern, pattern)).fetchall()
                    return self.send_json(HTTPStatus.OK, {"type": kind, "results": [dict(row) for row in rows]})
                sql = """SELECT p.*,u.name,u.handle,u.avatar,u.bio,
                    CASE WHEN l.user_id IS NULL THEN 0 ELSE 1 END AS liked_by_me,
                    CASE WHEN p.user_id=? THEN 1 ELSE 0 END AS owned_by_me,
                    (SELECT COUNT(*) FROM comments c WHERE c.post_id=p.id) AS comment_count
                    FROM posts p JOIN users u ON u.id=p.user_id
                    LEFT JOIN likes l ON l.post_id=p.id AND l.user_id=?
                    WHERE (?='' OR travelsnap_normalize(p.city) LIKE ? ESCAPE '\\'
                        OR travelsnap_normalize(p.country) LIKE ? ESCAPE '\\'
                        OR travelsnap_normalize(p.title) LIKE ? ESCAPE '\\'
                        OR travelsnap_normalize(p.description) LIKE ? ESCAPE '\\')
                    ORDER BY p.created_at DESC,p.id DESC LIMIT 40"""
                rows = db.execute(sql, (user["id"], user["id"], query, pattern, pattern, pattern, pattern)).fetchall()
                results = [{"id": r["id"], "name": r["name"], "handle": r["handle"], "avatar": r["avatar"], "image": r["image_url"], "images": post_image_list(db, r["id"], r["image_url"]), "title": r["title"], "description": r["description"], "city": r["city"], "country": r["country"], "likes": r["likes_count"], "comment_count": r["comment_count"], "liked": bool(r["liked_by_me"]), "owner": "me" if r["owned_by_me"] else r["user_id"], "date": r["display_date"]} for r in rows]
                return self.send_json(HTTPStatus.OK, {"type": kind, "results": results})
            if path == "/api/following":
                user = self.require_user(db)
                if user is None:
                    return
                rows = db.execute("""SELECT u.id,u.name,u.handle,u.avatar FROM follows f
                    JOIN users u ON u.id=f.followed_id WHERE f.follower_id=? AND u.role<>'admin'
                    ORDER BY u.name COLLATE NOCASE""", (user["id"],)).fetchall()
                return self.send_json(HTTPStatus.OK, {"users": [dict(row) for row in rows]})
            if path == "/api/chats":
                user = self.require_user(db)
                if user is None:
                    return
                rows = db.execute("""SELECT u.id,u.name,u.handle,u.avatar,
                    (SELECT COUNT(*) FROM messages m WHERE m.sender_id=u.id AND m.recipient_id=? AND m.read_at IS NULL) AS unread_count,
                    (SELECT MAX(m.created_at) FROM messages m WHERE (m.sender_id=? AND m.recipient_id=u.id) OR (m.sender_id=u.id AND m.recipient_id=?)) AS last_message_at,
                    (SELECT CASE WHEN m.post_id IS NOT NULL THEN 'Publicación compartida' ELSE m.body END
                        FROM messages m WHERE (m.sender_id=? AND m.recipient_id=u.id) OR (m.sender_id=u.id AND m.recipient_id=?)
                        ORDER BY m.created_at DESC,m.rowid DESC LIMIT 1) AS last_message
                    FROM users u WHERE u.id<>? AND u.role<>'admin' AND (
                        EXISTS(SELECT 1 FROM follows f WHERE f.follower_id=? AND f.followed_id=u.id)
                        OR EXISTS(SELECT 1 FROM follows f WHERE f.follower_id=u.id AND f.followed_id=?)
                        OR EXISTS(SELECT 1 FROM messages m WHERE (m.sender_id=? AND m.recipient_id=u.id) OR (m.sender_id=u.id AND m.recipient_id=?)))
                    ORDER BY last_message_at IS NULL,last_message_at DESC,u.name COLLATE NOCASE""",
                    (user["id"], user["id"], user["id"], user["id"], user["id"], user["id"], user["id"], user["id"], user["id"], user["id"])).fetchall()
                return self.send_json(HTTPStatus.OK, {"threads": [dict(row) for row in rows], "unread_count": sum(row["unread_count"] for row in rows)})
            if path.startswith("/api/chats/") and path.endswith("/messages"):
                user = self.require_user(db)
                if user is None:
                    return
                handle = path[len("/api/chats/"):-len("/messages")].strip("/")
                peer = db.execute("SELECT id,name,handle,avatar FROM users WHERE handle=? COLLATE NOCASE AND role<>'admin'", (handle,)).fetchone()
                if peer is None:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No encontramos esa cuenta."})
                if peer["id"] == user["id"]:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "No puedes abrir un chat contigo mismo."})
                db.execute("UPDATE messages SET read_at=COALESCE(read_at,datetime('now')) WHERE sender_id=? AND recipient_id=? AND read_at IS NULL", (peer["id"], user["id"]))
                rows = db.execute("""SELECT m.id,m.sender_id,m.recipient_id,m.body,m.post_id,m.created_at,m.read_at,
                    sender.name AS sender_name,sender.handle AS sender_handle,p.title AS post_title,p.image_url AS post_image
                    FROM messages m JOIN users sender ON sender.id=m.sender_id LEFT JOIN posts p ON p.id=m.post_id
                    WHERE (m.sender_id=? AND m.recipient_id=?) OR (m.sender_id=? AND m.recipient_id=?)
                    ORDER BY m.created_at,m.rowid LIMIT 500""", (user["id"], peer["id"], peer["id"], user["id"])).fetchall()
                db.commit()
                return self.send_json(HTTPStatus.OK, {"peer": dict(peer), "messages": [dict(row) | {"sent_by_me": row["sender_id"] == user["id"]} for row in rows]})
            if path == "/api/posts":
                user = self.current_user(db)
                query = parse_qs(parsed.query).get("q", [""])[0].strip()
                if len(query) > 80:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "La búsqueda debe tener máximo 80 caracteres."})
                raw_limit = parse_qs(parsed.query).get("limit", [str(PAGE_SIZE)])[0]
                try:
                    limit = max(1, min(50, int(raw_limit)))
                except ValueError:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "El límite de página no es válido."})
                try:
                    cursor_value = parse_qs(parsed.query).get("cursor", [None])[0]
                    if cursor_value is not None and len(cursor_value) > 256:
                        raise ValueError("Cursor de paginación inválido.")
                    cursor = cursor_decode(cursor_value) if cursor_value is not None else None
                except ValueError as error:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
                sql = """SELECT p.*,u.name,u.handle,u.avatar,u.bio,
                    CASE WHEN l.user_id IS NULL THEN 0 ELSE 1 END AS liked_by_me,
                    CASE WHEN p.user_id=? THEN 1 ELSE 0 END AS owned_by_me,
                    CASE WHEN f.followed_id IS NULL THEN 1 ELSE 0 END AS feed_priority,
                    (SELECT COUNT(*) FROM comments c WHERE c.post_id=p.id) AS comment_count
                    FROM posts p JOIN users u ON u.id=p.user_id
                    LEFT JOIN likes l ON l.post_id=p.id AND l.user_id=?
                    LEFT JOIN follows f ON f.followed_id=p.user_id AND f.follower_id=?
                    """
                params: list[object] = [user["id"] if user else "", user["id"] if user else "", user["id"] if user else ""]
                if query:
                    escaped = normalize_search(query).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
                    pattern = f"%{escaped}%"
                    sql += """WHERE (travelsnap_normalize(p.city) LIKE ? ESCAPE '\\'
                        OR travelsnap_normalize(p.country) LIKE ? ESCAPE '\\'
                        OR travelsnap_normalize(p.title) LIKE ? ESCAPE '\\'
                        OR travelsnap_normalize(p.description) LIKE ? ESCAPE '\\')
                        """
                    params.extend([pattern] * 4)
                if cursor:
                    priority, created_at, post_id = cursor
                    sql += " AND (" if "WHERE" in sql else " WHERE ("
                    sql += "(CASE WHEN f.followed_id IS NULL THEN 1 ELSE 0 END)>? OR ((CASE WHEN f.followed_id IS NULL THEN 1 ELSE 0 END)=? AND (p.created_at<? OR (p.created_at=? AND p.id<?)))"
                    sql += ")"
                    params.extend([priority, priority, created_at, created_at, post_id])
                rows = db.execute(sql + " ORDER BY feed_priority ASC,p.created_at DESC,p.id DESC LIMIT ?", [*params, limit + 1]).fetchall()
                has_more = len(rows) > limit
                rows = rows[:limit]
                posts = [{"id": r["id"], "name": r["name"], "handle": r["handle"], "avatar": r["avatar"],
                          "image": r["image_url"], "images": post_image_list(db, r["id"], r["image_url"]), "title": r["title"], "description": r["description"],
                          "city": r["city"], "country": r["country"], "likes": r["likes_count"],
                          "liked": bool(r["liked_by_me"]), "owner": "me" if r["owned_by_me"] else r["user_id"],
                          "date": r["display_date"], "bio": r["bio"], "comment_count": r["comment_count"]} for r in rows]
                next_cursor = cursor_encode(rows[-1]["feed_priority"], rows[-1]["created_at"], rows[-1]["id"]) if has_more and rows else None
                return self.send_json(HTTPStatus.OK, {"posts": posts, "next_cursor": next_cursor})
            if path.startswith("/api/posts/") and path.count("/") == 3 and not path.endswith("/comments") and not path.endswith("/likes"):
                post_id = path.removeprefix("/api/posts/").strip("/")
                viewer = self.current_user(db)
                viewer_id = viewer["id"] if viewer else ""
                row = db.execute("""SELECT p.*,u.name,u.handle,u.avatar,
                    CASE WHEN l.user_id IS NULL THEN 0 ELSE 1 END AS liked_by_me,
                    CASE WHEN p.user_id=? THEN 1 ELSE 0 END AS owned_by_me
                    FROM posts p JOIN users u ON u.id=p.user_id LEFT JOIN likes l ON l.post_id=p.id AND l.user_id=?
                    WHERE p.id=?""", (viewer_id, viewer_id, post_id)).fetchone()
                if row is None:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "La publicación no existe."})
                post = {"id": row["id"], "name": row["name"], "handle": row["handle"], "avatar": row["avatar"], "image": row["image_url"], "images": post_image_list(db, row["id"], row["image_url"]), "title": row["title"], "description": row["description"], "city": row["city"], "country": row["country"], "likes": row["likes_count"], "liked": bool(row["liked_by_me"]), "owner": "me" if row["owned_by_me"] else row["user_id"], "date": row["display_date"]}
                comments = db.execute("SELECT COUNT(*) FROM comments WHERE post_id=?", (post_id,)).fetchone()[0]
                return self.send_json(HTTPStatus.OK, {"post": post, "comment_count": comments})
            if path.startswith("/api/users/") and path.endswith(("/followers", "/following")):
                parts = path.removeprefix("/api/users/").strip("/").split("/")
                if len(parts) != 2 or parts[1] not in {"followers", "following"}:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No encontramos esa lista."})
                profile = db.execute("SELECT id FROM users WHERE handle=? COLLATE NOCASE AND role<>'admin'", (parts[0],)).fetchone()
                if profile is None:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No encontramos ese perfil."})
                if parts[1] == "followers":
                    rows = db.execute("""SELECT u.id,u.name,u.handle,u.avatar FROM follows f
                        JOIN users u ON u.id=f.follower_id WHERE f.followed_id=? AND u.role<>'admin'
                        ORDER BY u.name COLLATE NOCASE""", (profile["id"],)).fetchall()
                else:
                    rows = db.execute("""SELECT u.id,u.name,u.handle,u.avatar FROM follows f
                        JOIN users u ON u.id=f.followed_id WHERE f.follower_id=? AND u.role<>'admin'
                        ORDER BY u.name COLLATE NOCASE""", (profile["id"],)).fetchall()
                return self.send_json(HTTPStatus.OK, {"users": [dict(row) for row in rows]})
            if path.startswith("/api/users/"):
                handle = path.removeprefix("/api/users/").strip("/")
                viewer = self.current_user(db)
                viewer_id = viewer["id"] if viewer else ""
                profile = db.execute("""SELECT u.id,u.name,u.handle,u.avatar,u.bio,
                    (SELECT COUNT(*) FROM posts p WHERE p.user_id=u.id) AS post_count,
                    (SELECT COUNT(*) FROM follows f WHERE f.followed_id=u.id) AS followers_count,
                    (SELECT COUNT(*) FROM follows f WHERE f.follower_id=u.id) AS following_count,
                    EXISTS(SELECT 1 FROM follows f WHERE f.follower_id=? AND f.followed_id=u.id) AS is_following
                    FROM users u WHERE u.handle=? COLLATE NOCASE AND u.role<>'admin'""", (viewer_id, handle)).fetchone()
                if profile is None:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No encontramos ese perfil."})
                profile_posts = db.execute("""SELECT p.*,u.name,u.handle,u.avatar,
                    CASE WHEN l.user_id IS NULL THEN 0 ELSE 1 END AS liked_by_me,
                    (SELECT COUNT(*) FROM comments c WHERE c.post_id=p.id) AS comment_count
                    FROM posts p JOIN users u ON u.id=p.user_id
                    LEFT JOIN likes l ON l.post_id=p.id AND l.user_id=?
                    WHERE p.user_id=? ORDER BY p.created_at DESC,p.id DESC LIMIT ?""", (viewer_id, profile["id"], PAGE_SIZE)).fetchall()
                posts = [{"id": r["id"], "name": r["name"], "handle": r["handle"], "avatar": r["avatar"], "image": r["image_url"], "images": post_image_list(db, r["id"], r["image_url"]), "title": r["title"], "description": r["description"], "city": r["city"], "country": r["country"], "likes": r["likes_count"], "comment_count": r["comment_count"], "liked": bool(r["liked_by_me"]), "owner": "me" if viewer_id == r["user_id"] else r["user_id"], "date": r["display_date"]} for r in profile_posts]
                return self.send_json(HTTPStatus.OK, {"profile": dict(profile), "posts": posts})
            if path.startswith("/api/posts/") and path.endswith("/comments"):
                post_id = path[len("/api/posts/"):-len("/comments")].strip("/")
                if not db.execute("SELECT 1 FROM posts WHERE id=?", (post_id,)).fetchone():
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "La publicación no existe."})
                rows = db.execute("""SELECT c.id,c.body,c.created_at,u.name,u.handle,u.avatar
                    FROM comments c JOIN users u ON u.id=c.user_id
                    WHERE c.post_id=? ORDER BY c.created_at ASC,c.id ASC""", (post_id,)).fetchall()
                return self.send_json(HTTPStatus.OK, {"comments": [dict(row) for row in rows]})
            if path == "/api/suggestions":
                user = self.require_user(db)
                if user is None:
                    return
                rows = db.execute("""SELECT u.id,u.name,u.handle,u.avatar,
                    CASE WHEN f.follower_id IS NULL THEN 0 ELSE 1 END AS followed
                    FROM users u LEFT JOIN follows f ON f.followed_id=u.id AND f.follower_id=?
                    WHERE u.id<>? AND u.role<>'admin' ORDER BY followed ASC,u.name COLLATE NOCASE LIMIT 8""", (user["id"], user["id"])).fetchall()
                return self.send_json(HTTPStatus.OK, {"suggestions": [dict(r) | {"followed": bool(r["followed"])} for r in rows]})
            return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No se encontró el recurso."})

    def do_POST(self):
        path = urlparse(self.path).path
        if not self.safe_write_origin():
            return self.send_json(HTTPStatus.FORBIDDEN, {"error": "Origen de solicitud no permitido."})
        try:
            payload = self.read_json()
        except ValueError as error:
            return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})

        if path == "/api/login":
            if self.login_rate_limited():
                return self.send_json(HTTPStatus.TOO_MANY_REQUESTS, {"error": "Demasiados intentos. Espera un minuto e inténtalo de nuevo."})
        if path in ("/api/register", "/api/login"):
            email = str(payload.get("email", "")).strip().lower()
            password = payload.get("password", "")
            if not isinstance(password, str) or len(password) < 8 or len(password) > 256:
                return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "La contraseña debe tener al menos 8 caracteres."})
            if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) or len(email) > 254:
                return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisa el formato del correo electrónico."})
            with connect_db() as db:
                if path == "/api/register":
                    name = payload.get("name")
                    if not isinstance(name, str):
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "El nombre debe ser un texto válido."})
                    name = name.strip()
                    if len(name) < 2 or len(name) > 80:
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Escribe un nombre de entre 2 y 80 caracteres."})
                    handle_base = re.sub(r"[^a-z0-9_]+", "_", email.split("@", 1)[0])[:24].strip("_") or "viajero"
                    handle = handle_base
                    suffix = 2
                    while db.execute("SELECT 1 FROM users WHERE handle=? COLLATE NOCASE", (handle,)).fetchone():
                        handle = f"{handle_base[:20]}{suffix}"
                        suffix += 1
                    salt, password_hash = hash_password(password)
                    user_id = secrets.token_hex(16)
                    try:
                        db.execute("INSERT INTO users(id,name,email,handle,password_salt,password_hash) VALUES(?,?,?,?,?,?)",
                                   (user_id, name, email, handle, salt, password_hash))
                    except sqlite3.IntegrityError:
                        return self.send_json(HTTPStatus.CONFLICT, {"error": "No se pudo crear la cuenta. Verifica si el correo ya está registrado."})
                    user = db.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
                else:
                    user = db.execute("SELECT * FROM users WHERE email=? COLLATE NOCASE", (email,)).fetchone()
                    if user is None or user["password_hash"] is None:
                        self.record_login_failure(True)
                        return self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "Correo o contraseña incorrectos."})
                    candidate = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), user["password_salt"], PASSWORD_ROUNDS)
                    if not hmac.compare_digest(candidate, user["password_hash"]):
                        self.record_login_failure(True)
                        return self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "Correo o contraseña incorrectos."})
                    self.record_login_failure(False)
                session_cookie = self.create_session(db, user["id"])
                db.commit()
                return self.send_json(HTTPStatus.OK, {"user": user_payload(db, user)}, [("Set-Cookie", session_cookie)])

        if path == "/api/logout":
            token = self.cookie_token()
            if token:
                with connect_db() as db:
                    db.execute("DELETE FROM sessions WHERE token_hash=?", (hashlib.sha256(token.encode()).hexdigest(),))
                    db.commit()
            secure = "; Secure" if COOKIE_SECURE else ""
            return self.send_json(HTTPStatus.OK, {"ok": True}, [("Set-Cookie", f"{SESSION_COOKIE}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0{secure}")])

        if path == "/api/posts":
            with connect_db() as db:
                user = self.require_user(db)
                if user is None:
                    return
                image = payload.get("image", "")
                image_data = payload.get("image_data")
                images_data = payload.get("images_data")
                if images_data is not None and (not isinstance(images_data, list) or not 1 <= len(images_data) <= 5 or any(not isinstance(value, str) for value in images_data)):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Puedes subir entre 1 y 5 imágenes válidas."})
                title = payload.get("title")
                description = payload.get("description")
                city = payload.get("city")
                country = payload.get("country")

                values = (title, description, city, country)
                if images_data is None and image_data is None and not valid_image_url(image):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Selecciona una imagen válida o pega una URL HTTPS."})
                if any(not isinstance(value, str) for value in values):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Completa el título, la descripción, la ciudad y el país."})

                title, description, city, country = (value.strip() for value in values)

                if not (1 <= len(title) <= 90) or not (1 <= len(description) <= 300) or not (1 <= len(city) <= 80) or not (1 <= len(country) <= 80):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisa los campos: título (1–90), descripción (1–300), ciudad y país (1–80 caracteres)."})
                if images_data is not None:
                    saved_images = []
                    try:
                        for value in images_data:
                            saved_images.append(save_uploaded_image(value))
                        image = saved_images[0]
                    except ValueError as error:
                        for saved_image in saved_images:
                            delete_upload_if_unused(saved_image)
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
                elif image_data is not None:
                    try:
                        image = save_uploaded_image(image_data)
                    except ValueError as error:
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
                post_id = secrets.token_hex(12)
                try:
                    db.execute("INSERT INTO posts(id,user_id,image_url,title,description,city,country,display_date) VALUES(?,?,?,?,?,?,?,'ahora')",
                               (post_id, user["id"], image, title, description, city, country))
                    for position, extra_image in (enumerate(saved_images[1:], start=2) if images_data is not None else ()):
                        db.execute("INSERT INTO post_images(id,post_id,position,image_url) VALUES(?,?,?,?)",
                                   (secrets.token_hex(12), post_id, position, extra_image))
                    db.commit()
                except sqlite3.Error:
                    db.rollback()
                    if images_data is not None:
                        for saved_image in saved_images:
                            delete_upload_if_unused(saved_image)
                    raise
                return self.send_json(HTTPStatus.CREATED, {"id": post_id})

        if path.startswith("/api/chats/") and path.endswith("/messages"):
            with connect_db() as db:
                user = self.require_user(db)
                if user is None:
                    return
                handle = path[len("/api/chats/"):-len("/messages")].strip("/")
                peer = db.execute("SELECT id FROM users WHERE handle=? COLLATE NOCASE AND role<>'admin'", (handle,)).fetchone()
                if peer is None or peer["id"] == user["id"]:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No encontramos esa conversación."})
                body = payload.get("body")
                post_id = payload.get("post_id")
                if body is not None and not isinstance(body, str):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "El mensaje debe ser texto válido."})
                body = body.strip() if isinstance(body, str) else None
                if body is not None and not 1 <= len(body) <= 1000:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "El mensaje debe tener entre 1 y 1000 caracteres."})
                if post_id is not None and (not isinstance(post_id, str) or not db.execute("SELECT 1 FROM posts WHERE id=?", (post_id,)).fetchone()):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "La publicación compartida ya no está disponible."})
                if body is None and post_id is None:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Escribe un mensaje o comparte una publicación."})
                message_id = secrets.token_hex(12)
                db.execute("INSERT INTO messages(id,sender_id,recipient_id,body,post_id) VALUES(?,?,?,?,?)", (message_id, user["id"], peer["id"], body, post_id))
                db.commit()
                return self.send_json(HTTPStatus.CREATED, {"id": message_id})

        if path.startswith("/api/posts/") and path.endswith("/shares"):
            with connect_db() as db:
                user = self.require_user(db)
                if user is None:
                    return
                post_id = path[len("/api/posts/"):-len("/shares")].strip("/")
                if not post_id or "/" in post_id:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "La publicación no existe."})
                if not db.execute("SELECT 1 FROM posts WHERE id=?", (post_id,)).fetchone():
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "La publicación no existe."})
                recipient_ids = payload.get("recipient_ids")
                if not isinstance(recipient_ids, list) or not recipient_ids or len(recipient_ids) > 50 or any(not isinstance(item, str) for item in recipient_ids):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Selecciona entre 1 y 50 cuentas que sigues."})
                recipient_ids = list(dict.fromkeys(recipient_ids))
                placeholders = ",".join("?" for _ in recipient_ids)
                valid_rows = db.execute(f"SELECT followed_id FROM follows WHERE follower_id=? AND followed_id IN ({placeholders})", [user["id"], *recipient_ids]).fetchall()
                valid_ids = {row["followed_id"] for row in valid_rows}
                if len(valid_ids) != len(recipient_ids):
                    return self.send_json(HTTPStatus.FORBIDDEN, {"error": "Solo puedes enviar publicaciones a cuentas que sigues."})
                for recipient_id in recipient_ids:
                    share_id = secrets.token_hex(12)
                    db.execute("INSERT INTO post_shares(id,post_id,sender_id,recipient_id) VALUES(?,?,?,?)", (share_id, post_id, user["id"], recipient_id))
                    db.execute("INSERT INTO messages(id,sender_id,recipient_id,post_id) VALUES(?,?,?,?)", ("share_" + share_id, user["id"], recipient_id, post_id))
                db.commit()
                return self.send_json(HTTPStatus.CREATED, {"shared_count": len(recipient_ids)})

        if path.startswith("/api/posts/") and path.endswith("/comments"):
            with connect_db() as db:
                user = self.require_user(db)
                if user is None:
                    return
                post_id = path[len("/api/posts/"):-len("/comments")].strip("/")
                body = payload.get("body", "")
                request_key = payload.get("request_key")
                if not isinstance(body, str):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Escribe un comentario válido."})
                body = body.strip()
                if not 1 <= len(body) <= 1000:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "El comentario debe tener entre 1 y 1000 caracteres."})
                if request_key is None:
                    request_key = secrets.token_hex(16)
                elif not isinstance(request_key, str) or not re.fullmatch(r"[A-Za-z0-9_-]{16,64}", request_key):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "La solicitud del comentario no es válida."})
                post = db.execute("SELECT user_id FROM posts WHERE id=?", (post_id,)).fetchone()
                if post is None:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "La publicación no existe."})
                existing = db.execute("SELECT id FROM comments WHERE user_id=? AND request_key=?", (user["id"], request_key)).fetchone()
                if existing:
                    return self.send_json(HTTPStatus.CREATED, {"id": existing["id"]})
                comment_id = secrets.token_hex(12)
                db.execute("INSERT INTO comments(id,user_id,post_id,body,request_key) VALUES(?,?,?,?,?)", (comment_id, user["id"], post_id, body, request_key))
                add_notification(db, post["user_id"], user["id"], "comment", post_id)
                db.commit()
                return self.send_json(HTTPStatus.CREATED, {"id": comment_id})

        if path.startswith("/api/posts/") and path.endswith("/likes"):
            with connect_db() as db:
                user = self.require_user(db)
                if user is None:
                    return
                post_id = path[len("/api/posts/"):-len("/likes")].strip("/")
                post = db.execute("SELECT user_id FROM posts WHERE id=?", (post_id,)).fetchone()
                if post is None:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "La publicación no existe."})
                db.execute("INSERT OR IGNORE INTO likes(user_id,post_id) VALUES(?,?)", (user["id"], post_id))
                changed = db.execute("SELECT changes()").fetchone()[0]
                if changed:
                    db.execute("UPDATE posts SET likes_count=likes_count+1 WHERE id=?", (post_id,))
                    add_notification(db, post["user_id"], user["id"], "like", post_id)
                row = db.execute("SELECT likes_count FROM posts WHERE id=?", (post_id,)).fetchone()
                db.commit()
                return self.send_json(HTTPStatus.OK, {"liked": True, "likes": row["likes_count"]})

        if path.startswith("/api/follows/"):
            with connect_db() as db:
                user = self.require_user(db)
                if user is None:
                    return
                handle = path.removeprefix("/api/follows/").strip("/")
                target = db.execute("SELECT id FROM users WHERE handle=? COLLATE NOCASE", (handle,)).fetchone()
                if target is None:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No se encontró a ese viajero."})
                if target["id"] == user["id"]:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "No puedes seguir tu propia cuenta."})
                db.execute("INSERT OR IGNORE INTO follows(follower_id,followed_id) VALUES(?,?)", (user["id"], target["id"]))
                if db.execute("SELECT changes()").fetchone()[0]:
                    add_notification(db, target["id"], user["id"], "follow")
                db.commit()
                return self.send_json(HTTPStatus.OK, {"following": True})

        return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No se encontró el recurso."})

    def do_PATCH(self):
        path = urlparse(self.path).path
        if not self.safe_write_origin():
            return self.send_json(HTTPStatus.FORBIDDEN, {"error": "Origen de solicitud no permitido."})
        if path == "/api/notifications/read-all" or path.startswith("/api/notifications/"):
            with connect_db() as db:
                user = self.require_user(db)
                if user is None:
                    return
                if path == "/api/notifications/read-all":
                    db.execute("UPDATE notifications SET read_at=COALESCE(read_at,datetime('now')) WHERE recipient_id=?", (user["id"],))
                    db.execute("UPDATE post_shares SET read_at=COALESCE(read_at,datetime('now')) WHERE recipient_id=?", (user["id"],))
                    db.commit()
                    return self.send_json(HTTPStatus.OK, {"ok": True})
                notification_id = path.removeprefix("/api/notifications/").strip("/")
                try:
                    payload = self.read_json()
                except ValueError as error:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
                read = payload.get("read")
                if not isinstance(read, bool):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Indica si la notificación está leída."})
                read_at = "datetime('now')" if read else "NULL"
                if notification_id.startswith("share_"):
                    cursor = db.execute(f"UPDATE post_shares SET read_at={read_at} WHERE id=? AND recipient_id=?", (notification_id.removeprefix("share_"), user["id"]))
                else:
                    cursor = db.execute(f"UPDATE notifications SET read_at={read_at} WHERE id=? AND recipient_id=?", (notification_id, user["id"]))
                if cursor.rowcount == 0:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No se encontró esa notificación."})
                db.commit()
                return self.send_json(HTTPStatus.OK, {"ok": True})
        if path.startswith("/api/posts/"):
            post_id = path.removeprefix("/api/posts/").strip("/")
            with connect_db() as db:
                user = self.require_user(db)
                if user is None:
                    return
                try:
                    payload = self.read_json()
                except ValueError as error:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
                image = payload.get("image", "")
                image_data = payload.get("image_data")
                title = payload.get("title")
                description = payload.get("description")
                city = payload.get("city")
                country = payload.get("country")
                values = (title, description, city, country)
                if (image_data is None and not valid_image_reference(image)) or any(not isinstance(value, str) for value in values):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisa la foto y los campos de la publicación."})
                title, description, city, country = (value.strip() for value in values)
                if not (1 <= len(title) <= 90 and 1 <= len(description) <= 300 and 1 <= len(city) <= 80 and 1 <= len(country) <= 80):
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisa la foto y los campos de la publicación."})
                existing_post = db.execute("SELECT image_url FROM posts WHERE id=? AND (user_id=? OR ?='admin')", (post_id, user["id"], user["role"])).fetchone()
                if existing_post is None:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No se encontró una publicación propia para editar."})
                old_image = existing_post["image_url"]
                if image_data is not None:
                    try:
                        image = save_uploaded_image(image_data)
                    except ValueError as error:
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
                cursor = db.execute("""UPDATE posts SET image_url=?,title=?,description=?,city=?,country=?
                    WHERE id=? AND (user_id=? OR ?='admin')""", (image, title, description, city, country, post_id, user["id"], user["role"]))
                if cursor.rowcount == 0:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No se encontró una publicación propia para editar."})
                db.commit()
                if old_image != image:
                    delete_upload_if_unused(old_image)
                return self.send_json(HTTPStatus.OK, {"ok": True})
        if path != "/api/me":
            return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No se encontró el recurso."})
        with connect_db() as db:
            user = self.require_user(db)
            if user is None:
                return
            try:
                payload = self.read_json()
            except ValueError as error:
                return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            name = payload.get("name", user["name"])
            bio = payload.get("bio", user["bio"])
            avatar = payload.get("avatar", user["avatar"])
            avatar_data = payload.get("avatar_data")
            if not isinstance(name, str) or not isinstance(bio, str) or not isinstance(avatar, str):
                return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisa los campos del perfil."})
            name, bio, avatar = name.strip(), bio.strip(), avatar.strip()
            if not 2 <= len(name) <= 80 or len(bio) > 500:
                return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "El nombre debe tener entre 2 y 80 caracteres y la biografía hasta 500."})
            if avatar_data is not None:
                try:
                    avatar = save_uploaded_image(avatar_data)
                except ValueError as error:
                    return self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            elif avatar and not valid_image_reference(avatar):
                return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "La foto de perfil debe ser HTTPS o una imagen cargada en TravelSnap."})
            # El ID proviene exclusivamente de la sesión autenticada.
            old_avatar = user["avatar"]
            db.execute("UPDATE users SET name=?,bio=?,avatar=? WHERE id=?", (name, bio, avatar, user["id"]))
            db.commit()
            if old_avatar != avatar:
                delete_upload_if_unused(old_avatar)
            updated = db.execute("SELECT * FROM users WHERE id=?", (user["id"],)).fetchone()
            return self.send_json(HTTPStatus.OK, {"user": user_payload(db, updated)})

    def do_DELETE(self):
        path = urlparse(self.path).path
        if not self.safe_write_origin():
            return self.send_json(HTTPStatus.FORBIDDEN, {"error": "Origen de solicitud no permitido."})
        with connect_db() as db:
            user = self.require_user(db)
            if user is None:
                return
            if path.startswith("/api/admin/"):
                if user["role"] != "admin":
                    return self.send_json(HTTPStatus.FORBIDDEN, {"error": "No tienes permisos de administrador."})
                kind, _, item_id = path.removeprefix("/api/admin/").partition("/")
                if kind == "comments":
                    cursor = db.execute("DELETE FROM comments WHERE id=?", (item_id,))
                elif kind == "users":
                    target = db.execute("SELECT role,avatar FROM users WHERE id=?", (item_id,)).fetchone()
                    if target and target["role"] == "admin":
                        return self.send_json(HTTPStatus.BAD_REQUEST, {"error": "No se puede eliminar a un administrador."})
                    images = [row[0] for row in db.execute("SELECT image_url FROM posts WHERE user_id=? UNION ALL SELECT pi.image_url FROM post_images pi JOIN posts p ON p.id=pi.post_id WHERE p.user_id=?", (item_id, item_id))]
                    # Los contadores de "me gusta" no se actualizan solos al borrar en cascada.
                    db.execute("UPDATE posts SET likes_count=MAX(0,likes_count-1) WHERE id IN (SELECT post_id FROM likes WHERE user_id=?)", (item_id,))
                    cursor = db.execute("DELETE FROM users WHERE id=?", (item_id,))
                else:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No se encontró el recurso."})
                if cursor.rowcount == 0:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "El elemento ya no existe."})
                db.commit()
                if kind == "users":
                    for image in [target["avatar"], *images]:
                        delete_upload_if_unused(image)
                return self.send_json(HTTPStatus.OK, {"ok": True})
            if path.startswith("/api/posts/") and path.endswith("/likes"):
                post_id = path[len("/api/posts/"):-len("/likes")].strip("/")
                db.execute("DELETE FROM likes WHERE user_id=? AND post_id=?", (user["id"], post_id))
                if db.execute("SELECT changes()").fetchone()[0]:
                    db.execute("UPDATE posts SET likes_count=MAX(0,likes_count-1) WHERE id=?", (post_id,))
                row = db.execute("SELECT likes_count FROM posts WHERE id=?", (post_id,)).fetchone()
                if row is None:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "La publicación no existe."})
                db.commit()
                return self.send_json(HTTPStatus.OK, {"liked": False, "likes": row["likes_count"]})
            if path.startswith("/api/posts/"):
                post_id = path.removeprefix("/api/posts/").strip("/")
                owned = db.execute("SELECT image_url FROM posts WHERE id=? AND (user_id=? OR ?='admin')", (post_id, user["id"], user["role"])).fetchone()
                owned_images = [owned["image_url"], *(row[0] for row in db.execute("SELECT image_url FROM post_images WHERE post_id=?", (post_id,)))] if owned else []
                if owned:
                    db.execute("DELETE FROM notifications WHERE post_id=?", (post_id,))
                cursor = db.execute("DELETE FROM posts WHERE id=? AND (user_id=? OR ?='admin')", (post_id, user["id"], user["role"]))
                if cursor.rowcount == 0:
                    return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No se encontró una publicación propia para eliminar."})
                db.commit()
                for image in owned_images:
                    delete_upload_if_unused(image)
                return self.send_json(HTTPStatus.OK, {"ok": True})
            if path.startswith("/api/follows/"):
                handle = path.removeprefix("/api/follows/").strip("/")
                target = db.execute("SELECT id FROM users WHERE handle=? COLLATE NOCASE", (handle,)).fetchone()
                if target:
                    db.execute("DELETE FROM follows WHERE follower_id=? AND followed_id=?", (user["id"], target["id"]))
                db.commit()
                return self.send_json(HTTPStatus.OK, {"following": False})
        return self.send_json(HTTPStatus.NOT_FOUND, {"error": "No se encontró el recurso."})

    def log_message(self, format, *args):
        logging.info("%s %s", self.address_string(), format % args)

    def log_error(self, format, *args):
        logging.error("%s %s", self.address_string(), format % args)


if __name__ == "__main__":
    if os.environ.get("TRAVELSNAP_ENV", "").lower() == "production":
        if "TRAVELSNAP_ADMIN_EMAIL" not in os.environ or "TRAVELSNAP_ADMIN_PASSWORD" not in os.environ:
            raise SystemExit("En producción define TRAVELSNAP_ADMIN_EMAIL y TRAVELSNAP_ADMIN_PASSWORD antes de iniciar.")
        if ADMIN_EMAIL == "admin@travelsnap.demo" or ADMIN_PASSWORD == "Admin12345!" or len(ADMIN_PASSWORD) < 16:
            raise SystemExit("Define una contraseña de administrador única de al menos 16 caracteres.")
    if HOST == "127.0.0.1" and os.environ.get("TRAVELSNAP_ENV", "").lower() == "production":
        raise SystemExit("En producción define TRAVELSNAP_HOST=0.0.0.0.")
    configure_logging()
    init_db()
    server = ThreadingHTTPServer((HOST, PORT), TravelSnapHandler)
    logging.info("TravelSnap activo en %s:%s", HOST, PORT)
    logging.info("Base de datos SQLite: %s", DB_PATH)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        server.server_close()
