import os
import shutil
import subprocess
import webbrowser
from urllib.parse import quote_plus

from actions.app_launcher import (
    KNOWN_APP_ALIASES,
    STANDARD_BROWSER_PATHS,
    find_application_path,
    lookup_registry_app_path,
)
from core.utils import clean_url

ENGINE_URLS = {
    "google": "https://www.google.com/search?q=",
    "bing": "https://www.bing.com/search?q=",
    "duckduckgo": "https://duckduckgo.com/?q=",
    "youtube": "https://www.youtube.com/results?search_query=",
}


def _find_browser_executable(browser_name: str):
    b = browser_name.strip().lower()
    for key, paths in STANDARD_BROWSER_PATHS.items():
        if key in b:
            for p in paths:
                if p and os.path.exists(p):
                    return p
            exe_alias = KNOWN_APP_ALIASES.get(key, f"{key}.exe")
            reg_p = lookup_registry_app_path(exe_alias)
            if reg_p and os.path.exists(reg_p):
                return reg_p
            which_p = shutil.which(exe_alias) or shutil.which(key)
            if which_p:
                return which_p

    resolved = find_application_path(b)
    if resolved and resolved.lower().endswith(".exe") and os.path.exists(resolved):
        return resolved
    return None


def handle_web_search(payload: dict) -> None:
    query = str(payload.get("query") or "").strip()
    browser = str(payload.get("browser") or "default").strip().lower()
    engine = str(payload.get("engine") or "google").strip().lower()

    if not query:
        print("[Web] Search query is empty.")
        return

    base_url = ENGINE_URLS.get(engine, ENGINE_URLS["google"])
    url = clean_url(base_url + quote_plus(query))

    try:
        if browser in ("edge", "microsoft edge", "msedge"):
            exe_path = _find_browser_executable("edge")
            if exe_path:
                subprocess.Popen([exe_path, url])
            else:
                os.startfile(f"microsoft-edge:{url}")
        elif browser and browser != "default":
            exe_path = _find_browser_executable(browser)
            if exe_path:
                subprocess.Popen([exe_path, url])
            else:
                webbrowser.open(url)
        else:
            webbrowser.open(url)
        print(f"[Web] Opened {browser} -> '{query}' ({engine}): {url}")
    except Exception as e:
        print(f"[Web] Error: {e}")