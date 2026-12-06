# VoxMate To-Do List

Planned upgrades and feature milestones for VoxMate, organized by priority.

---

## Priority 1: Core Hands-Free Upgrades

### 1. Continuous Voice Listening
- [ ] Add a background wake-word listener (e.g., `"Hey VoxMate"`) in `audio/` so users do not need to hold the microphone button or `SPACE`.
- [ ] Integrate Voice Activity Detection (Silero VAD) to detect speech start and end automatically.
- [ ] Feed detected speech segments directly into `audio/transcriber.py`.
- [ ] Add a continuous-listening toggle in `web/index.html`.

### 2. Spoken AI Feedback (Text-to-Speech)
- [ ] Add a local TTS module under `audio/` (e.g., `piper-tts` or `edge-tts`) so VoxMate speaks concise confirmations after completing actions.
- [ ] Mute or pause microphone capture during TTS playback to prevent self-triggering.
- [ ] Add a mute/unmute toggle in the web UI header.

### 3. Expanded File Creation & Local Search
- [ ] Add handlers in `actions/` for `.txt`, `.md`, `.pdf`, and `.pptx` file generation.
- [ ] Add commands to create, rename, and move folders.
- [ ] Add a local file search action to locate and open existing user files by name.
- [ ] Support custom output directories per request in addition to `Desktop/AgentOutput`.

### 4. Live Browser Surfing
- [ ] Add a Playwright-based browser automation module in `actions/` for active tab and page control.
- [ ] Support tab commands: open new tab, close tab, and switch tabs.
- [ ] Support page navigation commands: scroll up/down, back, forward, and refresh.
- [ ] Support clicking specific links, buttons, or inputs on the active page by voice.

---

## Priority 2: Smarter Assistant Capabilities

### 5. Multi-Step Task Chaining
- [ ] Extend `brain/prompts.py` and `core/dispatcher.py` to support sequential action lists (e.g., `"Create a project summary Word doc and email it to Alex"`).
- [ ] Stream step-by-step progress updates back to the web UI.

### 6. Screen-Aware Assistant ("Look at My Screen")
- [ ] Add an `analyze_screen` action in `actions/` that captures the active monitor on demand and queries `VISION_MODEL`.
- [ ] Allow users to ask questions about open windows or error messages without manually attaching a screenshot.

---

## Priority 3: Windows System & Productivity Controls

### 7. Windows System & Window Controls
- [ ] Add `actions/system_control.py` for volume (up, down, mute) and screen brightness.
- [ ] Add window management commands (minimize, maximize, close active window, switch apps, snap windows).
- [ ] Add screenshot capture and confirmation-gated lock/sleep commands.

### 8. Media, Clipboard & Reminders
- [ ] Add media playback controls (play/pause, next track, previous track).
- [ ] Add clipboard summarization and quick-note saving actions.
- [ ] Add local countdown timers and Windows desktop notification reminders.