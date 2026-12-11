# settings.py
# All constants for Aqua Rivals. Kept simple for SYCS-level understanding.

import pygame

# --- Display ---
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

# --- Colors ---
WATER_BLUE = (40, 120, 180)
WATER_LIGHT = (70, 160, 210)
SAND = (210, 190, 140)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 60, 60)
BLUE = (60, 120, 220)
GREEN = (60, 180, 90)
YELLOW = (240, 200, 60)
ORANGE = (240, 140, 40)
PURPLE = (160, 80, 200)
PINK = (230, 120, 180)
GRAY = (140, 140, 140)
DARK_GRAY = (60, 60, 60)
GOLD = (255, 215, 0)

# --- Arena ---
ARENA_TOP = 110
ARENA_BOTTOM = 560
ARENA_LEFT = 40
ARENA_RIGHT = 960
DIVIDER_X = 500          # splits P1 (left) and P2 (right)

# --- Spawning ---
MIN_FISH_PER_SIDE = 3    # keep both sides busy
MIN_COINS_PER_SIDE = 2
MAX_WILD_FISH = 18
MAX_COINS = 16
MISSION_END_DELAY = 3.0  # seconds shown after a player completes the mission

# --- Player ---
PLAYER_SPEED = 4
PLAYER_SIZE = 22
INTERACT_RADIUS = 30     # distance for catching/feeding/selling

# --- Fish types ---
# name, value(coins/score), color, speed, rarity
FISH_TYPES = {
    "common":    {"name": "Common",    "value": 20,  "color": (100, 180, 220), "speed": 1.2, "rarity": "common"},
    "uncommon":  {"name": "Uncommon",  "value": 40,  "color": (80, 200, 120),  "speed": 1.5, "rarity": "uncommon"},
    "rare":      {"name": "Rare",      "value": 80,  "color": (200, 120, 220), "speed": 2.0, "rarity": "rare"},
    "legendary": {"name": "Legendary", "value": 150, "color": (255, 200, 60),  "speed": 2.4, "rarity": "legendary"},
}

# --- Controls ---
# Player 1: WASD move, F feed/catch, G collect/interact
# Player 2: Arrows move, L feed/catch, K collect/interact
P1_KEYS = {"up": pygame.K_w, "down": pygame.K_s, "left": pygame.K_a, "right": pygame.K_d,
           "feed": pygame.K_f, "interact": pygame.K_g}
P2_KEYS = {"up": pygame.K_UP, "down": pygame.K_DOWN, "left": pygame.K_LEFT, "right": pygame.K_RIGHT,
           "feed": pygame.K_l, "interact": pygame.K_k}

# --- Save file ---
SAVE_FILE = "save_data.json"
