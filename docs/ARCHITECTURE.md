# VoxMate Architecture Guide

This document explains how VoxMate is organized into independent modules and how requests flow from user input to Windows 11 desktop automation.

---

## High-Level System Overview

VoxMate separates presentation, security, speech processing, intent routing, and desktop execution into decoupled packages:

1. **Entry Point (`main.py`)** — Initializes configuration (`.env` + Windows DPI awareness) and launches either the FastAPI web server (`--web`) or the terminal menu (`--cli`).
2. **The Front Desk (`web/index.html`)** — Browser chat interface where users type commands, hold the mic to record speech, attach images, and manage saved local chat sessions.
3. **The Security Gatekeeper (`api/`)** — Hardened FastAPI layer (`server.py`, `security.py`, `schemas.py`) that enforces origin checks, CSRF headers, optional session tokens, rate limits, action allowlists, single-task execution locking, and secret redaction.
4. **The Ears (`audio/`)** — Local speech capture (`recorder.py`) and offline CPU transcription (`transcriber.py`) powered by `faster-whisper`.
5. **The Brain (`brain/`)** — Intent router (`router.py`) and structured prompt schemas (`prompts.py`) that turn multi-turn text and image inputs into validated JSON action payloads via Groq.
6. **The Hands (`actions/` & `core/dispatcher.py`)** — Standalone task modules for email, Word, Excel, app launching, web search, general chat, and WhatsApp messaging/calling.

---

## Request Pipeline

```text
+-------------------------------------------------------------------+
|                        YOU (User on PC)                           |
|          Type a message  |  Hold mic to speak  |  Attach image    |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                 1. THE FRONT DESK (web/index.html)                |
|   - Runs in your browser ([http://127.0.0.1:8000](http://127.0.0.1:8000))                  |
|   - Stores chat sessions in browser localStorage                  |
|   - Sends recent session turns + security headers to /api/command |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|               2. THE SECURITY GATEKEEPER (api/)                   |
|   - security.py: Rate limit (30/min), CSRF/Token check, CSP,      |
|     file shield (.env/.py/.git), and output secret redaction      |
|   - schemas.py:  Validates prompt length, image size, & allowlist |
|   - server.py:   Serializes desktop execution via _execution_lock |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|               3. THE BRAIN & EARS (audio/ + brain/)               |
|   - audio/transcriber.py: Local Faster-Whisper STT (offline)      |
|   - brain/router.py:      Sends system prompt + recent history +  |
|                           optional image to Groq and extracts JSON|
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|           4. THE HANDS (core/dispatcher.py -> actions/)           |
|   - email_sender.py       -> Gmail SMTP_SSL                       |
|   - word_doc.py           -> Desktop/AgentOutput/*.docx           |
|   - excel_sheet.py        -> Desktop/AgentOutput/*.xlsx           |
|   - app_launcher.py       -> Registry / Start Menu / PATH launch  |
|   - web_search.py         -> Direct browser search URL            |
|   - whatsapp/             -> UIA + Vision AI + isolated Tk popup  |
|   - general_chat.py       -> Conversational & vision Q&A          |
+-------------------------------------------------------------------+