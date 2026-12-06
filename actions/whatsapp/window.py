import os
import time

try:
    import ctypes
except Exception:
    ctypes = None

try:
    import pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.25
except Exception:
    pyautogui = None

from actions.app_launcher import execute_application
from core.config import UI_WAIT_APP


def force_focus_window(win, maximize: bool = True) -> None:
    if win is None:
        return
    try:
        if win.isMinimized:
            win.restore()
        if maximize and not getattr(win, "isMaximized", False):
            win.maximize()
        win.activate()
    except Exception:
        pass
    try:
        if ctypes is not None and hasattr(win, "_hWnd"):
            ctypes.windll.user32.keybd_event(0x12, 0, 0, 0)
            ctypes.windll.user32.ShowWindow(win._hWnd, 3 if maximize else 9)
            ctypes.windll.user32.SetForegroundWindow(win._hWnd)
            ctypes.windll.user32.keybd_event(0x12, 0, 2, 0)
    except Exception:
        pass
    time.sleep(0.4)


def get_whatsapp_window():
    try:
        import pygetwindow as gw
        wins = [
            w for w in gw.getAllWindows()
            if w.title and "whatsapp" in w.title.lower() and w.width > 300 and w.height > 250
        ]
        if wins:
            return wins[0]
    except Exception:
        pass
    return None


def launch_and_focus_whatsapp():
    win = get_whatsapp_window()
    if win is None:
        try:
            os.startfile("whatsapp:")
        except Exception:
            execute_application("whatsapp")
        time.sleep(UI_WAIT_APP)
        win = get_whatsapp_window()

    if win is not None:
        force_focus_window(win, maximize=True)
        time.sleep(0.6)
    return get_whatsapp_window() or win


def open_whatsapp_contact_chat(contact: str):
    if pyautogui is None:
        return None

    win = launch_and_focus_whatsapp()

    pyautogui.hotkey("ctrl", "f")
    time.sleep(0.5)
    pyautogui.hotkey("ctrl", "a")
    time.sleep(0.15)
    pyautogui.press("backspace")
    time.sleep(0.2)
    pyautogui.write(contact, interval=0.04)
    time.sleep(1.5)

    opened_via_uia = False
    try:
        from pywinauto import Desktop
        app_win = Desktop(backend="uia").window(title_re=".*WhatsApp.*", found_index=0)
        if app_win.exists(timeout=1.2):
            for item in app_win.descendants(control_type="ListItem"):
                txt = (item.window_text() or "") + " " + (getattr(item.element_info, "name", "") or "")
                if contact.lower().split()[0] in txt.lower():
                    item.click_input()
                    opened_via_uia = True
                    time.sleep(0.8)
                    break
    except Exception:
        pass

    if not opened_via_uia:
        win = get_whatsapp_window() or win
        if win is not None:
            first_result_x = int(win.left + max(240, min(win.width * 0.22, 340)))
            first_result_y = int(win.top + max(295, min(win.height * 0.42, 380)))
            pyautogui.moveTo(first_result_x, first_result_y, duration=0.15)
            pyautogui.click(first_result_x, first_result_y)
            time.sleep(0.5)

        pyautogui.press("down")
        time.sleep(0.25)
        pyautogui.press("enter")
        time.sleep(0.9)

    return get_whatsapp_window() or win