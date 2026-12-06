# VoxMate — Personal Voice and Desktop Assistant for Windows 11

VoxMate is a modular desktop assistant for Windows 11 that automates everyday computer tasks through voice, text, or image attachments. Instead of clicking through menus, opening apps, and formatting files manually, you tell VoxMate what you need in plain English, and it executes the action locally on your PC.

You can interact with VoxMate through a responsive glassmorphic web chat interface in your browser or directly from a terminal menu with Push-to-Talk voice support.

---

## Core Capabilities

VoxMate understands natural, multi-turn requests and performs eight desktop actions:

1. **Send Emails (`actions/email_sender.py`)**
   Drafts and sends emails securely via Gmail SMTP (`SMTP_SSL`).
   * *Example:* `"Send an email to alex@example.com saying I will be 10 minutes late to the meeting."`

2. **Create Word Documents (`actions/word_doc.py`)**
   Generates formatted `.docx` files with headings and paragraphs, saves them to `Desktop/AgentOutput`, and opens them automatically.
   * *Example:* `"Create a Word document titled Project Summary with a short overview of our quarterly goals."`

3. **Build Excel Spreadsheets (`actions/excel_sheet.py`)**
   Creates `.xlsx` workbooks with bold column headers and auto-fitted column widths, saves them to `Desktop/AgentOutput`, and opens them.
   * *Example:* `"Create an Excel file named Monthly_Budget with columns Item, Category, and Cost."`

4. **Send WhatsApp Messages (`actions/whatsapp/messaging.py`)**
   Focuses WhatsApp Desktop, locates the contact chat, types your message, and sends it hands-free.
   * *Example:* `"Send a WhatsApp message to Rahul saying I have reached the station."`

5. **Make WhatsApp Audio & Video Calls (`actions/whatsapp/calling.py`)**
   Opens the contact chat and displays an isolated frosted-glass confirmation popup (`"Do you want to call [Name]?"`) before locating and clicking the call icon via UI Automation, Vision AI, or calibrated coordinates.
   * *Example:* `"Start a WhatsApp video call with Mom."`

6. **Launch Installed Applications (`actions/app_launcher.py`)**
   Indexes Windows Start Menu shortcuts, Program Files, system `PATH`, and Registry App Paths on startup to launch apps directly without touching the Windows Search bar.
   * *Example:* `"Open Notepad"` or `"Open Calculator."`

7. **Search the Web (`actions/web_search.py`)**
   Launches your preferred browser (`Chrome`, `Firefox`, `Edge`, `Brave`, or system default) directly to search results on Google, Bing, DuckDuckGo, or YouTube.
   * *Example:* `"Open Firefox and search YouTube for relaxing piano music."`

8. **Multi-Turn Chat & Vision Q&A (`actions/general_chat.py` & `brain/router.py`)**
   Remembers recent messages in your active chat session for follow-up commands and analyzes uploaded images (PNG, JPEG, WEBP, GIF up to 5 MB).
   * *Example:* Attach a receipt image and ask, `"Summarize this receipt and email it to me."`

---

## Project Structure

```text
VoxMate/
├── main.py                      # Unified entry point (--web or --cli)
├── requirements.txt             # Python dependencies
├── .env.example                 # Safe environment variable template
├── .gitignore                   # Excludes .env, caches, logs, and temp audio
├── LICENSE                      # MIT License
├── README.md                    # Project overview and setup instructions
├── PRIVACY.md                   # Local-first audio and data privacy policy
├── SECURITY.md                  # Security architecture and vulnerability reporting
├── CONTRIBUTING.md              # Contribution and code style guidelines
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   └── bug_report.yml
│   └── pull_request_template.md
├── docs/
│   ├── ARCHITECTURE.md          # Modular system architecture guide
│   ├── TEST_REPORT.md           # Verified test cases and security checks
│   └── TODO.md                  # Planned features and roadmap
├── core/
│   ├── config.py                # Loads .env settings and configures Windows DPI awareness
│   ├── utils.py                 # Shared helpers (filename sanitization, URL cleanup, input)
│   └── dispatcher.py            # Central action registry and intent dispatcher
├── audio/
│   ├── recorder.py              # Push-to-Talk microphone capture (CLI)
│   └── transcriber.py           # Local Faster-Whisper speech-to-text engine
├── brain/
│   ├── prompts.py               # Intent router system prompt and JSON schemas
│   └── router.py                # Groq LLM/Vision client, multi-turn history & JSON parser
├── actions/
│   ├── app_launcher.py          # Windows app discovery and execution
│   ├── email_sender.py          # Gmail SMTP sender
│   ├── excel_sheet.py           # .xlsx workbook generator
│   ├── general_chat.py          # Conversational response formatter
│   ├── web_search.py            # Browser and search engine launcher
│   ├── word_doc.py              # .docx document generator
│   └── whatsapp/
│       ├── window.py            # WhatsApp focus, maximize, and contact search
│       ├── vision.py            # Vision AI call-icon coordinate detector
│       ├── popup.py             # Isolated frosted-glass Tkinter call confirmation dialog
│       ├── messaging.py         # WhatsApp message handler
│       └── calling.py           # WhatsApp audio/video call handler
├── api/
│   ├── schemas.py               # Pydantic validation models and action allowlist
│   ├── security.py              # Secret scrubbing, rate limiting, CSRF & token middleware
│   └── server.py                # FastAPI application and /api/* endpoints
├── cli/
│   └── interface.py             # Interactive terminal menu loop
└── web/
    └── index.html               # Responsive browser chat frontend