import time

try:
    import pyautogui
except Exception:
    pyautogui = None

from actions.whatsapp.window import get_whatsapp_window, open_whatsapp_contact_chat


def handle_send_whatsapp(payload: dict) -> None:
    if pyautogui is None:
        print("[WhatsApp] pyautogui is not installed.")
        return

    contact = str(payload.get("contact") or "").strip()
    message = str(payload.get("message") or "")
    if not contact or not message:
        print("[WhatsApp] Contact or message missing.")
        return

    try:
        win = open_whatsapp_contact_chat(contact)
        win = get_whatsapp_window() or win
        if win is not None:
            msg_box_x = int(win.left + (win.width * 0.65))
            msg_box_y = int(win.top + win.height - 42)
            pyautogui.click(msg_box_x, msg_box_y)
            time.sleep(0.35)

        pyautogui.write(message, interval=0.02)
        time.sleep(0.3)
        pyautogui.press("enter")
        print(f"[WhatsApp] Sent message to '{contact}'.")
    except Exception as e:
        print(f"[WhatsApp] Error: {e}")