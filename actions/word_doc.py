import os

from core.config import OUTPUT_DIR
from core.utils import ensure_output_dir, open_file_with_default_app, sanitize_filename, timestamp


def handle_create_word_doc(payload: dict) -> None:
    try:
        from docx import Document
    except ImportError:
        print("[Word] python-docx is not installed.")
        return

    try:
        ensure_output_dir()
        filename = sanitize_filename(str(payload.get("filename") or f"document_{timestamp()}"))
        if not filename.lower().endswith(".docx"):
            filename += ".docx"
        path = os.path.join(OUTPUT_DIR, filename)

        doc = Document()
        title = payload.get("title")
        if title:
            doc.add_heading(str(title), level=1)

        paragraphs = payload.get("paragraphs") or []
        if isinstance(paragraphs, str):
            paragraphs = [paragraphs]
        for paragraph in paragraphs:
            doc.add_paragraph(str(paragraph))

        doc.save(path)
        print(f"[Word] Created {path}")
        open_file_with_default_app(path)
    except Exception as e:
        print(f"[Word] Error: {e}")