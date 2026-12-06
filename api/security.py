import hmac
import os
import re
import time
from collections import deque

from fastapi import Request
from fastapi.responses import JSONResponse

from core.config import CLOUD_API_KEY, SENDER_APP_PASSWORD

PROD_MODE = os.environ.get("VOXMATE_ENV", "production").lower() == "production"
API_SESSION_TOKEN = os.environ.get("VOXMATE_API_TOKEN", "").strip()

ALLOWED_ORIGINS = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

RATE_LIMIT_WINDOW = 60.0
RATE_LIMIT_MAX_REQ = 30
_rate_buckets: dict[str, deque] = {}

_SECRET_PATTERNS = re.compile(
    r"(gsk_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|Bearer\s+[A-Za-z0-9\-\._~\+\/]+=*)",
    re.IGNORECASE,
)


def scrub_secrets(text: str) -> str:
    if not text:
        return ""
    scrubbed = _SECRET_PATTERNS.sub("[REDACTED_SECRET]", text)
    if CLOUD_API_KEY and len(CLOUD_API_KEY) > 8:
        scrubbed = scrubbed.replace(CLOUD_API_KEY, "[REDACTED_API_KEY]")
    if SENDER_APP_PASSWORD and len(SENDER_APP_PASSWORD) > 4:
        scrubbed = scrubbed.replace(SENDER_APP_PASSWORD, "[REDACTED_PASSWORD]")
    return scrubbed


async def security_hardening_middleware(request: Request, call_next):
    path = request.url.path.lower()

    if (
        path.endswith((".env", ".map", ".py", ".pyc", ".log", ".sqlite", ".db"))
        or "/.git" in path
        or "/__pycache__" in path
        or ".." in path
    ):
        return JSONResponse(status_code=403, content={"ok": False, "error": "forbidden_resource"})

    if path.startswith("/api/"):
        client_ip = request.client.host if request.client else "127.0.0.1"
        now = time.time()
        bucket = _rate_buckets.setdefault(client_ip, deque())
        while bucket and now - bucket[0] > RATE_LIMIT_WINDOW:
            bucket.popleft()
        if len(bucket) >= RATE_LIMIT_MAX_REQ:
            return JSONResponse(
                status_code=429,
                content={
                    "ok": False,
                    "error": "rate_limit_exceeded",
                    "message": "Too many requests. Please slow down.",
                },
            )
        bucket.append(now)

        if request.method == "POST":
            xhr_header = request.headers.get("X-Requested-With", "")
            vox_header = request.headers.get("X-VoxMate-Request", "")
            if xhr_header != "VoxMateWebClient" and vox_header != "1":
                return JSONResponse(
                    status_code=403,
                    content={
                        "ok": False,
                        "error": "csrf_validation_failed",
                        "message": "Missing security header.",
                    },
                )

        if API_SESSION_TOKEN:
            provided = request.headers.get("X-VoxMate-Token", "")
            if not hmac.compare_digest(provided, API_SESSION_TOKEN):
                return JSONResponse(
                    status_code=401,
                    content={
                        "ok": False,
                        "error": "unauthorized",
                        "message": "Invalid or missing session token.",
                    },
                )

    response = await call_next(request)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "img-src 'self' data: blob:; "
        "media-src 'self' blob:; "
        "style-src 'self' 'unsafe-inline'; "
        "script-src 'self' 'unsafe-inline'; "
        "connect-src 'self';"
    )
    return response