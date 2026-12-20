from unified_ui.logger import Logger
from unified_ui.audio import AudioController
from time import sleep

import utils
utils.silence_library_logs()

from game_profiler import GameProfiler
from game_parser import parse_hpgame, parse_voice
from controllers import WakeWordController, VoiceCommandController, CommandController, GestureController, GestureCommandController, GameProfilerController, GameVoiceController



logger = Logger()
audio_controller = None
voice_toggle = None
gesture_toggle = None

profilers: dict[str, GameProfiler] = {}
profilers_config = {}

settings = {
    "show_gestures_preview": False,
}



# ---------- Voice callbacks ----------

def on_wake_word_detected(name, score):
    wake_controller.stop()
    game_voice_controller.pause()
    audio_controller.play("waiting")
    voice_controller.start(gaming=bool(profiler_controller.profilers))


def voice_command(parts):
    if parts == -1:
        audio_controller.play("wrong")
        wake_controller.start()
        game_voice_controller.resume()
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
            return
        else:
            audio_controller.play(utils.choose_sound(execution))
        wake_controller.start()
        game_voice_controller.resume()



# ---------- Controllers ----------

wake_controller = WakeWordController(logger, on_wake_word_detected)
voice_controller = VoiceCommandController(logger, voice_command)
profiler_controller = GameProfilerController()
commands_controller = CommandController(logger, profiler_controller)
gesture_command_controller = GestureCommandController(logger)
gesture_controller = GestureController(logger, gesture_command_controller, profiler_controller.update, show_preview=settings["show_gestures_preview"])
game_voice_controller = GameVoiceController(logger, voice_controller.listener.model, profiler_controller)



# ---------- Settings ----------

def setting_changer(key):
    return lambda value: change_setting(key, value)


def change_setting(key, value):
    settings[key] = value
    if key == "show_gestures_preview":
        gesture_controller.show_preview = value



# ---------- Startup ----------

def load_profilers():
    loaded = {}
    for path in utils.game_files():
        profiler = GameProfiler(parse_hpgame(path))
        profiler.apply_user_config(profilers_config.get(profiler.profile.name, {}))
        loaded[profiler.profile.name] = profiler
    return loaded


async def start(app):
    global audio_controller
    global profilers
    global profilers_config
    profilers_config = utils.get_dict(await app.load("profilers_config"))
    profilers = load_profilers()
    audio_controller = AudioController(app.page)
    audio_controller.set_volume(0.5)



# ---------- Toggles ----------

def disable_voice_helper():
    global voice_toggle
    if voice_toggle.value:
        wake_controller.stop()
        logger.info("Voice helper disabled")
        voice_toggle.value = False
        voice_toggle.update()
        update_game_voice()
        audio_controller.play(utils.choose_sound("farewell"))


def enable_gestures_controls():
    global gesture_toggle
    if not gesture_toggle.value:
        gesture_controller.start()
        gesture_toggle.value = True
        gesture_toggle.update()
        audio_controller.play("gesture_control_on")


def disable_gestures_controls():
    global gesture_toggle
    if gesture_toggle.value:
        gesture_controller.stop()
        gesture_toggle.value = False
        gesture_toggle.update()
        audio_controller.play("gesture_control_off")


def toggle_voice_helper(state):
    if state:
        wake_controller.start()
        logger.info("Voice helper enabled, listening for the wake word")
        audio_controller.play(utils.choose_sound("greetings"))
    else:
        wake_controller.stop()
        logger.info("Voice helper disabled")
        audio_controller.play(utils.choose_sound("farewell"))
    update_game_voice()


def toggle_gestures_controls(state):
    if state:
        gesture_controller.start()
        audio_controller.play("gesture_control_on")
    else:
        gesture_controller.stop()
        audio_controller.play("gesture_control_off")


def save_profiler_config(app, name, gestures, voices):
    profiler = profilers[name]
    gestures = {action: gesture.strip().lower() for action, gesture in gestures.items()}
    unknown = [f"'{gesture}' ({action})" for action, gesture in gestures.items() if gesture and not utils.is_game_gesture(gesture)]
    if unknown:
        return "Unknown gestures: " + ", ".join(unknown)

    for action, gesture in gestures.items():
        profiler.set_key(action, gesture)
    for action, text in voices.items():
        profiler.set_voice(action, parse_voice(text))

    game_voice_controller.refresh()
    profilers_config[name] = profiler.user_config()
    app.page.run_task(save_profilers_config, app, name)
    return ""


async def save_profilers_config(app, name):
    await app.save("profilers_config", utils.save_dict(profilers_config))
    logger.info(f"Saved config for {name}")


def toggle_game_profiler(name, enabled):
    profiler = profilers[name]
    if enabled:
        profiler_controller.add(profiler)
    else:
        profiler_controller.remove(profiler)
    gesture_controller.set_game_mode(bool(profiler_controller.profilers))
    update_game_voice()


def update_game_voice():
    if voice_toggle is not None and voice_toggle.value and profiler_controller.profilers:
        game_voice_controller.start()
    else:
        game_voice_controller.stop()
