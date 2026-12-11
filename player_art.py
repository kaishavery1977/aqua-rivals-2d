# player_art.py
# Draws the two player characters: little rival crabs.
# Built the same way as the fish sprites: drawn 3x big, shrunk down for
# smooth edges, with gradient shading, snapping claws, eye stalks and a
# soft shadow.

import math

import pygame
import settings

_SS = 3
_cache = {}


def _clamp(v):
    return max(0, min(255, int(v)))


def _shade(color, factor):
    return (_clamp(color[0] * factor), _clamp(color[1] * factor), _clamp(color[2] * factor))


def _mix(c1, c2, t):
    return (_clamp(c1[0] + (c2[0] - c1[0]) * t),
            _clamp(c1[1] + (c2[1] - c1[1]) * t),
            _clamp(c1[2] + (c2[2] - c1[2]) * t))


def _shaded_ellipse(surf, cx, cy, rx, ry, top, bottom):
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        if abs(dy) >= 1:
            continue
        half = rx * math.sqrt(1 - dy * dy)
        t = (y - y0) / max(1, (y1 - y0))
        pygame.draw.line(surf, _mix(top, bottom, t), (cx - half, y), (cx + half, y))


def _gradient_circle(surf, cx, cy, r, top, bottom):
    _shaded_ellipse(surf, cx, cy, r, r, top, bottom)


def _finger(length, thickness, top, bottom):
    """A tapered claw finger pointing right, base centred on the left edge."""
    L, T = int(length), int(thickness)
    s = pygame.Surface((L + 4, T + 4), pygame.SRCALPHA)
    _shaded_ellipse(s, L * 0.5 + 2, T * 0.5 + 2, L * 0.5, T * 0.5, top, bottom)
    pygame.draw.circle(s, top, (2, T * 0.5 + 2), T * 0.42)
    return s


def _render(color, size, frame, flip):
    ss = _SS
    size = max(8, float(size))
    W = int(size * 3.7)
    H = int(size * 2.9)
    spr = pygame.Surface((W * ss, H * ss), pygame.SRCALPHA)

    cx = W * ss * 0.46
    cy = H * ss * 0.55
    rx = size * 1.02 * ss
    ry = size * 0.70 * ss

    shell_top = _shade(color, 1.50)
    shell_bot = _shade(color, 0.48)
    limb = _shade(color, 0.78)
    limb_dark = _shade(color, 0.52)
    outline = _shade(color, 0.32)

    sway = (0, 1, 0, -1)[frame % 4]

    # ---- legs (behind the shell) ----
    for side in (-1, 1):
        for k, (ox, oy) in enumerate(((0.30, 0.58), (0.58, 0.64), (0.80, 0.50))):
            x0 = cx + side * rx * ox
            y0 = cy + ry * oy
            x1 = x0 + side * size * 0.40 * ss
            y1 = y0 + size * (0.40 + 0.06 * k) * ss + sway * size * 0.07 * ss
            pygame.draw.line(spr, limb_dark, (x0, y0), (x1, y1), max(2, int(size * 0.11 * ss)))
            pygame.draw.circle(spr, limb_dark, (int(x1), int(y1)), max(2, int(size * 0.06 * ss)))

    # ---- body / shell ----
    _shaded_ellipse(spr, cx, cy, rx, ry, shell_top, shell_bot)

    # shell plates (a few darker curves for detail)
    for k in range(3):
        off = (k - 1) * rx * 0.45
        pygame.draw.arc(spr, _shade(color, 0.70),
                        (cx + off - rx * 0.35, cy - ry * 0.55, rx * 0.70, ry * 1.10), 1.4, 4.6,
                        max(1, int(ss * 0.7)))

    # glossy highlight on the shell
    gloss = pygame.Surface((int(rx * 1.2), int(ry * 0.8)), pygame.SRCALPHA)
    pygame.draw.ellipse(gloss, (255, 255, 255, 95), (0, 0, int(rx * 0.85), int(ry * 0.42)))
    gloss = pygame.transform.rotate(gloss, 12)
    spr.blit(gloss, (int(cx - rx * 0.72), int(cy - ry * 1.05)))

    # ---- eye stalks ----
    for side, dirn in ((-1, -1), (1, 1)):
        bx = cx + side * rx * 0.34
        by = cy - ry * 0.80
        ex = bx + side * size * 0.16 * ss
        ey = by - size * 0.72 * ss + sway * size * 0.05 * ss
        pygame.draw.line(spr, limb, (bx, by), (ex, ey), max(2, int(size * 0.13 * ss)))
        # eye ball
        pygame.draw.circle(spr, (255, 255, 255), (int(ex), int(ey)), int(size * 0.24 * ss))
        pygame.draw.circle(spr, (255, 255, 255), (int(ex), int(ey)), int(size * 0.24 * ss), max(1, int(ss * 0.7)))
        pygame.draw.circle(spr, (30, 36, 52), (int(ex + side * size * 0.05 * ss), int(ey)), int(size * 0.13 * ss))
        pygame.draw.circle(spr, (255, 255, 255), (int(ex - size * 0.06 * ss), int(ey - size * 0.07 * ss)),
                           max(1, int(size * 0.06 * ss)))

    # ---- claws (snapping animation) ----
    gap = (14, 26, 40, 26)[frame % 4]
    claws = ((cx + rx * 0.95, cy - ry * 0.45, size * 0.42 * ss, -1),
             (cx + rx * 1.10, cy + ry * 0.38, size * 0.37 * ss, 1))
    for (bx, by, R, dirn) in claws:
        # arm
        pygame.draw.line(spr, limb, (cx + rx * 0.45, cy + dirn * ry * 0.25), (bx, by),
                         max(2, int(size * 0.20 * ss)))
        # claw base
        _gradient_circle(spr, bx, by, R, shell_top, shell_bot)
        pygame.draw.circle(spr, outline, (int(bx), int(by)), int(R), max(1, int(ss * 0.7)))
        # two fingers opening / closing
        for sign in (-1, 1):
            ang = math.radians(sign * gap - dirn * 8)
            finger = _finger(R * 1.55, R * 0.95, shell_top, shell_bot)
            rot = pygame.transform.rotate(finger, -math.degrees(ang))
            fx = bx + math.cos(ang) * R * 0.95
            fy = by + math.sin(ang) * R * 0.95
            spr.blit(rot, rot.get_rect(center=(int(fx), int(fy))))

    # ---- outline of the shell ----
    pygame.draw.ellipse(spr, outline, (cx - rx, cy - ry, rx * 2, ry * 2), max(1, int(ss * 0.9)))

    # ---- shrink down for smooth edges ----
    out = pygame.transform.smoothscale(spr, (W, H))
    if flip:
        out = pygame.transform.flip(out, True, False)
    return out


def get_player_sprite(color, size, frame=0, flip=False):
    """Cached crab sprite for a player colour."""
    key = (tuple(color), int(round(size)), frame % 4, bool(flip))
    if key not in _cache:
        _cache[key] = _render(color, size, frame, flip)
    return _cache[key]


def get_shadow(size):
    key = ("shadow", int(round(size)))
    if key not in _cache:
        w = max(8, int(size * 2.6))
        h = max(5, int(size * 0.85))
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


def draw_player(surface, x, y, color, size, frame=0, flip=False):
    """Blit the crab plus its shadow, centred on (x, y)."""
    shadow = get_shadow(size)
    surface.blit(shadow, shadow.get_rect(center=(int(x), int(y + size * 1.15))))
    sprite = get_player_sprite(color, size, frame, flip)
    surface.blit(sprite, sprite.get_rect(center=(int(x), int(y))))
