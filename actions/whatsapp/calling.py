import re

try:
    import pyautogui
except Exception:
    pyautogui = None

from actions.whatsapp.popup import confirm_call_popup
from actions.whatsapp.vision import find_call_icon_with_vision_ai
from actions.whatsapp.window import (
    force_focus_window,
    get_whatsapp_window,
    open_whatsapp_contact_chat,
)


def trigger_whatsapp_call_button(call_type: str, win=None) -> bool:
    if pyautogui is None:
        return False

    is_video = "video" in call_type.lower()
    win = get_whatsapp_window() or win
    if win is not None:
        force_focus_window(win, maximize=True)

    # 1. UI Automation (pywinauto)
    try:
        from pywinauto import Desktop
        app_win = Desktop(backend="uia").window(title_re=".*WhatsApp.*", found_index=0)
        if app_win.exists(timeout=1.2):
            pattern = re.compile(r"video", re.I) if is_video else re.compile(r"(audio|voice)", re.I)
            for btn in app_win.descendants(control_type="Button"):
                info_str = " ".join([
                    btn.window_text() or "",
                    getattr(btn.element_info, "name", "") or "",
                    getattr(btn.element_info, "automation_id", "") or "",
                ])
                if pattern.search(info_str) and "call" in info_str.lower():
                    btn.click_input()
                    print(f"[UIA] Clicked WhatsApp '{info_str.strip()}' button.")
                    return True
    except Exception:
        pass

    # 2. Vision AI icon detection
    win = get_whatsapp_window() or win
    if win is not None:
        x, y = find_call_icon_with_vision_ai(call_type, win)
        if x is not None and y is not None:
            pyautogui.moveTo(x, y, duration=0.15)
            pyautogui.click(x, y)
            return True

    # 3. Calibrated header coordinates on maximized window
    if win is not None:
        offset_from_right = 165 if is_video else 122
        click_x = int(win.left + win.width - offset_from_right)
        click_y = int(win.top + 70)
        pyautogui.moveTo(click_x, click_y, duration=0.2)
        pyautogui.click(click_x, click_y)
        print(f"[Call] Clicked {call_type} icon at ({click_x}, {click_y}).")
        return True

    return False


def handle_whatsapp_call(payload: dict) -> None:
    if pyautogui is None:
        print("[Call] pyautogui is not installed.")
        return

    contact = str(payload.get("contact") or "").strip()
    call_type = str(payload.get("call_type") or "audio").strip().lower()
    if not contact:
        print("[Call] Contact name is missing.")
        return

    try:
        win = open_whatsapp_contact_chat(contact)

        if not confirm_call_popup(contact, call_type):
            print(f"[Call] Cancelled {call_type} call with '{contact}'.")
            return

        win = get_whatsapp_window() or win
        force_focus_window(win, maximize=True)
        if trigger_whatsapp_call_button(call_type, win=win):
            print(f"[Call] Started {call_type} call with '{contact}'.")
        else:
            print(f"[Call] Opened chat for '{contact}', but could not trigger the {call_type} call button.")
    except Exception as e:
        print(f"[Call] Error: {e}")