# Contributing to VoxMate

Thank you for your interest in improving **VoxMate**! Contributions that add new desktop skills, improve reliability on Windows 11, or strengthen security are always welcome.

## Project Design Principles

* **Single-Responsibility Modules:** Keep each desktop capability isolated in its own file under `actions/` and register it in `core/dispatcher.py` and `api/schemas.py`.
* **No Hardcoded Secrets:** Never place API keys, email addresses, or passwords in source files. Always read configuration from `core/config.py` backed by `.env`.
* **Safety First:** Any new action that sends external communications, modifies files destructively, or triggers system power controls must include input validation and user confirmation.

## How to Contribute

### Reporting Bugs
1. Check existing issues to avoid duplicates.
2. Open a bug report using the repository template, including steps to reproduce, Windows/Python versions, and console output (with any secrets removed).

### Adding a New Action
1. Create a standalone handler module inside `actions/` (for example, `actions/media_control.py`).
2. Add the action schema to `SYSTEM_PROMPT` in `brain/prompts.py`.
3. Register the handler in `HANDLERS` inside `core/dispatcher.py`.
4. Add the action name to `ALLOWED_ACTIONS` in `api/schemas.py`.
5. Test both `--cli` and `--web` modes before opening a Pull Request.

### Pull Request Checklist
* [ ] Code follows PEP 8 with clear function names and type hints.
* [ ] No `.env`, `__pycache__`, or personal logs are included in the commit.
* [ ] Existing actions and security headers continue to pass verification.