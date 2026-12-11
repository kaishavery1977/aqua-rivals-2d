# background.py
# Draws a colorful coral-reef background (original art, reef-inspired)
# used by the menu screens. Everything is drawn with pygame shapes:
# water gradient, sun rays, anemones, corals, seaweed, sand, shells.
# Bubbles and little fish are animated.

import math
import random

import pygame
import fish_art

WIDTH = 1000
HEIGHT = 700

_cached_bg = None
_bubbles = []
_swimmers = []
rand = random.Random(7)


def _lerp(c1, c2, t):
    return (int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t))


def _star_points(cx, cy, size):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = size if i % 2 == 0 else size * 0.45
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    return pts


def _draw_branch_coral(s, x, base_y, height, color):
    for i in range(5):
        ang = -math.pi / 2 + (i - 2) * 0.35
        ex = x + math.cos(ang) * height * 0.7
        ey = base_y + math.sin(ang) * height * 0.7
        pygame.draw.line(s, color, (x, base_y), (ex, ey), 9)
        pygame.draw.circle(s, color, (int(ex), int(ey)), 7)


def _draw_brain_coral(s, x, y, r, color, dark):
    pygame.draw.circle(s, color, (x, y), r)
    for i in range(3):
        pygame.draw.arc(s, dark, (x - r + i * 6, y - r + i * 6,
                                  2 * (r - i * 6), 2 * (r - i * 6)), 0.3, 2.8, 3)
        pygame.draw.arc(s, dark, (x - r + i * 6, y - r + i * 6,
                                  2 * (r - i * 6), 2 * (r - i * 6)), 3.4, 6.0, 3)


def _draw_anemone(s, x, base_y, w, color, tip):
    for i in range(14):
        t = i / 13.0
        ex = x - w / 2 + w * t
        bend = math.sin(t * math.pi) * 14
        ey = base_y - 40 - bend
        pygame.draw.line(s, color, (x, base_y), (ex, ey), 5)
        pygame.draw.circle(s, tip, (int(ex), int(ey)), 4)


def _draw_tube_coral(s, x, base_y, color):
    for i, h in enumerate((38, 62, 30)):
        r = pygame.Rect(x + i * 14, base_y - h, 12, h)
        pygame.draw.rect(s, color, r, border_radius=6)
        pygame.draw.ellipse(s, (255, 255, 255), (r.x, r.y - 3, 12, 8))


def _draw_seaweed(s, x, base_y, height, color):
    pts = []
    for i in range(12):
        t = i / 11.0
        pts.append((x + math.sin(t * 3.2) * 10, base_y - t * height))
    pygame.draw.lines(s, color, False, pts, 6)


def _draw_shell(s, x, y, r, color):
    pygame.draw.circle(s, color, (x, y), r)
    for i in range(5):
        a = math.pi + i * math.pi / 4
        pygame.draw.line(s, (255, 255, 255),
                         (x, y), (x + math.cos(a) * r, y + math.sin(a) * r), 2)


def _build_background():
    s = pygame.Surface((WIDTH, HEIGHT))
    top = (115, 205, 235)
    bottom = (12, 55, 105)
    # water gradient
    for y in range(HEIGHT):
        pygame.draw.line(s, _lerp(top, bottom, (y / HEIGHT) ** 1.2), (0, y), (WIDTH, y))

    # sun rays
    rays = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for i in range(6):
        x = 80 + i * 170 + rand.randint(-30, 30)
        w = rand.randint(60, 130)
        pygame.draw.polygon(rays, (255, 250, 210, 26),
                            [(x, 0), (x + w, 0), (x + w + 150, HEIGHT), (x + 150, HEIGHT)])
    s.blit(rays, (0, 0))

    # distant light glow
    glow = pygame.Surface((360, 360), pygame.SRCALPHA)
    for r in range(170, 0, -10):
        a = int(20 * (1 - r / 170))
        pygame.draw.circle(glow, (255, 255, 230, a), (180, 180), r)
    s.blit(glow, (40, -120))

    # sand dunes
    wave1 = [(0, HEIGHT)]
    wave2 = [(0, HEIGHT)]
    for x in range(0, WIDTH + 20, 20):
        y1 = HEIGHT - 70 - math.sin(x / 130.0) * 18
        y2 = HEIGHT - 45 - math.sin(x / 90.0 + 1.5) * 12
        wave1.append((x, y1))
        wave2.append((x, y2))
    wave1.append((WIDTH, HEIGHT))
    wave2.append((WIDTH, HEIGHT))
    pygame.draw.polygon(s, (222, 200, 150), wave1)
    pygame.draw.polygon(s, (238, 220, 175), wave2)

    # rocks
    for (rx, ry, rw, rh) in ((110, 610, 90, 45), (860, 620, 110, 50), (480, 635, 70, 35)):
        pygame.draw.ellipse(s, (70, 95, 125), (rx, ry, rw, rh))
        pygame.draw.ellipse(s, (95, 120, 150), (rx + 8, ry + 4, rw - 20, rh - 16))

    # corals (left cluster)
    _draw_branch_coral(s, 70, 615, 150, (255, 110, 150))
    _draw_branch_coral(s, 130, 630, 110, (255, 165, 90))
    _draw_brain_coral(s, 210, 618, 34, (235, 130, 190), (200, 80, 150))
    _draw_anemone(s, 60, 640, 90, (255, 150, 200), (255, 220, 240))
    _draw_tube_coral(s, 250, 640, (170, 120, 220))
    _draw_seaweed(s, 20, 660, 140, (46, 160, 90))
    _draw_seaweed(s, 44, 660, 100, (70, 190, 110))
    _draw_shell(s, 300, 655, 12, (250, 230, 200))

    # corals (right cluster)
    _draw_branch_coral(s, 930, 615, 160, (180, 110, 235))
    _draw_branch_coral(s, 875, 630, 115, (255, 130, 110))
    _draw_brain_coral(s, 800, 620, 30, (120, 210, 200), (60, 160, 160))
    _draw_anemone(s, 945, 645, 80, (140, 220, 190), (220, 255, 240))
    _draw_tube_coral(s, 745, 640, (250, 170, 90))
    _draw_seaweed(s, 975, 665, 130, (50, 170, 100))
    _draw_seaweed(s, 950, 665, 95, (80, 200, 120))
    _draw_shell(s, 700, 660, 11, (245, 215, 190))

    # a few starfish
    for (sx, sy, sz, col) in ((380, 665, 14, (250, 150, 90)), (640, 668, 12, (255, 190, 120))):
        pygame.draw.polygon(s, col, _star_points(sx, sy, sz))

    return s


def get_background():
    global _cached_bg
    if _cached_bg is None:
        _cached_bg = _build_background()
        # bubbles
        for _ in range(26):
            _bubbles.append({
                "x": rand.randint(0, WIDTH),
                "y": rand.randint(0, HEIGHT),
                "r": rand.randint(2, 5),
                "sp": rand.uniform(18, 45),
                "sw": rand.uniform(0.5, 1.6),
                "ph": rand.uniform(0, 6.28),
            })
        # background fish
        types = ("common", "uncommon", "rare", "legendary")
        for i in range(9):
            d = rand.choice([-1, 1])
            _swimmers.append({
                "x": rand.randint(0, WIDTH),
                "y": rand.randint(70, 560),
                "sp": rand.uniform(18, 40) * d,
                "size": rand.randint(5, 10),
                "ftype": rand.choice(types),
                "ph": rand.uniform(0, 6.28),
            })
    return _cached_bg


def draw_background(surface, t):
    """Blit the reef background plus animated bubbles and fish."""
    surface.blit(get_background(), (0, 0))
    # bubbles rise
    for b in _bubbles:
        y = (b["y"] - t * b["sp"]) % (HEIGHT + 20) - 10
        x = b["x"] + math.sin(t * b["sw"] + b["ph"]) * 12
        pygame.draw.circle(surface, (200, 232, 250), (int(x), int(y)), b["r"], 1)
        pygame.draw.circle(surface, (235, 250, 255), (int(x) - 1, int(y) - 1), 1)
    # little fish swim across
    for f in _swimmers:
        span = WIDTH + 80
        x = (f["x"] + t * f["sp"]) % span - 40
        y = f["y"] + math.sin(t * 0.8 + f["ph"]) * 6
        flip = f["sp"] < 0
        sprite = fish_art.get_fish_sprite(f["ftype"], f["size"], int(t * 6) % 4, flip)
        surface.blit(sprite, sprite.get_rect(center=(int(x), int(y))))


def panel(surface, rect, alpha=130):
    """Translucent dark panel behind text so it stays readable."""
    s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    s.fill((4, 25, 50, alpha))
    surface.blit(s, (rect[0], rect[1]))
    pygame.draw.rect(surface, (160, 210, 235), rect, 2, border_radius=10)
