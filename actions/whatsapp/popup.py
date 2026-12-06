import os
import subprocess
import sys


def confirm_call_popup(contact_name: str, call_type: str = "video") -> bool:
    """Runs this module as an isolated subprocess so Tcl/Tk exits cleanly via os._exit."""
    try:
        proc = subprocess.run(
            [sys.executable, os.path.abspath(__file__), str(contact_name)],
            timeout=120,
        )
        return proc.returncode == 0
    except Exception as e:
        print(f"[Popup] Confirmation error: {e}")
        return False


def _rounded_rect_points(x1, y1, x2, y2, r):
    return [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1,
        x2, y1, x2, y1 + r, x2, y1 + r, x2, y2 - r,
        x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2,
        x1 + r, y2, x1 + r, y2, x1, y2, x1, y2 - r,
        x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1,
    ]


def _run_dialog(contact_name: str) -> None:
    import tkinter as tk
    from PIL import Image, ImageDraw, ImageFilter, ImageGrab, ImageTk

    root = tk.Tk()
    root.title("Confirm Call")
    root.overrideredirect(True)
    root.attributes("-topmost", True)

    width, height = 440, 215
    corner_radius = 28
    pos_x = (root.winfo_screenwidth() - width) // 2
    pos_y = (root.winfo_screenheight() - height) // 2
    root.geometry(f"{width}x{height}+{pos_x}+{pos_y}")

    chroma_key = "#010101"
    root.configure(bg=chroma_key)
    root.attributes("-transparentcolor", chroma_key)

    try:
        bg_crop = ImageGrab.grab(bbox=(pos_x, pos_y, pos_x + width, pos_y + height))
        blurred_bg = bg_crop.filter(ImageFilter.GaussianBlur(radius=14)).convert("RGBA")
        tint_overlay = Image.new("RGBA", (width, height), (36, 39, 46, 178))
        frosted_glass = Image.alpha_composite(blurred_bg, tint_overlay)
    except Exception:
        frosted_glass = Image.new("RGBA", (width, height), (36, 39, 46, 235))

    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - 1, height - 1), radius=corner_radius, fill=255)

    final_bg = Image.new("RGBA", (width, height), (1, 1, 1, 255))
    final_bg.paste(frosted_glass, (0, 0), mask)
    ImageDraw.Draw(final_bg).rounded_rectangle(
        (0, 0, width - 1, height - 1),
        radius=corner_radius,
        outline=(120, 126, 140, 115),
        width=2,
    )

    bg_photo = ImageTk.PhotoImage(final_bg)

    canvas = tk.Canvas(root, width=width, height=height, bg=chroma_key, highlightthickness=0, bd=0)
    canvas.pack(fill="both", expand=True)
    canvas.create_image(0, 0, image=bg_photo, anchor="nw")
    canvas.create_text(
        width // 2, 68,
        text=f"Do you want to call {contact_name}?",
        fill="#ffffff",
        font=("Segoe UI Variable Display", 13, "bold"),
        width=width - 50,
        justify="center",
    )

    base_fill, base_outline, base_text = "#353942", "#525763", "#e4e7ec"
    hover_fill, hover_outline, hover_text = "#0A84FF", "#47A1FF", "#ffffff"
    pending_jobs = []

    def _finish(val: bool) -> None:
        for job in pending_jobs:
            try:
                root.after_cancel(job)
            except Exception:
                pass
        os._exit(0 if val else 1)

    def _create_button(cx, cy, bw, bh, label, is_yes):
        state = {"scale": 0, "job": None}
        btn_radius = 14
        pts = _rounded_rect_points(cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2, btn_radius)
        rect_id = canvas.create_polygon(pts, smooth=True, fill=base_fill, outline=base_outline, width=1.5)
        text_id = canvas.create_text(cx, cy, text=label, fill=base_text, font=("Segoe UI Variable Display", 11, "bold"))

        def _animate(target):
            if state["job"]:
                try:
                    root.after_cancel(state["job"])
                except Exception:
                    pass
            step = 1 if target > state["scale"] else -1
            if state["scale"] != target:
                state["scale"] += step
                s = state["scale"]
                x1 = cx - (bw // 2) - (s * 1.6)
                y1 = cy - (bh // 2) - (s * 1.0) - (s * 0.6)
                x2 = cx + (bw // 2) + (s * 1.6)
                y2 = cy + (bh // 2) + (s * 1.0) - (s * 0.6)
                canvas.coords(rect_id, *_rounded_rect_points(x1, y1, x2, y2, btn_radius))
                canvas.coords(text_id, cx, cy - (s * 0.6))
                font_size = 12 if s >= 2 else 11
                canvas.itemconfig(text_id, font=("Segoe UI Variable Display", font_size, "bold"))
                job_id = root.after(12, lambda: _animate(target))
                state["job"] = job_id
                pending_jobs.append(job_id)

        def _on_enter(_):
            canvas.config(cursor="hand2")
            canvas.itemconfig(rect_id, fill=hover_fill, outline=hover_outline)
            canvas.itemconfig(text_id, fill=hover_text)
            _animate(3)

        def _on_leave(_):
            canvas.config(cursor="")
            canvas.itemconfig(rect_id, fill=base_fill, outline=base_outline)
            canvas.itemconfig(text_id, fill=base_text)
            _animate(0)

        for item in (rect_id, text_id):
            canvas.tag_bind(item, "<Enter>", _on_enter)
            canvas.tag_bind(item, "<Leave>", _on_leave)
            canvas.tag_bind(item, "<ButtonRelease-1>", lambda _: _finish(is_yes))

    _create_button(cx=130, cy=155, bw=136, bh=44, label="No", is_yes=False)
    _create_button(cx=310, cy=155, bw=136, bh=44, label="Yes", is_yes=True)

    root.bind("<Return>", lambda _: _finish(True))
    root.bind("<Escape>", lambda _: _finish(False))
    try:
        root.focus_force()
    except Exception:
        pass
    root.mainloop()
    os._exit(1)


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "this contact"
    _run_dialog(name)