import os
from dotenv import load_dotenv

try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    ctypes = None

load_dotenv()

CLOUD_API_KEY = os.environ.get("AGENT_API_KEY", "").strip()
CLOUD_BASE_URL = os.environ.get("AGENT_BASE_URL", "https://api.groq.com/openai/v1").strip()
CLOUD_MODEL = os.environ.get("AGENT_MODEL", "openai/gpt-oss-120b").strip()
VISION_MODEL = os.environ.get("AGENT_VISION_MODEL", "qwen/qwen3.8-27b").strip()
CLOUD_TIMEOUT = 35
CLOUD_MAX_TOKENS = 1500
USE_JSON_MODE = True

WHISPER_MODEL_SIZE = os.environ.get("WHISPER_MODEL_SIZE", "base.en").strip()
WHISPER_LANGUAGE = os.environ.get("WHISPER_LANGUAGE", "en").strip()
SAMPLE_RATE = 16000

SENDER_EMAIL = os.environ.get("AGENT_SENDER_EMAIL", "").strip()
SENDER_APP_PASSWORD = os.environ.get("AGENT_SENDER_APP_PASSWORD", "").strip()
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com").strip()
SMTP_PORT = int(os.environ.get("SMTP_PORT", "465"))

OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "AgentOutput")

UI_WAIT_SHORT = 0.8
UI_WAIT_MEDIUM = 1.5
UI_WAIT_APP = 5.0