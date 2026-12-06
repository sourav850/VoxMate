---

### `PRIVACY.md`
```markdown
# Privacy Policy

**VoxMate** is built with a local-first, privacy-conscious architecture so your personal credentials, voice recordings, and desktop files remain under your control.

## Data Handling

### Voice & Speech-to-Text (`audio/`)
* **Local Processing:** All speech-to-text transcription runs locally on your CPU using `faster-whisper`.
* **No Audio Retention:** Temporary audio recordings created during Push-to-Talk or web microphone capture are deleted immediately after transcription. Your voice audio is never sent to an external speech API.

### Cloud Intent Routing & Vision (`brain/`)
* **Text & Image Payloads:** When you submit a command, your prompt text, recent active-session chat turns, and any image you explicitly attach (or the cropped WhatsApp header during call-icon detection) are sent to your configured inference provider (Groq) to determine the structured action.
* **No Background Screen Recording:** VoxMate does not continuously capture or upload screenshots in the background.

### Credentials & Local Storage
* **Environment Vault (`.env`):** API keys and Gmail App Passwords are stored locally in `.env`, which is excluded from version control via `.gitignore`.
* **Browser History:** Web UI chat history is saved strictly in your own browser's `localStorage` (`voxmate_sessions_v2`) and is never uploaded to any third-party server.
* **Generated Files:** Created Word and Excel documents are saved locally to `Desktop/AgentOutput`.

## Telemetry
VoxMate contains zero analytics, tracking beacons, or telemetry reporting.