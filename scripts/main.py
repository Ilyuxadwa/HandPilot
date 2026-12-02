from unified_ui.logger import Logger
from unified_ui.audio import AudioController
from time import sleep

import utils
from game_profiler import GameProfiler
from game_parser import parse_hpgame, parse_voice
from controllers import WakeWordController, VoiceCommandController, CommandController, GestureController, GestureCommandController, GameProfilerController



logger = Logger()
audio_controller = None
voice_toggle = None
gesture_toggle = None

profilers: dict[str, GameProfiler] = {}



# ---------- Voice callbacks ----------

def on_wake_word_detected(name, score):
    wake_controller.stop()
    audio_controller.play("waiting")
    voice_controller.start()


def voice_command(parts):
    if parts == -1:
        audio_controller.play("wrong")
        wake_controller.start()
    else:
        execution = commands_controller.execute(parts)
        if execution == 1:
            audio_controller.play("ok")
            sleep(1)
            audio_controller.play(utils.choose_sound("done"))
        elif execution == 0:
            audio_controller.play("wrong")
            sleep(1)
            audio_controller.play(utils.choose_sound("unknown"))
        elif execution == -1:
            audio_controller.play("wrong")
        elif execution == -2:
            disable_gestures_controls()
        elif execution == 2:
            enable_gestures_controls()
        elif execution == -3:
            disable_voice_helper()
        else:
            audio_controller.play(utils.choose_sound(execution))
        wake_controller.start()



# ---------- Controllers ----------

wake_controller = WakeWordController(logger, on_wake_word_detected)
voice_controller = VoiceCommandController(logger, voice_command)
profiler_controller = GameProfilerController()
commands_controller = CommandController(logger, profiler_controller)
gesture_command_controller = GestureCommandController(logger)
gesture_controller = GestureController(logger, gesture_command_controller, profiler_controller.update, show_preview=False)



# ---------- Startup ----------

def load_profilers():
    loaded = {}
    for path in utils.game_files():
        profiler = GameProfiler(parse_hpgame(path))
        loaded[profiler.profile.name] = profiler
    return loaded


async def start(app):
    global audio_controller
    global profilers
    profilers = load_profilers()
    audio_controller = AudioController(app.page)
    audio_controller.set_volume(0.5)
    for name, src in utils.sound_files.items():
        audio_controller.add_sound(name, src)

    audio_controller.on_ready(lambda: app.navigate("main_page"))



# ---------- Toggles ----------

def disable_voice_helper():
    global voice_toggle
    if voice_toggle.value:
        wake_controller.stop()
        voice_toggle.value = False
        voice_toggle.update()
        audio_controller.play(utils.choose_sound("farewell"))


def enable_gestures_controls():
    global gesture_toggle
    if not gesture_toggle.value:
        gesture_controller.start()
        gesture_toggle.value = True
        gesture_toggle.update()
        audio_controller.play("gestures_on")


def disable_gestures_controls():
    global gesture_toggle
    if gesture_toggle.value:
        gesture_controller.stop()
        gesture_toggle.value = False
        gesture_toggle.update()
        audio_controller.play("gestures_off")


def toggle_voice_helper(state):
    if state:
        wake_controller.start()
        audio_controller.play(utils.choose_sound("greetings"))
    else:
        wake_controller.stop()
        audio_controller.play(utils.choose_sound("farewell"))


def toggle_gestures_controls(state):
    if state:
        gesture_controller.start()
        audio_controller.play("gestures_on")
    else:
        gesture_controller.stop()
        audio_controller.play("gestures_off")


def save_profiler_config(name, gestures, voices):
    profiler = profilers[name]
    for action, gesture in gestures.items():
        profiler.set_key(action, gesture.strip().lower())
    for action, text in voices.items():
        profiler.set_voice(action, parse_voice(text))
    logger.info(f"Saved config for {name}")


def toggle_game_profiler(name, enabled):
    profiler = profilers[name]
    if enabled:
        profiler_controller.add(profiler)
    else:
        profiler_controller.remove(profiler)
    gesture_controller.set_game_mode(bool(profiler_controller.profilers))
