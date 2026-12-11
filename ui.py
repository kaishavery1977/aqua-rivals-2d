# ui.py
import math

import pygame
import settings
import fonts


def draw_star(surface, cx, cy, size, filled=True):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = size if i % 2 == 0 else size * 0.45
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    color = settings.GOLD if filled else (90, 110, 130)
    pygame.draw.polygon(surface, color, pts)
    pygame.draw.polygon(surface, (120, 90, 10) if filled else (60, 75, 90), pts, 2)


def draw_stars(surface, count, cx, cy, size=13, spacing=None):
    """Draw 3 stars, `count` of them filled."""
    if spacing is None:
        spacing = size * 2.4
    x0 = cx - spacing
    for i in range(3):
        draw_star(surface, x0 + i * spacing, cy, size, filled=(i < count))


def draw_lock(surface, cx, cy, size=16):
    body = pygame.Rect(cx - size, cy - size // 2, size * 2, size + 4)
    pygame.draw.rect(surface, (230, 230, 230), body, border_radius=4)
    pygame.draw.rect(surface, (40, 40, 40), body, 2, border_radius=4)
    pygame.draw.arc(surface, (230, 230, 230), (cx - size // 2 - 3, cy - size - 6, size + 6, size + 6), 0.2, math.pi - 0.2, 4)
    pygame.draw.circle(surface, (40, 40, 40), (cx, cy + 1), 3)


def draw_text(surface, text, size, color, x, y, center=True, bold=False, display=False):
    font = fonts.get_font(size, bold=bold, display=display)
    rendered = font.render(str(text), True, color)
    rect = rendered.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(rendered, rect)
    return rect


class Button:
    def __init__(self, x, y, w, h, text, color=settings.BLUE, text_color=settings.WHITE, size=24):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.size = size
        self.hover = False

    def update(self, mouse_pos):
        self.hover = self.rect.collidepoint(mouse_pos)

    def draw(self, surface):
        col = tuple(min(255, c + 30) for c in self.color) if self.hover else self.color
        pygame.draw.rect(surface, col, self.rect, border_radius=8)
        pygame.draw.rect(surface, settings.WHITE, self.rect, 2, border_radius=8)
        draw_text(surface, self.text, self.size, self.text_color, self.rect.centerx, self.rect.centery, bold=True)

    def clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False
