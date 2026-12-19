#!/usr/bin/env python3
"""One-command launcher for Super Mario Bros. — World 1-1.

Usage:
    python3 play.py
"""

from __future__ import annotations

import sys


def _check_dependencies() -> None:
    try:
        import pygame  # noqa: F401
    except ModuleNotFoundError:
        print(
            "Pygame is required to play Super Mario Bros. World 1-1.\n"
            "Install it with:\n"
            "    pip install -r requirements.txt\n"
            "or:\n"
            "    pip install pygame-ce",
            file=sys.stderr,
        )
        sys.exit(1)


def main() -> None:
    _check_dependencies()
    from super_mario.game import main as run_game

    run_game()


if __name__ == "__main__":
    main()
