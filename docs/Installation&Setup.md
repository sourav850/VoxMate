# Installation & Setup Guide

Follow these steps to install, configure, and run **VoxMate** on your Windows machine.

---

## Prerequisites

* **OS:** Windows 11 (or Windows 10)
* **Python:** Python 3.10 or newer
* **Groq API Key:** Required for intent routing and vision analysis (get one at [console.groq.com](https://console.groq.com/))
* **Gmail App Password** *(optional)*: Required if using the `send_email` action
* **WhatsApp Desktop** *(optional)*: Required and signed in if using `send_whatsapp` or `whatsapp_call`

---

## Installation & Setup

1. **Clone the repository**
   ```bash
   git clone [https://github.com/your-username/VoxMate.git](https://github.com/your-username/VoxMate.git)
   cd VoxMate

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   
4. **Configure environment variables**
   ```bash
   copy .env.example .env
   ```
   Open .env and fill in your AGENT_API_KEY, AGENT_SENDER_EMAIL, and AGENT_SENDER_APP_PASSWORD. Never commit .env to GitHub.
   
5. **Running VoxMate**
   1. *Web UI Mode (Default)*
   ```bash
   python main.py
   ```
   Open http://127.0.0.1:8000 in your browser. Verify that the sidebar indicator turns green (Agent Ready).
   
   2. *Terminal CLI Mode*
   ```bash
   python main.py --cli
   ```
   Press 1 and hold SPACE to speak a command, or press 2 to type a command directly.