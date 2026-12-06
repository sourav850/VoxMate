import contextlib
import io
import os
import tempfile
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from actions.app_launcher import build_app_index
from api.schemas import ALLOWED_ACTIONS, CommandRequest
from api.security import (
    ALLOWED_ORIGINS,
    PROD_MODE,
    scrub_secrets,
    security_hardening_middleware,
)
from audio.transcriber import transcribe_audio
from brain import router as brain_router
from core.config import CLOUD_MODEL, VISION_MODEL, WHISPER_MODEL_SIZE
from core.dispatcher import dispatch_intent

_execution_lock = threading.Lock()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        build_app_index()
    except Exception:
        pass
    yield


app = FastAPI(
    title="VoxMate Agent API",
    version="1.0.0",
    docs_url=None if PROD_MODE else "/docs",
    redoc_url=None if PROD_MODE else "/redoc",
    openapi_url=None if PROD_MODE else "/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Requested-With", "X-VoxMate-Request", "X-VoxMate-Token"],
)
app.middleware("http")(security_hardening_middleware)


def _run_command(
    text: str,
    image_b64: Optional[str] = None,
    history: Optional[list[dict]] = None,
) -> dict:
    intent = brain_router.get_intent_from_cloud(text, image_b64, history=history)
    if intent is None or not isinstance(intent, dict):
        reason = (
            scrub_secrets(getattr(brain_router, "LAST_CLOUD_ERROR", ""))
            or "The cloud model could not produce a valid intent."
        )
        return {
            "ok": False,
            "error": "cloud_unavailable",
            "message": reason,
        }

    action = str(intent.get("action") or "unknown")
    if action not in ALLOWED_ACTIONS:
        return {
            "ok": False,
            "error": "unauthorized_action",
            "message": "Requested action is outside the permitted security policy.",
        }

    buffer = io.StringIO()
    with _execution_lock:
        with contextlib.redirect_stdout(buffer):
            dispatch_intent(intent)

    output = scrub_secrets(buffer.getvalue().strip())
    return {"ok": True, "intent": intent, "output": output}

@app.get("/api/health")
def health():
    return {
        "ok": True,
        "cloud_model": CLOUD_MODEL,
        "vision_model": VISION_MODEL,
        "whisper_model": WHISPER_MODEL_SIZE,
        "security_hardened": True,
    }


@app.post("/api/command")
def api_command(req: CommandRequest):
    text = (req.text or "").strip()
    if not text and not req.image_b64:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty command")
    try:
        history_payload = [turn.model_dump() for turn in (req.history or [])]
        return _run_command(
            text or "Describe this image",
            req.image_b64,
            history=history_payload,
        )
    except Exception:
        return JSONResponse(
            status_code=500,
            content={
                "ok": False,
                "error": "internal_error",
                "message": "Command execution encountered an error.",
            },
        )


@app.post("/api/voice")
async def api_voice(file: UploadFile = File(...)):
    allowed_audio = {"audio/webm", "audio/wav", "audio/ogg", "video/webm"}
    if file.content_type and file.content_type.lower() not in allowed_audio:
        return JSONResponse(
            status_code=400,
            content={
                "ok": False,
                "error": "invalid_audio_type",
                "message": "Unsupported audio format.",
            },
        )

    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        return JSONResponse(
            status_code=400,
            content={
                "ok": False,
                "error": "audio_too_large",
                "message": "Audio recording exceeds 10 MB limit.",
            },
        )

    fd, tmp_path = tempfile.mkstemp(suffix=".webm")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(content)
        text = transcribe_audio(tmp_path)
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass

    if not text:
        return {
            "ok": False,
            "error": "transcription_failed",
            "message": "Whisper could not recognise any speech.",
        }
    return {"ok": True, "text": text}


PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = PROJECT_ROOT / "web"
if WEB_DIR.exists():
    app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")
elif (PROJECT_ROOT / "index.html").exists():
    app.mount("/", StaticFiles(directory=str(PROJECT_ROOT), html=True), name="web")