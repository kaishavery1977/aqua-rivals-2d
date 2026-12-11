# make_demo_video.py
# Optional tool: renders the in-game demo animation into
# assets/demo/how_to_play.mp4 so the project also has a real video file.
#
# Usage:  python make_demo_video.py
#
# (The game itself does not need this file - it plays the animation directly,
#  because pygame cannot decode MP4 video.)

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import imageio
import demo

FPS = 20
WIDTH, HEIGHT = 1000, 700
OUT = os.path.join("assets", "demo", "how_to_play.mp4")


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    os.makedirs(os.path.join("assets", "demo"), exist_ok=True)
    writer = imageio.get_writer(OUT, fps=FPS, codec="libx264", quality=7,
                                macro_block_size=1)
    total_frames = int(demo.TOTAL * FPS)
    for i in range(total_frames):
        t = i / FPS
        screen.fill((0, 0, 0))
        demo.draw_demo(screen, t, loop=False)
        frame = pygame.surfarray.array3d(screen).transpose(1, 0, 2)
        writer.append_data(frame)
        if i % 200 == 0:
            print(f"frame {i}/{total_frames}")
    writer.close()
    print("saved:", OUT, "duration:", demo.TOTAL, "s")


if __name__ == "__main__":
    main()
