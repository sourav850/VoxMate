#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
main.py — VoxMate Entry Point
═══════════════════════════════════════════════════════════════════════════════

Launches VoxMate in either Web UI mode (FastAPI + uvicorn on localhost) or
interactive CLI mode (Push-to-Talk + typed commands).

Usage:
    python main.py              # Start Web UI server (default)
    python main.py --web        # Start Web UI server explicitly
    python main.py --cli        # Start interactive terminal CLI
"""

from __future__ import annotations

import argparse
import sys

# Ensure core.config runs first so .env is loaded and DPI awareness is set
import core.config  # noqa: F401


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="VoxMate — Personal Voice and Desktop Assistant for Windows 11"
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--web",
        action="store_true",
        help="Run the FastAPI web server (default)",
    )
    mode_group.add_argument(
        "--cli",
        action="store_true",
        help="Run the interactive terminal CLI",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host interface for web mode (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for web mode (default: 8000)",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()

    if args.cli:
        from cli.interface import run_cli

        run_cli()
        return

    try:
        import uvicorn
    except ImportError:
        print("[Main] uvicorn is not installed. Run: pip install fastapi uvicorn")
        sys.exit(1)

    uvicorn.run(
        "api.server:app",
        host=args.host,
        port=args.port,
        reload=False,
    )


if __name__ == "__main__":
    main()