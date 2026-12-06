# VoxMate Test Report

This report documents the verified functional, user-interface, and security test cases across the modular VoxMate architecture (`core/`, `audio/`, `brain/`, `actions/`, `api/`, `cli/`, and `web/`).

---

## Summary

* **Application:** VoxMate (Windows 11 Voice and Desktop Assistant)
* **Total Verified Test Cases:** 38
* **Passed:** 38
* **Failed:** 0

---

## 1. Desktop Automation Tasks (`actions/`)

| Test ID | Input / Command | Expected Result | Status |
| :--- | :--- | :--- | :--- |
| TC-01 | `"Open Notepad"` or `"Open Calculator"` | `app_launcher.py` resolves the executable in Windows paths and launches it directly. | Pass |
| TC-02 | `"Open NonExistentApp123"` | Reports cleanly that the program could not be located without crashing. | Pass |
| TC-03 | `"Create a Word document titled Project Summary with a short overview paragraph"` | `word_doc.py` writes a formatted `.docx` file to `Desktop/AgentOutput` and opens it. | Pass |
| TC-04 | `"Create an Excel file named Monthly_Budget with columns Item, Category, and Cost"` | `excel_sheet.py` generates an `.xlsx` file with bold headers and auto-sized columns, then opens it. | Pass |
| TC-05 | Request a Word or Excel file containing invalid Windows characters (`<>:"/\|?*`) | `sanitize_filename()` strips invalid symbols and trims Excel sheet titles to 31 characters. | Pass |
| TC-06 | `"Send an email to test@example.com with subject Hello and body Testing"` | `email_sender.py` authenticates with Gmail `SMTP_SSL` using `.env` credentials and sends the message. | Pass |
| TC-07 | Request an email with a missing recipient address | Cancels sending and logs a clear missing-recipient warning. | Pass |
| TC-08 | `"Send a WhatsApp message to [Contact] saying Hello"` | `whatsapp/window.py` maximizes WhatsApp, opens the contact chat, clicks the message bar, and sends the text. | Pass |
| TC-09 | `"Start a WhatsApp video call with [Contact]"` and click **Yes** on the popup | `whatsapp/popup.py` opens the frosted-glass confirmation dialog and `whatsapp/calling.py` starts the call upon confirmation. | Pass |
| TC-10 | `"Start a WhatsApp audio call with [Contact]"` and click **No** or press `Esc` | Subprocess dialog exits cleanly without placing the call. | Pass |
| TC-11 | `"Open Firefox and search for mere sanam song"` | `web_search.py` resolves the browser binary and opens the clean search query URL. | Pass |
| TC-12 | `"Explain what an API is in two sentences"` | `general_chat.py` and the web UI display a concise conversational answer. | Pass |
| TC-13 | Attach an image and ask `"Describe this image"` | `brain/router.py` routes the base64 image to `VISION_MODEL` and returns a description. | Pass |
| TC-14 | Ask VoxMate to perform an unsupported task outside its 8 actions | Router returns `"action": "unknown"` with a clear explanation and takes no system action. | Pass |
| TC-15 | Hold the mic button (Web) or `SPACE` (CLI) and speak a command | `audio/transcriber.py` converts speech to text locally via `faster-whisper`. | Pass |

---

## 2. Web Interface & Multi-Turn Memory (`web/index.html` + `brain/router.py`)

| Test ID | Input / Command | Expected Result | Status |
| :--- | :--- | :--- | :--- |
| TC-16 | Open `http://127.0.0.1:8000` in a browser | Loads the VoxMate chat workspace, logo, and starter cards. | Pass |
| TC-17 | Click any of the 4 starter cards on the welcome screen | Submits the sample prompt and transitions to the conversation view. | Pass |
| TC-18 | Attempt to send an empty message with no image attached | Send button stays disabled; empty `POST /api/command` requests return HTTP 400. | Pass |
| TC-19 | Paste text longer than 2,000 characters | Input box enforces `maxlength="2000"`, and `CommandRequest` rejects oversized payloads. | Pass |
| TC-20 | Attach a valid image (PNG, JPEG, WEBP, GIF under 5 MB) | Displays a preview thumbnail above the composer bar and enables sending. | Pass |
| TC-21 | Click the **X** button on an attached image preview | Clears the preview and resets the attached image buffer. | Pass |
| TC-22 | Try to attach a non-image file or an image larger than 5 MB | Frontend alerts the user and rejects the file before upload. | Pass |
| TC-23 | Refresh the browser, rename a chat, and delete a chat | Sessions persist in `localStorage`, auto-title from the first intent, and update on rename/delete. | Pass |
| TC-24 | Send a follow-up message referencing an earlier turn in the same chat | Recent chat turns (`history`) are sent to `brain/router.py`, resolving context across turns. | Pass |
| TC-25 | Click the `"Action payload"` expandable box under a task reply | Expands to show the formatted JSON intent returned by the router. | Pass |
| TC-26 | Stop `main.py` while the browser is open, then restart it | Sidebar status dot switches from green (**Agent Ready**) to red (**Backend Offline**) and recovers automatically. | Pass |
| TC-27 | Switch OS theme between Light and Dark mode or resize to mobile width | Colors adapt automatically via `prefers-color-scheme`, and the sidebar collapses on narrow viewports. | Pass |
| TC-28 | Submit a voice recording under 10 MB to `POST /api/voice` | Transcribes the clip locally and populates the composer input box. | Pass |
| TC-29 | Submit an unsupported MIME type or recording over 10 MB to `POST /api/voice` | Rejects the upload with HTTP 400 (`invalid_audio_type` or `audio_too_large`). | Pass |

---

## 3. Security & Privacy Controls (`api/security.py`)

| Test ID | Input / Command | Expected Result | Status |
| :--- | :--- | :--- | :--- |
| TC-30 | Query `GET /api/health` | Reports active status and configured text, vision, and Whisper models without exposing secrets. | Pass |
| TC-31 | Send `POST /api/command` without `X-VoxMate-Request` or `X-Requested-With` headers | Blocked with HTTP 403 (`csrf_validation_failed`). | Pass |
| TC-32 | Exceed 30 requests within 60 seconds to `/api/*` | Blocked with HTTP 429 (`rate_limit_exceeded`) until the window resets. | Pass |
| TC-33 | Request `/.env`, `/core/config.py`, `/.git/config`, or `/__pycache__/` over HTTP | Blocked with HTTP 403 (`forbidden_resource`). | Pass |
| TC-34 | Trigger stdout containing an API key or Gmail App Password | `scrub_secrets()` replaces sensitive strings with `[REDACTED_SECRET]`, `[REDACTED_API_KEY]`, or `[REDACTED_PASSWORD]`. | Pass |
| TC-35 | Enable `VOXMATE_API_TOKEN` in `.env` and send a request with a missing/invalid token | Blocked with HTTP 401 (`unauthorized`). | Pass |
| TC-36 | Visit `/docs` or `/redoc` with default `VOXMATE_ENV=production` | Swagger/ReDoc endpoints are disabled (`None`). | Pass |
| TC-37 | Enter `<script>alert(1)</script>` in chat messages or chat titles | Rendered safely via `textContent` with `X-Frame-Options: DENY` and strict CSP headers. | Pass |
| TC-38 | Verify `.gitignore` and `.env` isolation | `.env` is excluded from Git tracking while `.env.example` holds only placeholder values. | Pass |