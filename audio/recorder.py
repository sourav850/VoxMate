import os
import tempfile

from core.config import SAMPLE_RATE
from core.utils import flush_keyboard_buffer


def record_push_to_talk():
    try:
        import keyboard
        import numpy as np
        import sounddevice as sd
        import soundfile as sf
    except ImportError as e:
        print(f"[Voice] Missing audio dependency ({e}).")
        return None

    print("\n[Voice] Hold [SPACE] to record...")
    try:
        keyboard.wait("space")
    except Exception as e:
        print(f"[Voice] Global keyboard hook failed: {e}")
        return None

    print("[Voice] Recording... release [SPACE] to stop.")
    frames = []

    def _audio_callback(indata, frame_count, time_info, status):
        if status:
            print(f"[Voice] Audio warning: {status}")
        frames.append(indata.copy())

    try:
        with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16", callback=_audio_callback):
            while keyboard.is_pressed("space"):
                sd.sleep(40)
    except Exception as e:
        print(f"[Voice] Microphone error: {e}")
        return None
    finally:
        flush_keyboard_buffer()

    if not frames:
        return None

    audio = np.concatenate(frames, axis=0)
    if len(audio) < SAMPLE_RATE * 0.3:
        return None

    wav_path = os.path.join(tempfile.gettempdir(), "agent_ptt_input.wav")
    try:
        sf.write(wav_path, audio, SAMPLE_RATE)
    except Exception:
        return None
    return wav_path