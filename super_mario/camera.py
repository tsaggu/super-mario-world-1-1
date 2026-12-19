"""Authentic one-way scrolling NES camera for Super Mario Bros. World 1-1."""

from __future__ import annotations

from . import constants as C


class Camera:
    """Horizontal camera that scrolls right with Mario and never backtracks."""

    def __init__(self, level_pixel_width: int, allow_backtrack: bool = False) -> None:
        self.x: float = 0.0
        self.level_pixel_width = level_pixel_width
        self.allow_backtrack = allow_backtrack

    def reset(self, x: float = 0.0, level_pixel_width: int | None = None) -> None:
        if level_pixel_width is not None:
            self.level_pixel_width = level_pixel_width
        max_x = max(0.0, float(self.level_pixel_width - C.NES_WIDTH))
        self.x = max(0.0, min(x, max_x))

    def update(self, target_x: float) -> None:
        max_x = max(0.0, float(self.level_pixel_width - C.NES_WIDTH))
        desired = target_x - C.NES_WIDTH * 0.42
        if self.allow_backtrack:
            self.x = max(0.0, min(desired, max_x))
        else:
            if desired > self.x:
                self.x = min(desired, max_x)

    @property
    def int_x(self) -> int:
        return int(round(self.x))
