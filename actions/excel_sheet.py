import os

from core.config import OUTPUT_DIR
from core.utils import ensure_output_dir, open_file_with_default_app, sanitize_filename, timestamp


def handle_create_excel(payload: dict) -> None:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("[Excel] openpyxl is not installed.")
        return

    try:
        ensure_output_dir()
        filename = sanitize_filename(str(payload.get("filename") or f"spreadsheet_{timestamp()}"))
        if not filename.lower().endswith(".xlsx"):
            filename += ".xlsx"
        path = os.path.join(OUTPUT_DIR, filename)

        workbook = Workbook()
        sheet = workbook.active
        if sheet is None:
            return

        sheet_title = str(payload.get("sheet_name") or "Sheet1")
        for ch in "[]:*?/\\":
            sheet_title = sheet_title.replace(ch, "")
        sheet.title = (sheet_title or "Sheet1")[:31]

        headers = payload.get("headers") or []
        if headers:
            sheet.append([str(h) for h in headers])
            for cell in sheet[1]:
                cell.font = Font(bold=True)

        for row in payload.get("rows") or []:
            if isinstance(row, (list, tuple)):
                sheet.append(list(row))
            else:
                sheet.append([row])

        for i, column in enumerate(sheet.columns, 1):
            longest = max((len(str(c.value)) for c in column if c.value is not None), default=0)
            sheet.column_dimensions[get_column_letter(i)].width = min(max(10, longest + 2), 60)

        workbook.save(path)
        print(f"[Excel] Created {path}")
        open_file_with_default_app(path)
    except Exception as e:
        print(f"[Excel] Error: {e}")