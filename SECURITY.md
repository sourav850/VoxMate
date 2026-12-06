# Security Policy

## Built-In Protections

VoxMate executes real desktop actions on Windows 11 and enforces layered controls in `api/security.py`, `api/schemas.py`, and `actions/whatsapp/popup.py`:

* **Localhost Binding:** By default, `main.py` binds the FastAPI server to `127.0.0.1:8000` so it is not exposed to external network interfaces.
* **Strict Action Allowlist:** Only the 8 verified action schemas defined in `ALLOWED_ACTIONS` can be dispatched; arbitrary shell or code execution is not exposed to the LLM.
* **Human-in-the-Loop Call Confirmation:** Outbound WhatsApp audio and video calls require an explicit click on **Yes** in an isolated frosted-glass confirmation dialog before dialing.
* **CSRF & Origin Validation:** `POST /api/*` requests require custom anti-CSRF headers (`X-VoxMate-Request` or `X-Requested-With`) and restrict CORS to localhost origins.
* **Optional Session Token:** Setting `VOXMATE_API_TOKEN` in `.env` enforces constant-time (`hmac.compare_digest`) `X-VoxMate-Token` authentication on all API endpoints.
* **Rate Limiting & Payload Caps:** Requests are capped at 30 per minute per client IP, text inputs at 2,000 characters, image uploads at 5 MB, and voice uploads at 10 MB.
* **Sensitive File & Secret Protection:** Direct HTTP requests for `.env`, `.py`, `.pyc`, `.log`, `.db`, `.git`, or `__pycache__` return `403 Forbidden`, and outbound command logs are scrubbed for API keys and passwords before being returned to the browser.

## Reporting a Vulnerability

If you discover a security vulnerability in VoxMate:

1. **Do not** open a public GitHub issue containing exploit details or credentials.
2. Report the issue privately to the repository maintainer with steps to reproduce and the affected module.
3. If an API key or Gmail App Password is ever accidentally exposed, revoke and rotate it immediately.