# demo.py
# The "How to Play" demo. Instead of an MP4 (pygame cannot decode video),
# this draws a scripted in-game animation that shows the real gameplay:
# moving, catching, feeding, growing, coins, shop, missions, scores, unlock.
# The same module is used by make_demo_video.py to export an MP4 file.

import math

import pygame
import settings
from ui import draw_text, draw_star

STAGE = pygame.Rect(110, 170, 780, 380)
STAGE_LEFT = STAGE.left
STAGE_RIGHT = STAGE.right
STAGE_TOP = STAGE.top
STAGE_BOTTOM = STAGE.bottom
DIVIDER = STAGE.centerx          # 500
MID_Y = STAGE.centery

P1_COLOR = settings.BLUE
P2_COLOR = settings.RED


# ---------- small drawing helpers ----------
def txt(surface, text, size, color, x, y, bold=False, display=False):
    draw_text(surface, text, size, color, x, y, bold=bold, display=display)


def draw_stage(surface):
    pygame.draw.rect(surface, (45, 125, 185), STAGE)
    pygame.draw.rect(surface, (70, 160, 210), (STAGE_LEFT, STAGE_TOP, STAGE.width, 90))
    pygame.draw.line(surface, settings.SAND, (DIVIDER, STAGE_TOP), (DIVIDER, STAGE_BOTTOM), 4)
    pygame.draw.rect(surface, settings.SAND, (STAGE_LEFT, STAGE_BOTTOM - 34, STAGE.width, 34))
    pygame.draw.rect(surface, (225, 245, 255), STAGE, 3, border_radius=8)


def draw_player(surface, x, y, color, label, key_text=None):
    import player_art
    frame = (pygame.time.get_ticks() // 150) % 4
    player_art.draw_player(surface, int(x), int(y), color, 18, frame=frame)
    txt(surface, label, 15, settings.WHITE, x, y - 42)
    if key_text:
        key_cap(surface, x, y + 50, key_text)


def key_cap(surface, x, y, text, w=None):
    w = w or max(24, 14 * len(text))
    r = pygame.Rect(int(x - w / 2), int(y - 12), w, 24)
    pygame.draw.rect(surface, (250, 250, 250), r, border_radius=5)
    pygame.draw.rect(surface, (60, 60, 60), r, 2, border_radius=5)
    txt(surface, text, 16, (30, 30, 30), x, y)


def draw_fish(surface, x, y, size, ftype="common", flip=False, frame=0):
    import fish_art
    sprite = fish_art.get_fish_sprite(ftype, size, frame, flip)
    shadow = fish_art.get_shadow(size)
    surface.blit(shadow, shadow.get_rect(center=(int(x), int(y + size * 0.85))))
    surface.blit(sprite, sprite.get_rect(center=(int(x), int(y))))


def popup(surface, text, x, y, age, color=settings.YELLOW):
    """Floating score text that rises and disappears."""
    if 0 <= age < 1.2:
        txt(surface, text, 22, color, x, y - age * 34, bold=True)


def check_mark(surface, x, y, size=9, color=settings.GREEN):
    pygame.draw.lines(surface, color, False,
                      [(x - size, y), (x - size * 0.3, y + size * 0.7), (x + size, y - size * 0.7)], 3)


# ---------- scenes ----------
def scene_intro(s, lt, dur):
    txt(s, "AQUA RIVALS", 48, settings.GOLD, 500, MID_Y - 40, display=True)
    txt(s, "2 PLAYERS  •  1 KEYBOARD  •  10 LEVELS", 24, settings.WHITE, 500, MID_Y + 15)
    # players slide in from the sides
    p = min(1.0, lt / 1.5)
    x1 = 160 + (300 - 160) * p
    x2 = 840 - (840 - 700) * p
    draw_player(s, x1, MID_Y + 90, P1_COLOR, "P1")
    draw_player(s, x2, MID_Y + 90, P2_COLOR, "P2")


def scene_move(s, lt, dur):
    x1 = DIVIDER - 170 + math.sin(lt * 1.6) * 90
    y1 = MID_Y + math.sin(lt * 2.4) * 55
    x2 = DIVIDER + 170 + math.sin(lt * 1.6 + 2.5) * 90
    y2 = MID_Y + math.sin(lt * 2.4 + 1.5) * 55
    # movement trails
    for k in range(1, 4):
        t2 = max(0.0, lt - k * 0.06)
        xx = DIVIDER - 170 + math.sin(t2 * 1.6) * 90
        yy = MID_Y + math.sin(t2 * 2.4) * 55
        pygame.draw.circle(s, (150, 200, 240), (int(xx), int(yy)), 12 - k * 3)
    draw_player(s, x1, y1, P1_COLOR, "P1", "W A S D")
    draw_player(s, x2, y2, P2_COLOR, "P2", "ARROWS")


def scene_collect(s, lt, dur):
    p1x, p1y = 270, 400
    draw_player(s, p1x, p1y, P1_COLOR, "P1", "F")
    # first fish
    if lt >= 0.5:
        if lt < 3.0:
            p = min(1.0, (lt - 0.5) / 2.5)
            fx = 430 + (p1x - 430) * p
            fy = 300 + (p1y - 300) * p
            draw_fish(s, fx, fy, 11, "rare", flip=True, frame=int(lt * 8) % 4)
        else:
            r = int(20 + (lt - 3.0) * 50)
            if r < 90:
                pygame.draw.circle(s, settings.WHITE, (p1x, p1y), r, 2)
            popup(s, "+20", p1x, p1y - 20, lt - 3.0)
    # second fish
    if lt >= 4.2 and lt < 6.0:
        p = min(1.0, (lt - 4.2) / 1.6)
        fx = 420 + (p1x - 420) * p
        fy = 470 + (p1y - 470) * p
        draw_fish(s, fx, fy, 10, "common", flip=True, frame=int(lt * 8) % 4)
    elif lt >= 6.0:
        popup(s, "+20", p1x, p1y - 20, lt - 6.0)
    caught = 0
    if lt >= 3.0:
        caught = 1
    if lt >= 6.0:
        caught = 2
    txt(s, f"Catch 5 fish:  {caught} / 5", 20, settings.WHITE, DIVIDER - 160, STAGE_BOTTOM - 55)


def scene_feed(s, lt, dur):
    p1x, p1y = 250, 420
    fx, fy = 340, 360
    draw_player(s, p1x, p1y, P1_COLOR, "P1", "F")
    size = 10
    growth = 0
    for feed_t in (1.5, 4.2):
        if lt >= feed_t + 0.6:
            growth += 1
    draw_fish(s, fx, fy, size + growth * 2, "rare", frame=int(lt * 8) % 4)
    # growth dots
    for i in range(growth):
        pygame.draw.circle(s, settings.GOLD, (int(fx) - 10 + i * 6, int(fy) + 20), 3)
    # pellet drop animation
    for feed_t in (1.5, 4.2):
        if feed_t <= lt < feed_t + 0.6:
            p = (lt - feed_t) / 0.6
            px = p1x + (fx - p1x) * p
            py = p1y + (fy - p1y) * p
            pygame.draw.circle(s, (240, 180, 80), (int(px), int(py)), 5)
        elif feed_t + 0.6 <= lt < feed_t + 1.6:
            if feed_t == 1.5:
                popup(s, "+5", fx, fy - 25, lt - feed_t - 0.6)
            key_cap(s, p1x, p1y + 40, "F")
    txt(s, f"Feed fish:  {growth} / 10", 20, settings.WHITE, DIVIDER - 160, STAGE_BOTTOM - 55)
    txt(s, f"Happiness: {60 + growth * 5}%", 18, settings.GREEN, DIVIDER - 160, STAGE_BOTTOM - 30)


def scene_grow(s, lt, dur):
    p = min(1.0, lt / 5.0)
    size = 9 + p * 13
    growth = min(5, int(p * 5 + 0.001))
    fx, fy = 300, MID_Y
    # pedestal glow
    pygame.draw.circle(s, (90, 180, 230), (fx, fy), int(size * 2.0 + 22), 2)
    draw_fish(s, fx, fy, size, "rare", frame=int(lt * 8) % 4)
    for i in range(growth):
        pygame.draw.circle(s, settings.GOLD, (int(fx) - 14 + i * 7, int(fy) + int(size * 1.8) + 16), 4)
    value = 20 + int(p * 15)
    txt(s, f"Value:  {20} -> {value} coins", 24, settings.GOLD, 650, MID_Y - 20)
    txt(s, "Fed fish grow and become more valuable", 20, settings.WHITE, 650, MID_Y + 20)
    if lt > 2.0:
        popup(s, "+20", fx, fy - 40, (lt - 2.0) % 2.0)


def scene_coins(s, lt, dur):
    keys = [(250, 300, 1.6), (360, 460, 3.0), (210, 520, 4.4)]
    start = (200, 430)
    # player moves between coins
    px, py = start
    for i, (cx, cy, ct) in enumerate(keys):
        prev = start if i == 0 else (keys[i - 1][0], keys[i - 1][1])
        t_start = keys[i - 1][2] + 0.4 if i > 0 else 0.0
        if lt >= t_start:
            p = min(1.0, (lt - t_start) / (ct - t_start))
            px = prev[0] + (cx - prev[0]) * p
            py = prev[1] + (cy - prev[1]) * p
    # coins not yet collected
    for (cx, cy, ct) in keys:
        if lt < ct:
            pygame.draw.circle(s, settings.GOLD, (cx, cy), 10)
            pygame.draw.circle(s, settings.YELLOW, (cx, cy), 6)
    draw_player(s, px, py, P1_COLOR, "P1", "G")
    got = sum(1 for (_, _, ct) in keys if lt >= ct)
    for (cx, cy, ct) in keys:
        popup(s, "+10", cx, cy - 15, lt - ct)
    txt(s, f"Coins:  {100} -> {100 + got * 10}", 20, settings.GOLD, DIVIDER - 170, STAGE_BOTTOM - 55)
    txt(s, "Collect coins with  G / K", 18, settings.WHITE, DIVIDER - 170, STAGE_BOTTOM - 30)


def scene_shop(s, lt, dur):
    shop = pygame.Rect(STAGE_LEFT + 15, STAGE_BOTTOM - 46, 120, 32)
    pulse = 2 + int(2 * math.sin(lt * 6))
    pygame.draw.rect(s, settings.PURPLE, shop, border_radius=6)
    pygame.draw.rect(s, settings.GOLD, shop, pulse, border_radius=6)
    txt(s, "SHOP", 16, settings.WHITE, shop.centerx, shop.centery)
    p1 = (shop.centerx, shop.centery - 70)
    draw_player(s, p1[0], p1[1], P1_COLOR, "P1", "G")
    if lt < 2.5:
        txt(s, "Coins: 150", 20, settings.GOLD, DIVIDER - 170, STAGE_BOTTOM - 55)
    else:
        txt(s, "Coins: 100", 20, settings.GOLD, DIVIDER - 170, STAGE_BOTTOM - 55)
        pygame.draw.circle(s, settings.WHITE, (DIVIDER - 240, STAGE_BOTTOM - 45), int((lt - 2.5) * 60), 2)
        draw_fish(s, 300, MID_Y - 30, 12, "legendary", frame=int(lt * 8) % 4)
        txt(s, "New fish bought!", 22, settings.WHITE, 620, MID_Y - 20)
    txt(s, "Stand in the SHOP zone and press  G / K", 18, settings.WHITE, 620, MID_Y + 30)


def scene_mission(s, lt, dur):
    lines = ["Catch 5 fish", "Earn 100 coins", "Grow 5 fish"]
    y = MID_Y - 90
    for i, ln in enumerate(lines):
        appear = 0.8 + i * 1.2
        if lt >= appear:
            check_mark(s, 300, y, 10)
            txt(s, ln, 24, settings.WHITE, 330, y, bold=False)
        else:
            txt(s, ln, 24, (140, 160, 180), 330, y)
        y += 50
    if lt > 4.2:
        txt(s, "MISSION COMPLETE  +100", 28, settings.GREEN, 500, MID_Y + 110, display=True)


def scene_score(s, lt, dur):
    p = min(1.0, lt / 2.0)
    txt(s, "Player 1", 24, P1_COLOR, 260, MID_Y - 80)
    txt(s, "Player 2", 24, P2_COLOR, 740, MID_Y - 80)
    pygame.draw.rect(s, (30, 60, 90), (180, MID_Y - 50, 300, 34), border_radius=6)
    pygame.draw.rect(s, (30, 60, 90), (520, MID_Y - 50, 300, 34), border_radius=6)
    pygame.draw.rect(s, P1_COLOR, (180, MID_Y - 50, int(300 * p * 450 / 520), 34), border_radius=6)
    pygame.draw.rect(s, P2_COLOR, (520, MID_Y - 50, int(300 * p), 34), border_radius=6)
    txt(s, str(int(450 * p)), 22, settings.WHITE, 330, MID_Y - 33)
    txt(s, str(int(520 * p)), 22, settings.WHITE, 670, MID_Y - 33)
    if lt > 3.2:
        txt(s, "PLAYER 2 WINS!", 32, settings.GOLD, 500, MID_Y + 60, display=True)
    txt(s, "The higher score wins the level", 20, settings.WHITE, 500, MID_Y + 120)


def scene_unlock(s, lt, dur):
    filled = 0
    for i, t0 in enumerate((1.0, 1.8, 2.6)):
        if lt >= t0:
            filled += 1
    draw_star(s, 440, MID_Y - 40, 26, filled >= 1)
    draw_star(s, 500, MID_Y - 40, 26, filled >= 2)
    draw_star(s, 560, MID_Y - 40, 26, filled >= 3)
    if lt < 3.4:
        txt(s, "Stars: " + str(filled) + " / 3", 24, settings.WHITE, 500, MID_Y + 30)
    else:
        txt(s, "LEVEL 2 UNLOCKED!", 30, settings.GOLD, 500, MID_Y + 30, display=True)
    txt(s, "Win levels to unlock the next one", 20, settings.WHITE, 500, MID_Y + 80)


SCENES = [
    ("AQUA RIVALS DEMO", "Watch first, then play!", scene_intro, 5),
    ("MOVE", "Player 1: W A S D  –  Player 2: Arrow keys", scene_move, 6),
    ("COLLECT FISH", "Move to a fish and press  F / L", scene_collect, 7),
    ("FEED FISH", "Stand near your fish and press  F / L", scene_feed, 7),
    ("GROW FISH", "Feed fish to grow them and raise their value", scene_grow, 7),
    ("EARN COINS", "Move to coins and press  G / K", scene_coins, 7),
    ("BUY BETTER FISH", "Spend coins in the SHOP for better fish", scene_shop, 7),
    ("COMPLETE MISSION", "Finish the level objectives", scene_mission, 6),
    ("COMPARE SCORES", "You compete against the other player", scene_score, 6),
    ("BEAT YOUR OPPONENT!", "Winner unlocks the next level", scene_unlock, 6),
]

TOTAL = sum(sc[3] for sc in SCENES)


def draw_demo(surface, t, loop=True):
    """Draw the demo animation for time t (seconds). Returns total length."""
    if loop:
        t = t % TOTAL
    # background
    import background
    background.draw_background(surface, t)
    background.panel(surface, (60, 20, 880, 120), alpha=110)

    # find current scene
    acc = 0
    for caption, sub, func, dur in SCENES:
        if t < acc + dur or (caption == SCENES[-1][0] and func == SCENES[-1][2]):
            lt = t - acc
            break
        acc += dur
    else:
        lt = 0
        caption, sub, func, dur = SCENES[-1]

    # stage + scene
    draw_stage(surface)
    func(surface, lt, dur)

    # captions
    txt(surface, caption, 36, settings.GOLD, 500, 58, display=True)
    txt(surface, sub, 22, settings.WHITE, 500, 100)

    # progress bar (like a video player)
    pygame.draw.rect(surface, (30, 50, 70), (100, 645, 800, 12), border_radius=6)
    frac = min(1.0, t / TOTAL)
    pygame.draw.rect(surface, settings.ORANGE, (100, 645, int(800 * frac), 12), border_radius=6)
    pygame.draw.circle(surface, settings.WHITE, (100 + int(800 * frac), 651), 8)
    import background as bgmod
    bgmod.panel(surface, (330, 660, 340, 34), alpha=140)
    txt(surface, f"{int(t)}s / {TOTAL}s", 16, settings.WHITE, 500, 677)
    txt(surface, "In-game demo animation  -  MP4 copy: assets/demo/how_to_play.mp4",
        13, (215, 235, 245), 500, 692)
    txt(surface, "Press ESC or BACK to exit the demo", 16, settings.WHITE, 500, 20)
