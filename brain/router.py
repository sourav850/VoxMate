import json
import re
import time
from datetime import datetime
from typing import Optional

from brain.prompts import SYSTEM_PROMPT
from core.config import (
    CLOUD_API_KEY,
    CLOUD_BASE_URL,
    CLOUD_MAX_TOKENS,
    CLOUD_MODEL,
    CLOUD_TIMEOUT,
    USE_JSON_MODE,
    VISION_MODEL,
)
from core.utils import clean_url

LAST_CLOUD_ERROR = ""
_cloud_client = None
MAX_HISTORY_TURNS = 8


def get_cloud_client():
    global _cloud_client
    if _cloud_client is not None:
        return _cloud_client
    if not CLOUD_API_KEY:
        return None
    try:
        from openai import OpenAI
    except ImportError:
        return None
    try:
        _cloud_client = OpenAI(
            api_key=CLOUD_API_KEY,
            base_url=clean_url(CLOUD_BASE_URL),
            timeout=CLOUD_TIMEOUT,
        )
    except Exception:
        return None
    return _cloud_client


def extract_json(raw_text: str) -> dict:
    text = (raw_text or "").strip()
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    if "<think>" in text:
        text = text.split("</think>")[-1].strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("No JSON object found in model output.")
    return json.loads(text[start : end + 1])


def _format_history_messages(history: Optional[list[dict]]) -> list[dict[str, str]]:
    if not history:
        return []
    formatted: list[dict[str, str]] = []
    for item in history[-MAX_HISTORY_TURNS:]:
        role = item.get("role")
        content = str(item.get("text") or "").strip()
        if role in ("user", "assistant") and content:
            formatted.append({"role": role, "content": content[:1500]})
    return formatted


def get_intent_from_cloud(
    user_text: str,
    image_b64=None,
    history: Optional[list[dict]] = None,
):
    global LAST_CLOUD_ERROR
    LAST_CLOUD_ERROR = ""

    if not CLOUD_API_KEY:
        LAST_CLOUD_ERROR = "AGENT_API_KEY is not set. Add it to your .env file."
        return None

    client = get_cloud_client()
    if client is None:
        LAST_CLOUD_ERROR = "OpenAI Python SDK is not installed or client failed to initialize."
        return None

    sys_prompt = SYSTEM_PROMPT + f"\n\nContext: today is {datetime.now().strftime('%A, %B %d, %Y')}."

    if image_b64:
        if not image_b64.startswith("data:image"):
            image_url = f"data:image/jpeg;base64,{image_b64}"
        else:
            image_url = image_b64

        messages = [
            {"role": "system", "content": sys_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_text},
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            },
        ]
        model_to_use = VISION_MODEL
    else:
        prior_msgs = _format_history_messages(history)
        messages = [
            {"role": "system", "content": sys_prompt},
            *prior_msgs,
            {"role": "user", "content": user_text},
        ]
        model_to_use = CLOUD_MODEL

    for attempt in (1, 2):
        try:
            request = {
                "model": model_to_use,
                "messages": messages,
                "temperature": 0.0,
                "max_tokens": CLOUD_MAX_TOKENS,
            }
            if USE_JSON_MODE and not image_b64 and attempt == 1:
                request["response_format"] = {"type": "json_object"}

            response = client.chat.completions.create(**request)
            content = response.choices[0].message.content
            return extract_json(content)
        except Exception as e:
            err_str = str(e)
            if "429" in err_str or "rate_limit" in err_str.lower():
                LAST_CLOUD_ERROR = "Groq API rate limit reached (HTTP 429). Please wait a moment or check your API quota."
            elif "401" in err_str or "invalid_api_key" in err_str.lower():
                LAST_CLOUD_ERROR = "Invalid Groq API key (HTTP 401). Please check AGENT_API_KEY in .env."
            else:
                LAST_CLOUD_ERROR = f"{type(e).__name__}: {err_str[:180]}"
        if attempt == 1:
            time.sleep(1.0)

    print(f"[Cloud] Giving up. Error: {LAST_CLOUD_ERROR}")
    return None