import traceback

from actions.app_launcher import handle_open_app
from actions.email_sender import handle_send_email
from actions.excel_sheet import handle_create_excel
from actions.general_chat import handle_general_chat
from actions.web_search import handle_web_search
from actions.whatsapp.calling import handle_whatsapp_call
from actions.whatsapp.messaging import handle_send_whatsapp
from actions.word_doc import handle_create_word_doc

HANDLERS = {
    "send_email": handle_send_email,
    "create_word_doc": handle_create_word_doc,
    "create_excel": handle_create_excel,
    "send_whatsapp": handle_send_whatsapp,
    "whatsapp_call": handle_whatsapp_call,
    "open_app": handle_open_app,
    "web_search": handle_web_search,
    "general_chat": handle_general_chat,
}


def dispatch_intent(intent: dict) -> None:
    if not isinstance(intent, dict):
        return
    action = intent.get("action")
    if not isinstance(action, str):
        return
    if action == "unknown":
        print(f"[Dispatch] Cannot do that: {intent.get('reason')}")
        return
    handler = HANDLERS.get(action)
    if handler is None:
        print(f"[Dispatch] Unknown action: {action}")
        return
    try:
        handler(intent)
    except Exception:
        traceback.print_exc()