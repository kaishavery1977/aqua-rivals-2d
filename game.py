# game.py
import pygame
import random
import math
import settings
import level as LVL
from player import Player
from fish import Fish
from coin import Coin
from ui import Button, draw_text, draw_stars, draw_lock
from save import load_save, save_save
from sounds import SoundManager
import background
import demo as demo_mod
import fonts


class Game:
    def __init__(self):
        pygame.init()
        self.sound = SoundManager()
        self.fullscreen = False
        self.screen = None
        self.set_display_mode()
        self.clock = pygame.time.Clock()
        self.running = True

        self.save = load_save()
        self.unlocked = set(self.save.get("unlocked_levels", [1]))
        self.stars = self.save.get("stars", {})
        self.level_wins = self.save.get("level_wins", {})
        self.high_scores = self.save.get("high_scores", {})

        self.state = "menu" if not self.save.get("tutorial_shown") else "menu"
        # first-time tutorial flag
        self.tutorial_shown = self.save.get("tutorial_shown", False)

        self.players = []
        self.wild_fish = []
        self.owned_fish = []   # all owned fish (tracked per player too)
        self.coins_list = []
        self.level = None
        self.level_index = 0   # 0-based into LEVELS
        self.time_left = 0
        self.frame = 0
        self.spawn_timer = 0
        self.coin_timer = 0
        self.level_result = None
        self.finish_frames = None
        self.mission_player = None
        self.total_scores = {1: 0, 2: 0}
        self.levels_won = {1: 0, 2: 0}
        self.draws = 0

        # fonts
        self.big = fonts.get_font(48, display=True)

        # menu buttons
        self.menu_buttons = [
            Button(400, 260, 200, 50, "PLAY"),
            Button(400, 330, 200, 50, "LEVEL SELECT"),
            Button(400, 400, 200, 50, "HOW TO PLAY"),
            Button(400, 470, 200, 50, "FULLSCREEN", color=settings.PURPLE, size=20),
            Button(400, 540, 200, 50, "EXIT"),
        ]
        self.back_btn = Button(20, 20, 100, 40, "BACK", color=settings.DARK_GRAY, size=20)
        self.resume_btn = Button(400, 380, 200, 50, "RESUME")
        self.next_btn = Button(400, 520, 200, 50, "NEXT LEVEL")
        self.replay_btn = Button(400, 580, 200, 50, "REPLAY", color=settings.DARK_GRAY)
        self.menu_btn = Button(650, 580, 200, 50, "MAIN MENU", color=settings.DARK_GRAY)

        # how-to-play demo state
        self.demo_start = None

        # first-time tutorial shown once
        if not self.tutorial_shown:
            self.state = "tutorial"
            self.tutorial_shown = True
            self.save["tutorial_shown"] = True
            save_save(self.save)

    # ---------- display ----------
    # The game always draws onto a fixed 1000x700 canvas (self.screen).
    # The real window is self.display. In fullscreen the canvas is scaled to
    # fit the screen while keeping its shape, so nothing ever looks stretched
    # or squashed; the spare space at the sides is filled with water colour.
    def set_display_mode(self):
        w, h = settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT
        # Re-create the window from scratch, otherwise SDL can keep the old
        # (fullscreen) size when we switch back to a window.
        pygame.display.quit()
        pygame.display.init()
        if self.fullscreen:
            # (0, 0) = "use the whole desktop"
            try:
                self.display = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            except Exception:
                self.display = pygame.display.set_mode((w, h), pygame.FULLSCREEN)
        else:
            self.display = pygame.display.set_mode((w, h))
        pygame.display.set_caption("Aqua Rivals")
        # the canvas we draw on never changes size or moves
        self.canvas = pygame.Surface((w, h)).convert()
        self.screen = self.canvas
        self.update_view()
        self._bars = None
        self._scaled = None

    def update_view(self):
        """Work out where the scaled canvas sits inside the window."""
        w, h = settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT
        dw, dh = self.display.get_size()
        self.view_scale = min(dw / w, dh / h)
        vw = min(dw, int(round(w * self.view_scale)))
        vh = min(dh, int(round(h * self.view_scale)))
        self.view_size = (vw, vh)
        self.view_offset = ((dw - vw) // 2, (dh - vh) // 2)

    def _make_bars(self):
        """Water gradient that fills the space around the canvas."""
        w, h = self.display.get_size()
        bars = pygame.Surface((w, h)).convert()
        top, bottom = settings.WATER_LIGHT, (14, 44, 86)
        for y in range(h):
            t = y / max(1, h - 1)
            col = (int(top[0] + (bottom[0] - top[0]) * t),
                   int(top[1] + (bottom[1] - top[1]) * t),
                   int(top[2] + (bottom[2] - top[2]) * t))
            pygame.draw.line(bars, col, (0, y), (w, y))
        return bars

    def present(self):
        """Show the canvas: 1:1 in a window, scaled to fit in fullscreen."""
        if self.view_size == self.canvas.get_size():
            self.display.blit(self.canvas, (0, 0))    # windowed: 1:1, fast
        else:
            if self._bars is None or self._bars.get_size() != self.display.get_size():
                self._bars = self._make_bars()
            dw, dh = self.display.get_size()
            ox, oy = self.view_offset
            vw, vh = self.view_size
            # only the margins around the canvas need painting
            if ox > 0:
                self.display.blit(self._bars, (0, 0), (0, 0, ox, dh))
                self.display.blit(self._bars, (ox + vw, 0),
                                  (ox + vw, 0, dw - ox - vw, dh))
            if oy > 0:
                self.display.blit(self._bars, (0, 0), (0, 0, dw, oy))
                self.display.blit(self._bars, (0, oy + vh),
                                  (0, oy + vh, dw, dh - oy - vh))
            # reuse one destination surface instead of allocating every frame
            if self._scaled is None or self._scaled.get_size() != self.view_size:
                self._scaled = pygame.Surface(self.view_size).convert()
            pygame.transform.smoothscale(self.canvas, self.view_size, self._scaled)
            self.display.blit(self._scaled, self.view_offset)
        pygame.display.flip()

    def to_canvas(self, pos):
        """Convert a real mouse position into 1000x700 canvas coordinates."""
        if self.view_size == self.canvas.get_size():
            return pos
        x = (pos[0] - self.view_offset[0]) / self.view_scale
        y = (pos[1] - self.view_offset[1]) / self.view_scale
        return (int(x), int(y))

    def mouse_pos(self):
        return self.to_canvas(pygame.mouse.get_pos())

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.set_display_mode()
        # keep the menu button label in sync
        for b in self.menu_buttons:
            if b.text in ("FULLSCREEN", "WINDOWED"):
                b.text = "WINDOWED" if self.fullscreen else "FULLSCREEN"

    # ---------- state helpers ----------
    def start_level(self, idx):
        self.level_index = idx
        self.level = LVL.LEVELS[idx]
        self.players = [Player(1, "P1", settings.BLUE, "left"),
                        Player(2, "P2", settings.RED, "right")]
        self.wild_fish = []
        self.owned_fish = []
        self.coins_list = []
        self.time_left = self.level["timer"]
        self.frame = 0
        self.spawn_timer = 0
        self.coin_timer = 0
        self.level_result = None
        self.finish_frames = None      # counts down after a mission is completed
        self.mission_player = None
        # initial fish and coins
        for _ in range(4):
            self.spawn_wild_fish()
        for _ in range(3):
            self.spawn_coin()
        self.ensure_spawns()
        self.state = "playing"

    def _side_bounds(self, side):
        if side == "left":
            return (settings.ARENA_LEFT, settings.ARENA_TOP, settings.DIVIDER_X, settings.ARENA_BOTTOM)
        return (settings.DIVIDER_X, settings.ARENA_TOP, settings.ARENA_RIGHT, settings.ARENA_BOTTOM)

    def _random_point(self, side):
        b = self._side_bounds(side)
        x = random.randint(b[0] + 20, b[2] - 20)
        y = random.randint(b[1] + 20, b[3] - 20)
        return x, y

    def spawn_wild_fish(self, side=None):
        if side is None:
            side = random.choice(["left", "right"])
        ftypes = self.level["unlocked_fish"]
        # rare/legendary spawn less often
        r = random.random()
        if "legendary" in ftypes and r < 0.05:
            ft = "legendary"
        elif "rare" in ftypes and r < 0.2:
            ft = "rare"
        elif "uncommon" in ftypes and r < 0.5:
            ft = "uncommon"
        else:
            ft = "common"
        x, y = self._random_point(side)
        f = Fish(ft, x, y, owned=False)
        f._bounds = self._side_bounds(side)
        mul = self.level["fish_speed_mul"]
        f.speed = f.speed * mul
        f.vx = f.vx * mul
        f.vy = f.vy * mul
        self.wild_fish.append(f)

    def spawn_coin(self, side=None):
        if side is None:
            side = random.choice(["left", "right"])
        x, y = self._random_point(side)
        self.coins_list.append(Coin(x, y, value=random.choice([5, 10, 15])))

    def fish_on_side(self, f, side):
        return (f.x < settings.DIVIDER_X) if side == "left" else (f.x >= settings.DIVIDER_X)

    def coin_on_side(self, c, side):
        return (c.x < settings.DIVIDER_X) if side == "left" else (c.x >= settings.DIVIDER_X)

    def ensure_spawns(self):
        """Make sure BOTH sides always have fish and coins to play with."""
        for side in ("left", "right"):
            n_fish = len([f for f in self.wild_fish if self.fish_on_side(f, side)])
            while n_fish < settings.MIN_FISH_PER_SIDE and len(self.wild_fish) < settings.MAX_WILD_FISH:
                self.spawn_wild_fish(side)
                n_fish += 1
            n_coins = len([c for c in self.coins_list if self.coin_on_side(c, side)])
            while n_coins < settings.MIN_COINS_PER_SIDE and len(self.coins_list) < settings.MAX_COINS:
                self.spawn_coin(side)
                n_coins += 1

    def mission_complete(self, p):
        t = self.level["targets"]
        ok = True
        if "collect_fish" in t and p.fish_caught < t["collect_fish"]:
            ok = False
        if "earn_coins" in t and p.coins_earned < t["earn_coins"]:
            ok = False
        if "rare_fish" in t and p.rare_caught < t["rare_fish"]:
            ok = False
        if "legendary_fish" in t and p.legendary_caught < t["legendary_fish"]:
            ok = False
        if "grow_fish" in t and p.grown_count < t["grow_fish"]:
            ok = False
        if "sell_fish" in t and p.sold_count < t["sell_fish"]:
            ok = False
        if "feed_fish" in t and p.fed_count < t["feed_fish"]:
            ok = False
        if "own_fish" in t and len(p.owned_fish) < t["own_fish"]:
            ok = False
        if "buy_decorations" in t and p.decorations < t["buy_decorations"]:
            ok = False
        if "happiness" in t and p.happiness < t["happiness"]:
            ok = False
        return ok

    def end_level(self):
        p1, p2 = self.players
        if p1.score > p2.score:
            winner = 1
        elif p2.score > p1.score:
            winner = 2
        else:
            winner = 0  # draw
        # stars based on winner's score (or max)
        maxscore = max(p1.score, p2.score)
        stars = 1
        # mission completed by at least one?
        mission_met = self.mission_complete(p1) or self.mission_complete(p2)
        if mission_met:
            stars = 1
        if maxscore >= self.level["target_score"]:
            stars = max(stars, 2)
        if maxscore >= self.level["bonus_score"]:
            stars = max(stars, 3)
        # update totals
        self.total_scores[1] += p1.score
        self.total_scores[2] += p2.score
        if winner == 1:
            self.levels_won[1] += 1
        elif winner == 2:
            self.levels_won[2] += 1
        else:
            self.draws += 1

        lid = str(self.level["id"])
        prev = int(self.stars.get(lid, 0))
        if stars > prev:
            self.stars[lid] = stars
        self.level_wins[lid] = winner if winner != 0 else "draw"

        # unlock next
        if self.level["id"] < 10:
            nxt = self.level["id"] + 1
            if nxt not in self.unlocked:
                self.unlocked.add(nxt)

        self.save["unlocked_levels"] = sorted(self.unlocked)
        self.save["stars"] = self.stars
        self.save["level_wins"] = self.level_wins
        save_save(self.save)

        self.level_result = {
            "winner": winner,
            "stars": stars,
            "p1": p1, "p2": p2,
        }
        if self.level["id"] == 10:
            self.sound.play("victory")
            self.state = "championship"
        else:
            self.sound.play("level_complete")
            self.state = "level_complete"

    # ---------- update ----------
    def update_playing(self):
        if self.state != "playing":
            return
        pressed = pygame.key.get_pressed()
        p1, p2 = self.players
        p1.handle_input(pressed)
        p2.handle_input(pressed)

        # timer
        self.frame += 1
        if self.frame % settings.FPS == 0:
            self.time_left -= 1
            if self.time_left <= 0:
                self.end_level()
                return

        # spawn wild fish and coins -> keep BOTH sides stocked
        self.spawn_timer += 1
        if self.spawn_timer >= 30:
            self.spawn_timer = 0
            self.ensure_spawns()

        # a player completing all mission targets ends the level (after a short banner)
        if self.finish_frames is None:
            for p in self.players:
                if self.mission_complete(p):
                    self.finish_frames = int(settings.MISSION_END_DELAY * settings.FPS)
                    self.mission_player = p
                    self.sound.play("mission")
                    break
        else:
            self.finish_frames -= 1
            if self.finish_frames <= 0:
                self.end_level()
                return

        # update fish
        mul = self.level["fish_speed_mul"]
        for f in self.wild_fish:
            if not hasattr(f, "_bounds"):
                f._bounds = (settings.ARENA_LEFT, settings.ARENA_TOP, settings.DIVIDER_X, settings.ARENA_BOTTOM)
            # apply speed mul roughly by scaling vx/vy? We'll just update normally; mul stored for future. 
            f.update(f._bounds)
        for f in self.owned_fish:
            if f.owner is not None:
                if f.owner.side == "left":
                    b = (settings.ARENA_LEFT, settings.ARENA_TOP, settings.DIVIDER_X, settings.ARENA_BOTTOM)
                else:
                    b = (settings.DIVIDER_X, settings.ARENA_TOP, settings.ARENA_RIGHT, settings.ARENA_BOTTOM)
                f.update(b)

        for c in self.coins_list:
            c.update()

        # fish growth over time for owned fish (slow)
        if self.frame % (settings.FPS * 3) == 0:
            for f in self.owned_fish:
                if f.growth < 5 and random.random() < 0.3:
                    f.growth += 1
                    f.size = 10 + f.growth * 2
                    f.owner.grown_count += 1
                    f.owner.add_score(20)

        # handle interactions via edge detection on keys
        # We'll handle in event loop instead; but update needs nothing else.

        # remove dead
        self.wild_fish = [f for f in self.wild_fish if f.alive]
        self.owned_fish = [f for f in self.owned_fish if f.alive]
        self.coins_list = [c for c in self.coins_list if c.alive]

        # happiness
        for p in self.players:
            p.update_happiness()

    def handle_keydown(self, key):
        # interactions
        pressed_keys = pygame.key.get_pressed()
        # find which player pressed feed/interact by key
        acting = None
        action = None
        if key in (settings.P1_KEYS["feed"],):
            acting = self.players[0]; action = "feed"
        elif key in (settings.P1_KEYS["interact"],):
            acting = self.players[0]; action = "interact"
        elif key in (settings.P2_KEYS["feed"],):
            acting = self.players[1]; action = "feed"
        elif key in (settings.P2_KEYS["interact"],):
            acting = self.players[1]; action = "interact"

        if acting is None or self.state != "playing":
            return
        p = acting

        if action == "feed":
            # if near wild fish -> catch
            caught = None
            for f in self.wild_fish:
                d = math.hypot(f.x - p.x, f.y - p.y)
                if d < settings.INTERACT_RADIUS:
                    # ensure same side
                    if (p.side == "left" and f.x < settings.DIVIDER_X) or (p.side == "right" and f.x >= settings.DIVIDER_X):
                        caught = f
                        break
            if caught is not None:
                self.sound.play("catch")
                caught.alive = False
                self.wild_fish.remove(caught)
                # convert to owned
                of = Fish(caught.ftype, p.x, p.y, owned=True, owner=p)
                # bounds will be set in update
                self.owned_fish.append(of)
                p.owned_fish.append(of)
                p.fish_caught += 1
                p.add_score(caught.base_value)
                p.add_coins(caught.base_value // 2)
                if caught.rarity == "rare":
                    p.rare_caught += 1
                if caught.rarity == "legendary":
                    p.legendary_caught += 1
                # mission bonus for rare first-catch handled by score
            else:
                # feed an owned fish near player
                for f in self.owned_fish:
                    if f.owner is p:
                        d = math.hypot(f.x - p.x, f.y - p.y)
                        if d < settings.INTERACT_RADIUS:
                            if f.feed():
                                self.sound.play("feed")
                                p.fed_count += 1
                                p.add_score(5)
                            break
        elif action == "interact":
            # collect coin
            collected_coin = None
            for c in self.coins_list:
                d = math.hypot(c.x - p.x, c.y - p.y)
                if d < settings.INTERACT_RADIUS:
                    collected_coin = c
                    break
            if collected_coin is not None:
                self.sound.play("coin")
                collected_coin.alive = False
                self.coins_list.remove(collected_coin)
                p.add_coins(collected_coin.value)
                p.add_score(collected_coin.value)
                return
            # sell owned fish
            for f in list(self.owned_fish):
                if f.owner is p:
                    d = math.hypot(f.x - p.x, f.y - p.y)
                    if d < settings.INTERACT_RADIUS:
                        # sell if grown
                        self.sound.play("sell")
                        self.owned_fish.remove(f)
                        p.owned_fish.remove(f)
                        f.alive = False
                        gain = f.value()
                        p.add_coins(gain)
                        p.add_score(10)
                        p.sold_count += 1
                        return
            # shop buy
            shop_rect = None
            if p.side == "left":
                shop_rect = pygame.Rect(settings.ARENA_LEFT + 10, settings.ARENA_BOTTOM - 40, 120, 30)
            else:
                shop_rect = pygame.Rect(settings.ARENA_RIGHT - 130, settings.ARENA_BOTTOM - 40, 120, 30)
            if shop_rect.collidepoint(p.x, p.y):
                # try buy cheapest affordable unlocked fish
                ftypes = self.level["unlocked_fish"]
                order = ["common", "uncommon", "rare", "legendary"]
                costs = {"common": 50, "uncommon": 100, "rare": 200, "legendary": 500}
                for ft in order:
                    if ft in ftypes and costs[ft] <= p.coins:
                        self.sound.play("buy")
                        p.coins -= costs[ft]
                        of = Fish(ft, p.x, p.y, owned=True, owner=p)
                        self.owned_fish.append(of)
                        p.owned_fish.append(of)
                        p.decorations += 0
                        # decoration count not incremented here; separate buy decoration
                        p.add_score(costs[ft] // 5)
                        return
                # buy decoration if enough coins and not buying fish: press interact on shop with D? 
                # We'll allow decoration purchase if coins>=80 and owned fish count ok
                if p.coins >= 80:
                    self.sound.play("buy")
                    p.coins -= 80
                    p.decorations += 1
                    p.add_score(10)

    # ---------- draw ----------
    def draw_playing(self):
        self.screen.fill(settings.WATER_BLUE)
        # arena bg
        pygame.draw.rect(self.screen, settings.WATER_LIGHT,
                         (settings.ARENA_LEFT, settings.ARENA_TOP,
                          settings.ARENA_RIGHT - settings.ARENA_LEFT,
                          settings.ARENA_BOTTOM - settings.ARENA_TOP))
        # divider
        pygame.draw.line(self.screen, settings.SAND, (settings.DIVIDER_X, settings.ARENA_TOP),
                         (settings.DIVIDER_X, settings.ARENA_BOTTOM), 4)
        # sand bottom
        pygame.draw.rect(self.screen, settings.SAND,
                         (settings.ARENA_LEFT, settings.ARENA_BOTTOM,
                          settings.ARENA_RIGHT - settings.ARENA_LEFT, 40))

        # coins
        for c in self.coins_list:
            c.draw(self.screen)
        # wild fish
        for f in self.wild_fish:
            f.draw(self.screen)
        # owned fish
        for f in self.owned_fish:
            f.draw(self.screen)
        # players
        for p in self.players:
            p.draw(self.screen)

        # shop zones
        for p in self.players:
            if p.side == "left":
                r = pygame.Rect(settings.ARENA_LEFT + 10, settings.ARENA_BOTTOM - 40, 120, 30)
            else:
                r = pygame.Rect(settings.ARENA_RIGHT - 130, settings.ARENA_BOTTOM - 40, 120, 30)
            pygame.draw.rect(self.screen, settings.PURPLE, r, border_radius=6)
            draw_text(self.screen, "SHOP", 16, settings.WHITE, r.centerx, r.centery)

        # mission complete banner
        if self.finish_frames is not None and self.mission_player is not None:
            banner = pygame.Surface((640, 130), pygame.SRCALPHA)
            banner.fill((0, 0, 0, 160))
            self.screen.blit(banner, (180, 235))
            pygame.draw.rect(self.screen, settings.GOLD, (180, 235, 640, 130), 3, border_radius=10)
            draw_text(self.screen, f"{self.mission_player.name} MISSION COMPLETE!", 30,
                      settings.GOLD, 500, 280, display=True)
            draw_text(self.screen, "Level finishing...", 22, settings.WHITE, 500, 325)

        # top bar
        pygame.draw.rect(self.screen, settings.DARK_GRAY, (0, 0, settings.SCREEN_WIDTH, 100))
        p1, p2 = self.players
        draw_text(self.screen, f"P1 Coins: {p1.coins}", 22, settings.YELLOW, 120, 20, center=False)
        draw_text(self.screen, f"P1 Score: {p1.score}", 22, settings.WHITE, 120, 45, center=False)
        draw_text(self.screen, f"P1 Fish: {len(p1.owned_fish)}", 18, settings.WHITE, 120, 70, center=False)
        draw_text(self.screen, f"LEVEL {self.level['id']}", 28, settings.GOLD, 500, 30, display=True)
        draw_text(self.screen, self.level["name"], 18, settings.WHITE, 500, 62)
        draw_text(self.screen, f"P2 Coins: {p2.coins}", 22, settings.YELLOW, 760, 20, center=False)
        draw_text(self.screen, f"P2 Score: {p2.score}", 22, settings.WHITE, 760, 45, center=False)
        draw_text(self.screen, f"P2 Fish: {len(p2.owned_fish)}", 18, settings.WHITE, 760, 70, center=False)

        # bottom bar
        pygame.draw.rect(self.screen, settings.DARK_GRAY, (0, settings.ARENA_BOTTOM + 40, settings.SCREEN_WIDTH, 100))
        draw_text(self.screen, f"P1 Mission: {LVL.mission_text(self.level['targets'])}", 16, settings.WHITE, 20, settings.ARENA_BOTTOM + 50, center=False)
        draw_text(self.screen, f"P2 Mission: {LVL.mission_text(self.level['targets'])}", 16, settings.WHITE, 20, settings.ARENA_BOTTOM + 70, center=False)
        draw_text(self.screen, f"TIME: {self.time_left}", 28, settings.GOLD, 900, settings.ARENA_BOTTOM + 60)
        # mission progress quick
        draw_text(self.screen, f"P1 prog: {self.progress_str(p1)}", 14, settings.GREEN, 20, settings.ARENA_BOTTOM + 90, center=False)
        draw_text(self.screen, f"P2 prog: {self.progress_str(p2)}", 14, settings.RED, 520, settings.ARENA_BOTTOM + 90, center=False)

    def progress_str(self, p):
        t = self.level["targets"]
        parts = []
        for k, v in t.items():
            cur = 0
            if k == "collect_fish": cur = p.fish_caught
            elif k == "earn_coins": cur = p.coins_earned
            elif k == "rare_fish": cur = p.rare_caught
            elif k == "legendary_fish": cur = p.legendary_caught
            elif k == "grow_fish": cur = p.grown_count
            elif k == "sell_fish": cur = p.sold_count
            elif k == "feed_fish": cur = p.fed_count
            elif k == "own_fish": cur = len(p.owned_fish)
            elif k == "buy_decorations": cur = p.decorations
            elif k == "happiness": cur = p.happiness
            parts.append(f"{k}:{cur}/{v}")
        return " ".join(parts)

    # ---------- other screens ----------
    def draw_menu(self):
        background.draw_background(self.screen, pygame.time.get_ticks() / 1000.0)
        background.panel(self.screen, (240, 70, 520, 140), alpha=110)
        draw_text(self.screen, "AQUA RIVALS", 68, settings.GOLD, 500, 118, display=True)
        draw_text(self.screen, "2 PLAYER AQUARIUM BATTLE", 28, settings.WHITE, 500, 178, bold=True)
        background.panel(self.screen, (370, 240, 260, 350), alpha=90)
        for b in self.menu_buttons:
            b.update(self.mouse_pos())
            b.draw(self.screen)
        draw_text(self.screen, "F11 = Fullscreen", 16, (215, 235, 245), 500, 620)

    def draw_level_select(self):
        background.draw_background(self.screen, pygame.time.get_ticks() / 1000.0)
        background.panel(self.screen, (300, 25, 400, 70), alpha=110)
        draw_text(self.screen, "LEVEL SELECT", 42, settings.GOLD, 500, 60, display=True)
        # grid 5x2
        x0, y0 = 120, 140
        for i, lvl in enumerate(LVL.LEVELS):
            r = i // 5
            c = i % 5
            x = x0 + c * 170
            y = y0 + r * 200
            unlocked = (lvl["id"] in self.unlocked)
            # box
            color = settings.BLUE if unlocked else settings.GRAY
            pygame.draw.rect(self.screen, color, (x, y, 150, 160), border_radius=10)
            pygame.draw.rect(self.screen, settings.WHITE, (x, y, 150, 160), 2, border_radius=10)
            draw_text(self.screen, f"LEVEL {lvl['id']}", 22, settings.WHITE, x + 75, y + 25)
            if unlocked:
                s = int(self.stars.get(str(lvl["id"]), 0))
                draw_stars(self.screen, s, x + 75, y + 62, size=12)
                draw_text(self.screen, lvl["name"], 14, settings.WHITE, x + 75, y + 100)
            else:
                draw_lock(self.screen, x + 75, y + 85, size=16)
        self.back_btn.update(self.mouse_pos())
        self.back_btn.draw(self.screen)

    def draw_how_to_play(self):
        background.draw_background(self.screen, pygame.time.get_ticks() / 1000.0)
        background.panel(self.screen, (300, 20, 400, 70), alpha=110)
        background.panel(self.screen, (150, 100, 700, 400), alpha=100)
        draw_text(self.screen, "HOW TO PLAY", 42, settings.GOLD, 500, 50, display=True)
        lines = [
            "PLAYER 1:  W A S D = Move   F = Feed/Catch   G = Collect/Interact",
            "PLAYER 2:  Arrow Keys = Move   L = Feed/Catch   K = Collect/Interact",
            "",
            "1. Collect Fish",
            "2. Feed Fish",
            "3. Grow Fish",
            "4. Earn Coins",
            "5. Buy Better Fish (Shop)",
            "6. Complete Missions",
            "7. Beat Your Opponent",
            "",
            "F11 = Fullscreen    ESC = Pause / Back (leaves fullscreen first)",
        ]
        y = 120
        for ln in lines:
            draw_text(self.screen, ln, 22, settings.WHITE, 500, y)
            y += 32
        # demo button
        db = Button(400, 560, 200, 50, "WATCH DEMO")
        db.update(self.mouse_pos())
        db.draw(self.screen)
        self.back_btn.update(self.mouse_pos())
        self.back_btn.draw(self.screen)
        # store for click handling
        self._demo_btn = db

    def draw_tutorial(self):
        background.draw_background(self.screen, pygame.time.get_ticks() / 1000.0)
        background.panel(self.screen, (100, 80, 800, 380), alpha=120)
        draw_text(self.screen, "WELCOME TO AQUA RIVALS!", 40, settings.GOLD, 500, 120, display=True)
        for i, ln in enumerate([
            "Two Players. One Keyboard. One Aquarium Battle.",
            "Collect fish. Grow your aquarium. Earn coins.",
            "Complete missions. Beat your opponent!",
        ]):
            draw_text(self.screen, ln, 24, settings.WHITE, 500, 200 + i * 36)
        sb = Button(400, 420, 200, 50, "START GAME")
        sb.update(self.mouse_pos())
        sb.draw(self.screen)
        self._start_btn = sb

    def draw_paused(self):
        self.draw_playing()
        # overlay
        s = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 150))
        self.screen.blit(s, (0, 0))
        draw_text(self.screen, "PAUSED", 56, settings.GOLD, 500, 260, display=True)
        draw_text(self.screen, "P1: W A S D + F + G", 20, settings.WHITE, 500, 330)
        draw_text(self.screen, "P2: ARROWS + L + K", 20, settings.WHITE, 500, 360)
        draw_text(self.screen, "ESC = Resume / Leave Fullscreen    F11 = Fullscreen", 17, (215, 235, 245), 500, 455)
        self.resume_btn.update(self.mouse_pos())
        self.resume_btn.draw(self.screen)

    def draw_level_complete(self):
        self.screen.fill((20, 60, 120))
        res = self.level_result
        p1, p2 = res["p1"], res["p2"]
        draw_text(self.screen, "LEVEL COMPLETE!", 46, settings.GOLD, 500, 60, display=True)
        draw_text(self.screen, f"Player 1 Score: {p1.score}", 24, settings.WHITE, 500, 130)
        draw_text(self.screen, f"Player 2 Score: {p2.score}", 24, settings.WHITE, 500, 160)
        draw_text(self.screen, f"Player 1 Coins: {p1.coins}", 24, settings.WHITE, 500, 200)
        draw_text(self.screen, f"Player 2 Coins: {p2.coins}", 24, settings.WHITE, 500, 230)
        draw_text(self.screen, f"Player 1 Fish: {len(p1.owned_fish)}", 24, settings.WHITE, 500, 270)
        draw_text(self.screen, f"Player 2 Fish: {len(p2.owned_fish)}", 24, settings.WHITE, 500, 300)
        stars = res["stars"]
        draw_text(self.screen, "Stars:", 28, settings.WHITE, 430, 352)
        draw_stars(self.screen, stars, 520, 350, size=17)
        w = res["winner"]
        if w == 0:
            txt = "DRAW!"
        else:
            txt = f"PLAYER {w} WINS!"
        draw_text(self.screen, txt, 38, settings.GREEN if w == 1 else settings.RED, 500, 410, display=True)
        self.next_btn.update(self.mouse_pos())
        self.next_btn.draw(self.screen)
        self.replay_btn.update(self.mouse_pos())
        self.replay_btn.draw(self.screen)
        self.menu_btn.update(self.mouse_pos())
        self.menu_btn.draw(self.screen)

    def draw_championship(self):
        self.screen.fill((20, 60, 120))
        draw_text(self.screen, "AQUA CHAMPIONSHIP", 46, settings.GOLD, 500, 60, display=True)
        draw_text(self.screen, f"Player 1 Total Score: {self.total_scores[1]}", 24, settings.WHITE, 500, 140)
        draw_text(self.screen, f"Player 2 Total Score: {self.total_scores[2]}", 24, settings.WHITE, 500, 170)
        draw_text(self.screen, f"Player 1 Levels Won: {self.levels_won[1]}", 24, settings.WHITE, 500, 210)
        draw_text(self.screen, f"Player 2 Levels Won: {self.levels_won[2]}", 24, settings.WHITE, 500, 240)
        draw_text(self.screen, f"Draws: {self.draws}", 24, settings.WHITE, 500, 270)
        if self.total_scores[1] > self.total_scores[2]:
            champ = "PLAYER 1"
        elif self.total_scores[2] > self.total_scores[1]:
            champ = "PLAYER 2"
        else:
            champ = "DRAW"
        draw_text(self.screen, "AQUA CHAMPION", 30, settings.GOLD, 500, 330, display=True)
        draw_text(self.screen, champ, 42, settings.GREEN, 500, 380, display=True)
        pa = Button(380, 470, 240, 50, "PLAY AGAIN")
        mm = Button(380, 540, 240, 50, "MAIN MENU", color=settings.DARK_GRAY)
        pa.update(self.mouse_pos()); pa.draw(self.screen)
        mm.update(self.mouse_pos()); mm.draw(self.screen)
        self._pa_btn = pa; self._mm_btn = mm

    def draw_demo(self):
        if self.demo_start is None:
            self.demo_start = pygame.time.get_ticks() / 1000.0
        t = pygame.time.get_ticks() / 1000.0 - self.demo_start
        demo_mod.draw_demo(self.screen, t)
        self.back_btn.update(self.mouse_pos())
        self.back_btn.draw(self.screen)

    def draw_level_select_click(self, pos):
        x0, y0 = 120, 140
        for i, lvl in enumerate(LVL.LEVELS):
            r = i // 5
            c = i % 5
            x = x0 + c * 170
            y = y0 + r * 200
            rect = pygame.Rect(x, y, 150, 160)
            if rect.collidepoint(pos):
                if lvl["id"] in self.unlocked:
                    self.start_level(i)
                return

    # ---------- music ----------
    def update_music(self):
        # background music only on the home/menu screens
        menu_states = ("menu", "level_select", "how_to_play", "tutorial", "demo")
        if self.state in menu_states:
            self.sound.start_music()
        else:
            self.sound.stop_music()

    # ---------- main loop ----------
    def run(self):
        while self.running:
            dt = self.clock.tick(settings.FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F11:
                        self.toggle_fullscreen()
                    elif event.key == pygame.K_ESCAPE:
                        if self.fullscreen:
                            # ESC drops out of fullscreen first
                            self.toggle_fullscreen()
                        elif self.state == "playing":
                            self.state = "paused"
                        elif self.state == "paused":
                            self.state = "playing"
                        elif self.state == "demo":
                            self.state = "how_to_play"
                        elif self.state == "level_select":
                            self.state = "menu"
                    else:
                        self.handle_keydown(event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event)

            if self.state == "playing":
                self.update_playing()

            self.update_music()

            # draw
            if self.state == "menu":
                self.draw_menu()
            elif self.state == "level_select":
                self.draw_level_select()
            elif self.state == "how_to_play":
                self.draw_how_to_play()
            elif self.state == "tutorial":
                self.draw_tutorial()
            elif self.state == "playing":
                self.draw_playing()
            elif self.state == "paused":
                self.draw_paused()
            elif self.state == "level_complete":
                self.draw_level_complete()
            elif self.state == "championship":
                self.draw_championship()
            elif self.state == "demo":
                self.draw_demo()

            self.present()

        pygame.quit()

    def handle_click(self, event):
        pos = self.to_canvas(event.pos)
        if pos == event.pos:
            ev = event
        else:
            # window is scaled: give the buttons canvas coordinates
            ev = pygame.event.Event(event.type, {"button": event.button, "pos": pos})
        # click sound if any visible button was pressed
        buttons = self.menu_buttons + [self.back_btn, self.resume_btn,
                                       self.next_btn, self.replay_btn, self.menu_btn]
        for attr in ("_demo_btn", "_start_btn", "_pa_btn", "_mm_btn"):
            b = getattr(self, attr, None)
            if b is not None:
                buttons.append(b)
        if any(b.rect.collidepoint(pos) for b in buttons):
            self.sound.play("click")
        if self.state == "menu":
            for b in self.menu_buttons:
                if b.clicked(ev):
                    if b.text == "PLAY":
                        # play highest unlocked? go level select
                        self.state = "level_select"
                    elif b.text == "LEVEL SELECT":
                        self.state = "level_select"
                    elif b.text == "HOW TO PLAY":
                        self.state = "how_to_play"
                    elif b.text in ("FULLSCREEN", "WINDOWED"):
                        self.toggle_fullscreen()
                    elif b.text == "EXIT":
                        self.running = False
        elif self.state == "level_select":
            if self.back_btn.clicked(ev):
                self.state = "menu"
            else:
                self.draw_level_select_click(pos)
        elif self.state == "how_to_play":
            if self.back_btn.clicked(ev):
                self.state = "menu"
            if hasattr(self, "_demo_btn") and self._demo_btn.clicked(ev):
                self.demo_start = None
                self.state = "demo"
        elif self.state == "tutorial":
            if hasattr(self, "_start_btn") and self._start_btn.clicked(ev):
                self.state = "menu"
        elif self.state == "paused":
            if self.resume_btn.clicked(ev):
                self.state = "playing"
        elif self.state == "level_complete":
            if self.next_btn.clicked(ev):
                nid = self.level["id"]  # 0-based? level id
                if nid < 10:
                    self.start_level(nid)  # level id 1 -> index 1? careful
            if self.replay_btn.clicked(ev):
                self.start_level(self.level["id"] - 1)
            if self.menu_btn.clicked(ev):
                self.state = "menu"
        elif self.state == "championship":
            if hasattr(self, "_pa_btn") and self._pa_btn.clicked(ev):
                # reset totals
                self.total_scores = {1: 0, 2: 0}
                self.levels_won = {1: 0, 2: 0}
                self.draws = 0
                self.start_level(0)
            if hasattr(self, "_mm_btn") and self._mm_btn.clicked(ev):
                self.state = "menu"
        elif self.state == "demo":
            if self.back_btn.clicked(ev):
                self.state = "how_to_play"
