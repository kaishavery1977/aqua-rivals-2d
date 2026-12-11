# 🌊 Aqua Rivals 2D

<p align="center">
  <a href="https://github.com/kaishavery1977">
    <img src="docs/social-preview.png" width="100%" alt="Aqua Rivals 2D — desktop aquarium battle game (Python + Pygame). Click to view Kais Havery on GitHub.">
  </a>
</p>

<p align="center">
  <a href="https://github.com/kaishavery1977"><b>👤 View all my projects on GitHub (@kaishavery1977)</b></a>
  &nbsp;·&nbsp; <a href="https://github.com/kaishavery1977?tab=repositories">All repositories</a>
</p>

<p align="center"><b>A 2-player local-multiplayer aquarium battle game — Python + Pygame.</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Pygame-2.6.1-2E7D32?style=for-the-badge" alt="Pygame 2.6.1">
  <img src="https://img.shields.io/badge/Platform-Windows%20%2F%20Linux%20%2F%20macOS-lightgrey?style=for-the-badge" alt="Desktop">
  <img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="MIT License">
</p>

> Two rival crabs, one keyboard. Catch wild fish, feed them to maturity,
> complete missions, and race your friend through the levels — rendered
> entirely with procedural Pygame art (no image files needed).

## 🎥 How-to-play video

The game ships a scripted 64-second in-game demo (`WATCH DEMO` button), and a
real MP4 copy lives at `assets/demo/how_to_play.mp4`. Pygame cannot decode
MP4, so the demo is drawn live; regenerate the video with:

```bash
python make_demo_video.py   # needs imageio + imageio-ffmpeg
```

## 🚀 Run

```bash
python -m pip install -r requirements.txt   # pygame == 2.6.1, Python 3.12
python main.py
```

## 🎮 Controls

|  | Player 1 | Player 2 |
|---|---|---|
| Move | W A S D | Arrow keys |
| Feed / catch | F | L |
| Collect / interact | G | K |

**ESC** pauses · **F11** toggles fullscreen.

## ✨ Highlights

- **Fixed 1000×700 canvas** scaled aspect-preserving to any window/fullscreen
  (water-gradient margins instead of black bars), with mouse coordinates
  converted back to canvas space so input is identical in both modes — plus
  per-monitor DPI awareness on Windows.
- **Procedural art** — gradient-shaded fish (3× supersampled sprites, wagging
  4-frame tails, rarity patterns) and animated rival crabs, all generated in
  code and cached; coral-reef backgrounds drawn with shapes, bubbles, rays.
- **Systems** — coins, shop, missions, levels, progression, JSON save data,
  generated WAV sound effects (button, coin, catch, feed, buy, victory…),
  bundled OFL fonts with graceful fallback.

## 🗂️ Source map

| File | Role |
|---|---|
| `main.py` / `game.py` | Entry, DPI setup, canvas scaling, game loop & screens |
| `player.py` / `player_art.py` | Crab movement/animation; per-player state |
| `fish.py` / `fish_art.py` | Wild fish AI/spawning; procedural sprite generation |
| `background.py` | Coral-reef menus, gradients, bubbles |
| `demo.py` | Scripted 64-second attract/how-to-play demo |
| `level.py`, `coin.py`, `save.py` | Levels, economy, persistence |
| `sounds.py`, `fonts.py`, `settings.py`, `ui.py` | Generated audio, font loading, tuning, widgets |

## 📄 License

MIT — © 2026 Kais Havery (bundled fonts are under the SIL Open Font License).
