from flet import Icons
from unified_ui.paths import user_copy
import ctypes
import random
import sys
import json
import os



GAMES_DIR = "assets/games"
GAME_EXTENSION = ".hpgame"



# ---------- Config loading ----------

def load_config(name: str):
    with open(f"config/{name}", "r", encoding="utf-8") as f:
        return json.load(f)


icon_map = load_config("icons.json")
welcome_messages = load_config("welcome_messages.json")
sound_map = load_config("sounds.json")
sound_files = load_config("sound_files.json")
phrases = load_config("phrases.json")
commands_config = load_config("commands.json")
game_gestures = load_config("game_gestures.json")



# ---------- Storage format ----------

def save_dict(value: dict):
    return json.dumps(value, ensure_ascii=False)


def get_dict(raw):
    try:
        return json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        return {}



# ---------- Lookups ----------

def is_game_gesture(name: str):
    for hand in game_gestures["hands"]:
        if name.startswith(hand + "_") and name[len(hand) + 1:] in game_gestures["gestures"]:
            return True
    return name in game_gestures["gestures"]


def game_files():
    games_dir = user_copy(GAMES_DIR)
    return [os.path.join(games_dir, file_name) for file_name in sorted(os.listdir(games_dir)) if file_name.lower().endswith(GAME_EXTENSION)]


def icon(name: str):
    icon_key = icon_map.get(name)
    if icon_key is None:
        raise KeyError(f"No icon mapped for '{name}'")
    icon_value = getattr(Icons, icon_key, None)
    if icon_value is None:
        raise AttributeError(f"ft.Icons has no attribute '{icon_key}'")
    return icon_value


def welcome_message():
    msg = random.choice(list(welcome_messages))
    return icon("welcome-" + welcome_messages.get(msg)), msg


def foreground_window():
    user32 = ctypes.windll.user32
    handle = user32.GetForegroundWindow()
    buffer = ctypes.create_unicode_buffer(256)
    user32.GetWindowTextW(handle, buffer, 256)
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    return buffer.value.encode(encoding, "replace").decode(encoding) or "untitled window"


def choose_sound(name: str):
    sound_list = sound_map.get(name)
    if not sound_list:
        raise KeyError(f"No sounds mapped for '{name}'")
    return random.choice(sound_list)
