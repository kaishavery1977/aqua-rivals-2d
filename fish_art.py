# fish_art.py
# Draws the fish sprites. Everything is generated with pygame shapes using
# supersampling (draw big, shrink down) so the fish look smooth and rounded
# - a simple "3D" look: shaded body, fins, glossy highlight, eye and shadow.

import math

import pygame
import settings

_SS = 3            # supersampling factor (draw 3x big, then shrink)
_cache = {}


# ---------- small colour helpers ----------
def _clamp(v):
    return max(0, min(255, int(v)))


def _shade(color, factor):
    """Return the colour darker (factor < 1) or lighter (factor > 1)."""
    return (_clamp(color[0] * factor), _clamp(color[1] * factor), _clamp(color[2] * factor))


def _mix(c1, c2, t):
    return (_clamp(c1[0] + (c2[0] - c1[0]) * t),
            _clamp(c1[1] + (c2[1] - c1[1]) * t),
            _clamp(c1[2] + (c2[2] - c1[2]) * t))


def _shaded_ellipse(surf, cx, cy, rx, ry, top, bottom):
    """An ellipse filled with a smooth vertical gradient (round 3D look)."""
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        if abs(dy) >= 1:
            continue
        half = rx * math.sqrt(1 - dy * dy)
        t = (y - y0) / max(1, (y1 - y0))
        pygame.draw.line(surf, _mix(top, bottom, t), (cx - half, y), (cx + half, y))


def _shaded_poly(surf, points, top, bottom, alpha=255):
    """Polygon (e.g. a fin) filled with a vertical gradient."""
    if not points:
        return
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    ox, oy = int(min(xs)) - 2, int(min(ys)) - 2
    w = int(max(xs) - ox) + 3
    h = int(max(ys) - oy) + 3
    if w <= 0 or h <= 0:
        return
    palette = pygame.Surface((1, h), pygame.SRCALPHA)
    for y in range(h):
        t = y / max(1, h - 1)
        colour = _mix(top, bottom, t)
        palette.set_at((0, y), (colour[0], colour[1], colour[2], alpha))
    layer = pygame.Surface((w, h), pygame.SRCALPHA)
    layer.blit(pygame.transform.scale(palette, (w, h)), (0, 0))
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.polygon(mask, (255, 255, 255, 255), [(p[0] - ox, p[1] - oy) for p in points])
    layer.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    surf.blit(layer, (ox, oy))


# ---------- the fish sprite ----------
def _render(ftype, size, frame, flip):
    info = settings.FISH_TYPES[ftype]
    base = info["color"]
    ss = _SS
    size = max(6.0, float(size))

    W = int(size * 3.4)
    H = int(size * 2.5)
    spr = pygame.Surface((W * ss, H * ss), pygame.SRCALPHA)

    # ---- measurements (supersampled pixels) ----
    cx = W * 0.52 * ss
    cy = H * 0.50 * ss
    rx = size * 1.02 * ss
    ry = size * 0.56 * ss

    wiggle = (0.0, 0.5, 0.85, 0.5)[frame % 4]      # tail sway
    tw = wiggle * size * 0.30 * ss

    top_c = _shade(base, 1.50)
    bot_c = _shade(base, 0.55)
    fin_c = _shade(base, 1.05)
    fin_dark = _shade(base, 0.60)
    outline = _shade(base, 0.40)

    # ---- tail (two lobes with a notch, sways with the animation) ----
    tail_root = cx - rx * 0.86
    tip_x = cx - rx - size * 0.78 * ss
    _shaded_poly(spr, [(tail_root, cy),
                       (tip_x, cy - size * 0.66 * ss + tw),
                       (tip_x + size * 0.30 * ss, cy + tw * 0.4),
                       (tip_x, cy + size * 0.66 * ss + tw),
                       (tail_root, cy)],
                 fin_c, fin_dark, alpha=240)
    pygame.draw.lines(spr, outline, True,
                      [(tail_root, cy),
                       (tip_x, cy - size * 0.66 * ss + tw),
                       (tip_x + size * 0.30 * ss, cy + tw * 0.4),
                       (tip_x, cy + size * 0.66 * ss + tw),
                       (tail_root, cy)], max(1, int(ss * 0.8)))

    # ---- dorsal fin (top) ----
    _shaded_poly(spr, [(cx - rx * 0.42, cy - ry * 0.78),
                       (cx - rx * 0.10, cy - ry - size * 0.60 * ss),
                       (cx + rx * 0.42, cy - ry * 0.70)],
                 _shade(base, 1.20), fin_dark, alpha=230)

    # ---- belly fin (bottom) ----
    _shaded_poly(spr, [(cx - rx * 0.20, cy + ry * 0.78),
                       (cx + rx * 0.05, cy + ry + size * 0.38 * ss),
                       (cx + rx * 0.45, cy + ry * 0.62)],
                 fin_c, fin_dark, alpha=210)

    # ---- body with gradient ----
    _shaded_ellipse(spr, cx, cy, rx, ry, top_c, bot_c)

    # patterns --------------------------------------------------------------
    if ftype == "uncommon":
        for k in range(5):                      # vertical stripes
            x = cx - rx * 0.50 + k * rx * 0.28
            d = (x - cx) / rx
            if abs(d) >= 1:
                continue
            half = ry * math.sqrt(1 - d * d) * 0.92
            pygame.draw.line(spr, _shade(base, 0.42),
                             (x, cy - half), (x, cy + half), max(2, int(size * 0.16 * ss)))
    elif ftype == "rare":                       # light spots
        for (dx, dy, r) in ((-0.50, -0.15, 0.16), (-0.10, 0.10, 0.19), (0.32, -0.30, 0.13),
                            (0.10, -0.10, 0.11), (-0.32, 0.40, 0.12), (0.45, 0.25, 0.10)):
            if (dx * dx + dy * dy) < 0.85:
                pygame.draw.circle(spr, _shade(base, 1.6),
                                   (int(cx + rx * dx), int(cy + ry * dy)), int(size * r * ss))
    elif ftype == "legendary":                  # glowing stripes + sparkles
        for k in range(6):
            x = cx - rx * 0.60 + k * rx * 0.24
            d = (x - cx) / rx
            if abs(d) >= 1:
                continue
            half = ry * math.sqrt(1 - d * d) * 0.86
            pygame.draw.line(spr, _shade(base, 1.7), (x, cy - half), (x, cy + half), max(2, int(size * 0.07 * ss)))
        for (dx, dy) in ((-0.35, -0.35), (0.15, -0.45), (0.40, 0.15), (-0.15, 0.35)):
            pygame.draw.circle(spr, (255, 255, 255), (int(cx + rx * dx), int(cy + ry * dy)), max(1, int(size * 0.06 * ss)))

    # ---- pectoral fin on the side (adds depth) ----
    _shaded_poly(spr, [(cx + rx * 0.16, cy + ry * 0.06),
                       (cx - rx * 0.10, cy + ry * 0.80),
                       (cx + rx * 0.34, cy + ry * 0.42)],
                 _shade(base, 0.95), fin_dark, alpha=195)

    # glossy highlight (makes it look rounded and shiny)
    gloss = pygame.Surface((int(rx * 1.1) + 2, int(ry * 0.9) + 2), pygame.SRCALPHA)
    pygame.draw.ellipse(gloss, (255, 255, 255, 85), (0, 0, int(rx * 0.95), int(ry * 0.36)))
    gloss = pygame.transform.rotate(gloss, 16)
    spr.blit(gloss, (int(cx - rx * 0.72), int(cy - ry * 0.95)))

    # ---- outline ----
    pygame.draw.ellipse(spr, outline, (cx - rx, cy - ry, rx * 2, ry * 2), max(1, int(ss * 0.9)))

    # ---- gill line ----
    pygame.draw.arc(spr, _shade(base, 0.5),
                    (cx + rx * 0.20, cy - ry * 0.70, rx * 0.50, ry * 1.40), 1.9, 4.4, max(1, int(ss * 0.8)))

    # ---- eye ----
    ex, ey = cx + rx * 0.54, cy - ry * 0.28
    er = size * 0.22 * ss
    pygame.draw.circle(spr, (255, 255, 255), (int(ex), int(ey)), int(er))
    pygame.draw.circle(spr, (32, 40, 58), (int(ex + er * 0.12), int(ey)), int(er * 0.66))
    pygame.draw.circle(spr, (5, 5, 10), (int(ex + er * 0.16), int(ey)), int(er * 0.34))
    pygame.draw.circle(spr, (255, 255, 255), (int(ex - er * 0.30), int(ey - er * 0.34)), max(1, int(er * 0.24)))

    # ---- mouth ----
    pygame.draw.arc(spr, _shade(base, 0.42),
                    (cx + rx * 0.68, cy - ry * 0.06, rx * 0.44, ry * 0.48), 3.6, 5.2, max(1, int(ss * 0.9)))

    # ---- shrink down (this is what makes the edges smooth) ----
    out = pygame.transform.smoothscale(spr, (W, H))
    if flip:
        out = pygame.transform.flip(out, True, False)
    return out


def get_fish_sprite(ftype, size, frame=0, flip=False):
    """Cached fish sprite. size = half body length in pixels."""
    key = (ftype, int(round(size)), frame % 4, bool(flip))
    if key not in _cache:
        _cache[key] = _render(ftype, size, frame, flip)
    return _cache[key]


def get_shadow(size):
    """Soft oval shadow that goes under the fish (smooth alpha gradient)."""
    key = ("shadow", int(round(size)))
    if key not in _cache:
        w = max(8, int(size * 2.8))
        h = max(5, int(size * 0.9))
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w / 2, h / 2
        for y in range(h):
            dy = (y - cy) / (h / 2)
            if abs(dy) >= 1:
                continue
            half = (w / 2 - 1) * math.sqrt(1 - dy * dy)
            alpha = int(70 * (1 - abs(dy)) ** 0.9)
            if alpha <= 0:
                continue
            pygame.draw.line(s, (0, 20, 45, alpha), (cx - half, y), (cx + half, y))
        _cache[key] = s
    return _cache[key]
