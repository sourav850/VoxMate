import os
import shutil
import subprocess

try:
    import winreg
except ImportError:
    winreg = None

KNOWN_APP_ALIASES = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "paint": "mspaint.exe",
    "cmd": "cmd.exe",
    "command prompt": "cmd.exe",
    "powershell": "powershell.exe",
    "terminal": "wt.exe",
    "task manager": "taskmgr.exe",
    "explorer": "explorer.exe",
    "file explorer": "explorer.exe",
    "control panel": "control.exe",
    "settings": "ms-settings:",
    "whatsapp": "whatsapp:",
    "word": "winword.exe",
    "ms word": "winword.exe",
    "microsoft word": "winword.exe",
    "excel": "excel.exe",
    "ms excel": "excel.exe",
    "microsoft excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "firefox": "firefox.exe",
    "mozilla firefox": "firefox.exe",
    "brave": "brave.exe",
    "brave browser": "brave.exe",
    "vscode": "code.exe",
    "vs code": "code.exe",
    "visual studio code": "code.exe",
}

STANDARD_BROWSER_PATHS = {
    "firefox": [
        r"C:\Program Files\Mozilla Firefox\firefox.exe",
        r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Mozilla Firefox\firefox.exe"),
    ],
    "chrome": [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Google\Chrome\Application\chrome.exe"),
    ],
    "brave": [
        r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
        r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), r"BraveSoftware\Brave-Browser\Application\brave.exe"),
    ],
    "edge": [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ],
}

_APP_INDEX_CACHE = None


def build_app_index() -> dict:
    global _APP_INDEX_CACHE
    if _APP_INDEX_CACHE is not None:
        return _APP_INDEX_CACHE

    index = {}
    search_dirs = [
        os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), r"Microsoft\Windows\Start Menu\Programs"),
        os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Microsoft\WindowsApps"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs"),
        os.environ.get("ProgramFiles", r"C:\Program Files"),
        os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
    ]

    for base_dir in search_dirs:
        if not base_dir or not os.path.exists(base_dir):
            continue
        is_program_files = "Program Files" in base_dir
        base_depth = base_dir.rstrip(os.sep).count(os.sep)

        for root, dirs, files in os.walk(base_dir):
            if is_program_files and (root.count(os.sep) - base_depth) > 2:
                del dirs[:]
                continue
            for f in files:
                lower_f = f.lower()
                if lower_f.endswith((".exe", ".lnk")) and not any(
                    skip in lower_f for skip in ("uninstall", "update", "crash", "helper", "setup", "installer")
                ):
                    stem = os.path.splitext(lower_f)[0]
                    full_path = os.path.join(root, f)
                    if stem not in index or lower_f.endswith(".exe"):
                        index[stem] = full_path

    _APP_INDEX_CACHE = index
    return index


def lookup_registry_app_path(exe_name: str):
    if winreg is None:
        return None
    if not exe_name.lower().endswith(".exe"):
        exe_name += ".exe"
    reg_path = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{exe_name}"
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(hive, reg_path) as key:
                val, _ = winreg.QueryValueEx(key, "")
                if val and os.path.exists(val.strip('"')):
                    return val.strip('"')
        except OSError:
            continue
    return None


def find_application_path(app_name: str):
    clean_name = app_name.strip().lower()
    if not clean_name:
        return None

    target = KNOWN_APP_ALIASES.get(clean_name, clean_name)
    if target.endswith(":"):
        return target

    for b_key, candidate_paths in STANDARD_BROWSER_PATHS.items():
        if b_key in clean_name or b_key in target:
            for c_path in candidate_paths:
                if c_path and os.path.exists(c_path):
                    return c_path

    which_path = shutil.which(target) or shutil.which(clean_name)
    if which_path:
        return which_path

    reg_match = lookup_registry_app_path(target) or lookup_registry_app_path(clean_name)
    if reg_match:
        return reg_match

    app_index = build_app_index()
    target_stem = os.path.splitext(target)[0]

    if clean_name in app_index:
        return app_index[clean_name]
    if target_stem in app_index:
        return app_index[target_stem]

    for stem, path in app_index.items():
        if clean_name in stem or stem in clean_name:
            return path

    return None


def execute_application(app_name: str) -> bool:
    resolved = find_application_path(app_name)
    if not resolved:
        print(f"[App] Could not locate '{app_name}' in local files or system paths.")
        return False

    try:
        if resolved.endswith(":") or resolved.lower().endswith(".lnk"):
            os.startfile(resolved)
        else:
            subprocess.Popen(
                [resolved],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
            )
        print(f"[App] Executed '{app_name}' -> {resolved}")
        return True
    except Exception:
        try:
            os.startfile(resolved)
            print(f"[App] Executed '{app_name}' via startfile -> {resolved}")
            return True
        except Exception as err:
            print(f"[App] Failed to execute '{resolved}': {err}")
            return False


def handle_open_app(payload: dict) -> None:
    app_name = str(payload.get("app_name") or "").strip()
    if not app_name:
        print("[App] No application name provided.")
        return
    execute_application(app_name)