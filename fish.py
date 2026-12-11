# fish.py
# Fish class + helpers.

import pygame
import random
import settings
import fish_art


class Fish:
    def __init__(self, ftype, x, y, owned=False, owner=None):
        info = settings.FISH_TYPES[ftype]
        self.ftype = ftype
        self.name = info["name"]
        self.base_value = info["value"]
        self.color = info["color"]
        self.speed = info["speed"]
        self.rarity = info["rarity"]

        self.x = x
        self.y = y
        self.vx = random.choice([-1, 1]) * self.speed
        self.vy = random.choice([-1, 1]) * self.speed

        self.owned = owned          # True if caught by a player
        self.owner = owner          # Player object or None
        self.growth = 0            # 0..5
        self.fed_count = 0
        self.size = 10
        self.anim = random.uniform(0, 10)   # swim animation timer

        self.alive = True

    def value(self):
        # value grows with growth level
        return self.base_value + self.growth * (self.base_value // 4)

    def update(self, bounds):
        # bounds = (left, top, right, bottom)
        left, top, right, bottom = bounds
        self.anim += 0.16      # tail wagging speed
        if not self.owned:
            # wild fish wander
            self.x += self.vx
            self.y += self.vy
            if self.x < left + 8 or self.x > right - 8:
                self.vx *= -1
            if self.y < top + 8 or self.y > bottom - 8:
                self.vy *= -1
            # occasional random turn
            if random.random() < 0.01:
                self.vx += random.uniform(-0.3, 0.3)
                self.vy += random.uniform(-0.3, 0.3)
                # clamp speed
                mag = (self.vx ** 2 + self.vy ** 2) ** 0.5
                if mag > self.speed * 1.5 and mag > 0:
                    self.vx = self.vx / mag * self.speed
                    self.vy = self.vy / mag * self.speed
        else:
            # owned fish swim gently in owner's half
            self.x += self.vx * 0.6
            self.y += self.vy * 0.6
            if self.x < left + 8 or self.x > right - 8:
                self.vx *= -1
            if self.y < top + 8 or self.y > bottom - 8:
                self.vy *= -1

    def feed(self):
        if self.growth < 5:
            self.growth += 1
            self.fed_count += 1
            self.size = 10 + self.growth * 2
            return True
        return False

    def draw(self, surface):
        size = self.size + self.growth
        frame = int(self.anim) % 4
        flip = self.vx < 0
        sprite = fish_art.get_fish_sprite(self.ftype, size, frame, flip)
        shadow = fish_art.get_shadow(size)
        # soft shadow on the sand/water below the fish
        surface.blit(shadow, shadow.get_rect(center=(self.x, self.y + size * 0.72)))
        surface.blit(sprite, sprite.get_rect(center=(self.x, self.y)))
        # growth indicator (small dots)
        for i in range(self.growth):
            pygame.draw.circle(surface, settings.GOLD, (int(self.x) - 8 + i * 3, int(self.y) + size + 10), 2)
