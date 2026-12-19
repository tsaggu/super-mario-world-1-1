"""Super Mario Bros. — World 1-1 (Python / Pygame-CE).

A complete, self-contained recreation of the original Super Mario Bros.
World 1-1 with procedural NES-style pixel art and synthesized 8-bit audio.
"""

__version__ = "1.0.0"
__all__ = ["run_game"]

from .game import main as run_game
