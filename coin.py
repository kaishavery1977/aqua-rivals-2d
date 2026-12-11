# coin.py
import pygame
import random
import settings
import fonts


class Coin:
    def __init__(self, x, y, value=10):
        self.x = x
        self.y = y
        self.value = value
        self.alive = True
        self.bob = random.random() * 6.28

    def update(self):
        self.bob += 0.1

    def draw(self, surface):
        import math
        r = 8
        by = int(self.y + math.sin(self.bob) * 3)
        pygame.draw.circle(surface, settings.GOLD, (int(self.x), by), r)
        pygame.draw.circle(surface, settings.YELLOW, (int(self.x), by), r - 3)
        font = fonts.get_font(13, bold=True)
        t = font.render(str(self.value), True, settings.BLACK)
        surface.blit(t, (self.x - 4, by - 5))
