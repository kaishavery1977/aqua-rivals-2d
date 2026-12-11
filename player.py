# player.py
# Simple Player class for SYCS-level understanding.

import pygame
import random
import settings
import fonts


class Player:
    def __init__(self, pid, name, color, side):
        self.pid = pid          # 1 or 2
        self.name = name
        self.color = color
        self.side = side        # "left" or "right"

        # starting position (center of own half)
        if side == "left":
            self.x = (settings.ARENA_LEFT + settings.DIVIDER_X) // 2
        else:
            self.x = (settings.DIVIDER_X + settings.ARENA_RIGHT) // 2
        self.y = (settings.ARENA_TOP + settings.ARENA_BOTTOM) // 2

        # stats
        self.coins = 100
        self.coins_earned = 0       # coins earned during the level (for missions)
        self.score = 0
        self.owned_fish = []        # list of Fish objects owned
        self.decorations = 0

        # mission counters
        self.fish_caught = 0
        self.fed_count = 0
        self.grown_count = 0
        self.sold_count = 0
        self.rare_caught = 0
        self.legendary_caught = 0
        self.happiness = 50

        # input state
        self.keys = settings.P1_KEYS if pid == 1 else settings.P2_KEYS
        self.anim = 0.0        # crab animation timer
        self.facing = 1        # 1 = right, -1 = left

    def handle_input(self, pressed):
        dx, dy = 0, 0
        if pressed[self.keys["up"]]:
            dy -= 1
        if pressed[self.keys["down"]]:
            dy += 1
        if pressed[self.keys["left"]]:
            dx -= 1
        if pressed[self.keys["right"]]:
            dx += 1
        if dx != 0:
            self.facing = 1 if dx > 0 else -1
        self.anim += 0.14 if (dx or dy) else 0.05
        # normalize diagonal
        if dx != 0 and dy != 0:
            dx *= 0.707
            dy *= 0.707
        self.x += dx * settings.PLAYER_SPEED
        self.y += dy * settings.PLAYER_SPEED

        # keep inside own half
        if self.side == "left":
            self.x = max(settings.ARENA_LEFT + settings.PLAYER_SIZE,
                         min(settings.DIVIDER_X - settings.PLAYER_SIZE, self.x))
        else:
            self.x = max(settings.DIVIDER_X + settings.PLAYER_SIZE,
                         min(settings.ARENA_RIGHT - settings.PLAYER_SIZE, self.x))
        self.y = max(settings.ARENA_TOP + settings.PLAYER_SIZE,
                     min(settings.ARENA_BOTTOM - settings.PLAYER_SIZE, self.y))

    def add_score(self, pts):
        self.score += pts

    def add_coins(self, amt):
        self.coins += amt
        self.coins_earned += amt

    def update_happiness(self):
        self.happiness = min(100, 50 + len(self.owned_fish) * 5 + self.fed_count // 2)

    def draw(self, surface):
        import player_art
        size = settings.PLAYER_SIZE
        player_art.draw_player(surface, self.x, self.y, self.color, size,
                              frame=int(self.anim) % 4, flip=(self.facing < 0))
        # label above the crab
        font = fonts.get_font(16, bold=True)
        lbl = font.render(self.name, True, settings.WHITE)
        surface.blit(lbl, (self.x - lbl.get_width() // 2, self.y - 46))
