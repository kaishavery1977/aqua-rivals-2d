# level.py
# Level definitions (exactly 10). Each level has mission targets and timer.

import settings

# target keys used:
# collect_fish, earn_coins, rare_fish, legendary_fish,
# grow_fish, sell_fish, feed_fish, own_fish, buy_decorations, happiness
LEVELS = [
    {  # 1 FIRST FISH
        "id": 1, "name": "First Fish", "timer": 60,
        "targets": {"collect_fish": 5, "earn_coins": 100},
        "target_score": 200, "bonus_score": 300,
        "fish_speed_mul": 1.0, "spawn_rate": 1.0,
        "unlocked_fish": ["common", "uncommon"],
    },
    {  # 2 FISH COLLECTOR
        "id": 2, "name": "Fish Collector", "timer": 75,
        "targets": {"collect_fish": 7, "earn_coins": 150},
        "target_score": 300, "bonus_score": 450,
        "fish_speed_mul": 1.0, "spawn_rate": 1.1,
        "unlocked_fish": ["common", "uncommon"],
    },
    {  # 3 RARE DISCOVERY
        "id": 3, "name": "Rare Discovery", "timer": 90,
        "targets": {"rare_fish": 1, "earn_coins": 200},
        "target_score": 350, "bonus_score": 500,
        "fish_speed_mul": 1.1, "spawn_rate": 1.0,
        "unlocked_fish": ["common", "uncommon", "rare"],
    },
    {  # 4 GROWTH RACE
        "id": 4, "name": "Growth Race", "timer": 90,
        "targets": {"grow_fish": 5, "sell_fish": 3, "earn_coins": 250},
        "target_score": 450, "bonus_score": 600,
        "fish_speed_mul": 1.1, "spawn_rate": 1.1,
        "unlocked_fish": ["common", "uncommon", "rare"],
    },
    {  # 5 FEEDING FRENZY
        "id": 5, "name": "Feeding Frenzy", "timer": 100,
        "targets": {"feed_fish": 10, "grow_fish": 5, "earn_coins": 300, "happiness": 60},
        "target_score": 500, "bonus_score": 700,
        "fish_speed_mul": 1.2, "spawn_rate": 1.2,
        "unlocked_fish": ["common", "uncommon", "rare"],
    },
    {  # 6 AQUARIUM EXPANSION
        "id": 6, "name": "Aquarium Expansion", "timer": 110,
        "targets": {"own_fish": 8, "buy_decorations": 2, "earn_coins": 350},
        "target_score": 600, "bonus_score": 800,
        "fish_speed_mul": 1.2, "spawn_rate": 1.2,
        "unlocked_fish": ["common", "uncommon", "rare"],
    },
    {  # 7 RARE FISH HUNT
        "id": 7, "name": "Rare Fish Hunt", "timer": 110,
        "targets": {"rare_fish": 2, "grow_fish": 5, "earn_coins": 450},
        "target_score": 700, "bonus_score": 950,
        "fish_speed_mul": 1.4, "spawn_rate": 1.1,
        "unlocked_fish": ["common", "uncommon", "rare"],
    },
    {  # 8 SPEED CHALLENGE
        "id": 8, "name": "Speed Challenge", "timer": 60,
        "targets": {"collect_fish": 10, "earn_coins": 500},
        "target_score": 800, "bonus_score": 1000,
        "fish_speed_mul": 1.5, "spawn_rate": 1.4,
        "unlocked_fish": ["common", "uncommon", "rare"],
    },
    {  # 9 AQUARIUM MASTER
        "id": 9, "name": "Aquarium Master", "timer": 150,
        "targets": {"own_fish": 12, "rare_fish": 2, "grow_fish": 8, "earn_coins": 650},
        "target_score": 900, "bonus_score": 1200,
        "fish_speed_mul": 1.5, "spawn_rate": 1.3,
        "unlocked_fish": ["common", "uncommon", "rare", "legendary"],
    },
    {  # 10 AQUA CHAMPIONSHIP
        "id": 10, "name": "Aqua Championship", "timer": 300,
        "targets": {"own_fish": 15, "rare_fish": 3, "legendary_fish": 1,
                    "grow_fish": 10, "earn_coins": 1000},
        "target_score": 1200, "bonus_score": 1600,
        "fish_speed_mul": 1.6, "spawn_rate": 1.4,
        "unlocked_fish": ["common", "uncommon", "rare", "legendary"],
    },
]


def mission_text(targets):
    parts = []
    if "collect_fish" in targets:
        parts.append(f"Collect {targets['collect_fish']} fish")
    if "earn_coins" in targets:
        parts.append(f"Earn {targets['earn_coins']} coins")
    if "rare_fish" in targets:
        parts.append(f"Catch {targets['rare_fish']} rare")
    if "legendary_fish" in targets:
        parts.append(f"Catch {targets['legendary_fish']} legendary")
    if "grow_fish" in targets:
        parts.append(f"Grow {targets['grow_fish']} fish")
    if "sell_fish" in targets:
        parts.append(f"Sell {targets['sell_fish']} grown fish")
    if "feed_fish" in targets:
        parts.append(f"Feed {targets['feed_fish']} fish")
    if "own_fish" in targets:
        parts.append(f"Own {targets['own_fish']} fish")
    if "buy_decorations" in targets:
        parts.append(f"Buy {targets['buy_decorations']} decorations")
    if "happiness" in targets:
        parts.append(f"Happiness >= {targets['happiness']}%")
    return " | ".join(parts)
