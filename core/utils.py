import os
import re
from datetime import datetime

try:
    import msvcrt
except ImportError:
    msvcrt = None

try:
    from prompt_toolkit import prompt as pt_prompt
except ImportError:
    pt_prompt = None

from core.config import OUTPUT_DIR


def clean_url(raw_url: str) -> str:
    """Strips any accidental Markdown link formatting [url](url) so browsers never treat it as file:///."""
    u = (raw_url or "").strip()
    md_match = re.search(r"\((https?://[^\s\)]+)\)", u)
    if md_match:
        u = md_match.group(1) + u.split(")")[-1]
    u = u.replace("[", "").replace("]", "")
    return u.strip()


def flush_keyboard_buffer() -> None:
    if msvcrt is None:
        return
    try:
        while msvcrt.kbhit():
            msvcrt.getwch()
    except Exception:
        pass


def timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def sanitize_filename(name: str) -> str:
    for ch in '<>:"/\\|?*':
        name = name.replace(ch, "")
    name = name.strip().rstrip(".")
    return name or f"file_{timestamp()}"


def ensure_output_dir() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def open_file_with_default_app(path: str) -> None:
    try:
        os.startfile(path)
    except AttributeError:
        print(f"[System] (non-Windows) file saved at: {path}")
    except OSError as e:
        print(f"[System] File saved, but could not open: {e}")


def editable_input(message: str, default: str = "") -> str:
    if pt_prompt is not None:
        try:
            return pt_prompt(message, default=default)
        except (EOFError, KeyboardInterrupt):
            raise
        except Exception:
            pass
    if default:
        typed = input(f"{message}[Enter keeps: {default}] ").strip()
        return typed if typed else default
    return input(message)