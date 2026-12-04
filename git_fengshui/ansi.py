"""Zero-dependency ANSI terminal styling for git-fengshui."""

from __future__ import annotations

import os
import sys

from git_fengshui.elements import Element
from git_fengshui.hash_oracle import FortuneLevel

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
AMBER = "\033[33m"
CYAN = "\033[96m"
WHITE = "\033[97m"
MAGENTA = "\033[95m"

ELEMENT_COLOR: dict[Element, str] = {
    Element.METAL: WHITE,
    Element.WOOD: GREEN,
    Element.WATER: CYAN,
    Element.FIRE: RED,
    Element.EARTH: AMBER,
}

FORTUNE_COLOR: dict[FortuneLevel, str] = {
    FortuneLevel.GREAT_FORTUNE: BOLD + YELLOW,
    FortuneLevel.GOOD_FORTUNE: GREEN,
    FortuneLevel.NEUTRAL: CYAN,
    FortuneLevel.UNLUCKY: YELLOW,
    FortuneLevel.CURSED: BOLD + RED,
}


def should_use_color(force_color: bool = False, no_color: bool = False) -> bool:
    """Resolve whether ANSI colors should be emitted (respects NO_COLOR / FORCE_COLOR)."""
    if no_color:
        return False
    if force_color:
        return True
    if os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("FORCE_COLOR") not in (None, "", "0"):
        return True
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


class Styler:
    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def paint(self, text: str, *codes: str) -> str:
        if not self.enabled or not codes:
            return text
        return f"{''.join(codes)}{text}{RESET}"

    def bold(self, text: str) -> str:
        return self.paint(text, BOLD)

    def dim(self, text: str) -> str:
        return self.paint(text, DIM)

    def element(self, el: Element, text: str) -> str:
        return self.paint(text, ELEMENT_COLOR[el])

    def fortune(self, level: FortuneLevel, text: str) -> str:
        return self.paint(text, FORTUNE_COLOR[level])

    def warning(self, text: str) -> str:
        return self.paint(text, BOLD, RED)

    def gold(self, text: str) -> str:
        return self.paint(text, BOLD, YELLOW)

    def highlight_prefix(self, full_hash: str, prefix: str) -> str:
        if not self.enabled or not full_hash.lower().startswith(prefix.lower()):
            return full_hash
        n = len(prefix)
        return f"{BOLD}{YELLOW}{full_hash[:n]}{RESET}{full_hash[n:]}"
