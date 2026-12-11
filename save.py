# save.py
import json
import os
import settings


def default_save():
    return {
        "unlocked_levels": [1],
        "stars": {},          # level_id (str) -> int
        "level_wins": {},     # level_id -> player id or "draw"
        "high_scores": {},
    }


def load_save():
    if os.path.exists(settings.SAVE_FILE):
        try:
            with open(settings.SAVE_FILE, "r") as f:
                data = json.load(f)
            # ensure keys
            for k, v in default_save().items():
                data.setdefault(k, v)
            return data
        except Exception:
            return default_save()
    return default_save()


def save_save(data):
    try:
        with open(settings.SAVE_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass
