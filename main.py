# main.py
import os

# On Windows, tell SDL we handle high-DPI displays ourselves. Without this
# fullscreen can come out blurry or offset on laptops with display scaling.
os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")

import settings
from game import Game

if __name__ == "__main__":
    game = Game()
    game.run()
