# fonts.py
# Central font loader. Uses the bundled free fonts in assets/fonts/
# (Luckiest Guy for titles, Comic Neue for normal text).
# If a font file is missing the game falls back to the default pygame font,
# so it never crashes.

import os

import pygame

FONT_DIR = os.path.join("assets", "fonts")
TITLE_FILE = os.path.join(FONT_DIR, "LuckiestGuy-Regular.ttf")     # display font (CAPS)
BODY_FILE = os.path.join(FONT_DIR, "ComicNeue-Regular.ttf")
BODY_BOLD_FILE = os.path.join(FONT_DIR, "ComicNeue-Bold.ttf")

_cache = {}


def get_font(size, bold=False, display=False):
    """Return a cached font. display=True gives the cartoon title font."""
    key = (size, bold, display)
    if key in _cache:
        return _cache[key]
    if display:
        path = TITLE_FILE
    else:
        path = BODY_BOLD_FILE if bold else BODY_FILE
    try:
        if os.path.exists(path):
            font = pygame.font.Font(path, size)
        else:
            font = pygame.font.SysFont(None, size, bold=bold)
    except Exception:
        font = pygame.font.SysFont(None, size, bold=bold)
    _cache[key] = font
    return font
