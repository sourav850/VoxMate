import base64
import json
import os

from actions.app_launcher import build_app_index
from audio.recorder import record_push_to_talk
from audio.transcriber import transcribe_audio
from brain.router import get_intent_from_cloud
from core.dispatcher import dispatch_intent
from core.utils import editable_input, flush_keyboard_buffer


def print_menu() -> None:
    print("\n[1] Voice Command (Push-to-Talk)")
    print("[2] Type Command")
    print("[q] Quit")


def run_cli() -> None:
    print("=" * 64 + "\n  VoxMate - Voice-Controlled Desktop Agent\n" + "=" * 64)
    build_app_index()

    while True:
        print_menu()
        try:
            choice = input("Select > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            break

        if choice in ("q", "quit", "exit"):
            break

        text, image_b64 = None, None

        if choice == "1":
            wav_path = record_push_to_talk()
            if not wav_path:
                continue
            print("[Whisper] Transcribing locally...")
            text = transcribe_audio(wav_path)
            try:
                os.remove(wav_path)
            except OSError:
                pass
            if not text:
                continue
            print(f'[Voice] Heard: "{text}"')
            flush_keyboard_buffer()
            try:
                text = editable_input("Edit command > ", default=text).strip()
            except (EOFError, KeyboardInterrupt):
                continue
        elif choice == "2":
            try:
                text = editable_input("Command > ").strip()
            except (EOFError, KeyboardInterrupt):
                continue
        else:
            continue

        if not text:
            continue

        try:
            img_path = input("Attach image? (path or Enter to skip): ").strip().strip("'\"")
            if img_path and os.path.exists(img_path):
                with open(img_path, "rb") as f:
                    image_b64 = base64.b64encode(f.read()).decode("utf-8")
                print(f"[Image] Attached {img_path}")
        except Exception as e:
            print(f"[Image] Error: {e}")

        print("[Cloud] Asking the LLM for an intent...")
        intent = get_intent_from_cloud(text, image_b64)
        if intent is None:
            continue
        print("[Cloud] Intent: " + json.dumps(intent, ensure_ascii=False))
        dispatch_intent(intent)