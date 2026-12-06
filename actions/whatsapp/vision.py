import base64
import io
import logging
from typing import Any

try:
    import pyautogui
except Exception:
    pyautogui = None

from brain.router import extract_json, get_cloud_client
from core.config import VISION_MODEL

logger = logging.getLogger("VoxMate.actions.whatsapp.vision")


def find_call_icon_with_vision_ai(call_type: str, win) -> tuple:
    if pyautogui is None or win is None:
        return (None, None)

    client = get_cloud_client()
    if client is None:
        return (None, None)

    try:
        crop_left = int(win.left + (win.width * 0.40))
        crop_top = int(win.top + 45)
        crop_width = int(win.width * 0.58)
        crop_height = 60

        screenshot = pyautogui.screenshot(region=(crop_left, crop_top, crop_width, crop_height))
        buf = io.BytesIO()
        screenshot.save(buf, format="PNG")
        img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

        icon_desc = (
            "the VIDEO CALL camera icon (looks like a video camera)"
            if "video" in call_type.lower()
            else "the AUDIO CALL phone handset icon (looks like a telephone receiver)"
        )

        vision_prompt = (
            f"Image size is width={crop_width}, height={crop_height}. "
            f"Find the exact center pixel (x, y) of {icon_desc} in this WhatsApp chat header bar. "
            "Do NOT output any thinking or explanation. Reply with ONLY valid JSON: "
            '{"x": 123, "y": 30}'
        )

        resp: Any = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": vision_prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
                    ],
                }
            ],
            temperature=0.0,
            max_tokens=800,
        )

        choices = getattr(resp, "choices", None)
        if not choices:
            logger.debug("[Vision AI] Empty choices in response.")
            return (None, None)

        raw_content = getattr(choices[0].message, "content", "")
        if not isinstance(raw_content, str) or not raw_content.strip():
            logger.debug("[Vision AI] Empty message content.")
            return (None, None)

        coords = extract_json(raw_content)
        rel_x = int(coords.get("x", -1))
        rel_y = int(coords.get("y", -1))

        if 0 <= rel_x <= crop_width and 0 <= rel_y <= crop_height:
            abs_x = crop_left + rel_x
            abs_y = crop_top + rel_y
            print(f"[Vision AI] Located {call_type} icon at ({abs_x}, {abs_y})")
            return (abs_x, abs_y)
    except Exception as exc:
        logger.debug("[Vision AI] Detection error: %s", exc)

    return (None, None)