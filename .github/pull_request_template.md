## Description
Please include a summary of the changes, the motivation behind them, and any new dependencies added to `requirements.txt`.

Fixes # (issue)

## Type of Change
- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New desktop action or feature (non-breaking change that adds functionality)
- [ ] Security or hardening improvement
- [ ] Documentation update

## Verification Checklist
- [ ] Tested in Web UI mode (`python main.py`)
- [ ] Tested in Terminal CLI mode (`python main.py --cli`)
- [ ] New actions are registered in `brain/prompts.py`, `core/dispatcher.py`, and `api/schemas.py`
- [ ] Verified no `.env` secrets, `__pycache__`, or personal data are included in the diff