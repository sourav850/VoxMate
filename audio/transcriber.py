from core.config import WHISPER_LANGUAGE, WHISPER_MODEL_SIZE

_whisper_model = None


def _get_whisper_model():
    global _whisper_model
    if _whisper_model is not None:
        return _whisper_model
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("[Whisper] faster-whisper is not installed.")
        return None

    print(f"[Whisper] Loading model '{WHISPER_MODEL_SIZE}' on CPU...")
    try:
        _whisper_model = WhisperModel(WHISPER_MODEL_SIZE, device="cpu", compute_type="int8")
    except Exception as e:
        print(f"[Whisper] Model load failed: {e}")
        return None
    return _whisper_model


def transcribe_audio(wav_path: str):
    model = _get_whisper_model()
    if model is None:
        return None
    try:
        segments, _ = model.transcribe(wav_path, beam_size=5, language=WHISPER_LANGUAGE)
        text = " ".join(seg.text.strip() for seg in segments).strip()
        return text or None
    except Exception as e:
        print(f"[Whisper] Transcription failed: {e}")
        return None