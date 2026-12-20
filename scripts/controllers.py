from rapidfuzz import fuzz
import threading
import re

from gesture_detection import GestureDetector
from wake_word import WakeWordListener
from listener import CommandListener, GameVoiceListener, COMMAND_SILENCE_SECONDS
import gesture_commands
import commands
import utils



CONTROL_CODES = {
    "enable_gestures": 2,
    "disable_gestures": -2,
    "disable_voice": -3,
}



# ---------- Voice controllers ----------

class WakeWordController:

    # ---------- Main ----------

    def __init__(self, logger, callback):
        self.logger = logger
        self.callback = callback
        self.listener = WakeWordListener(on_detected=self.handle_detected, logger=logger)
        self.thread: threading.Thread | None = None


    # ---------- Control ----------

    def start(self):
        if self.thread and self.thread.is_alive():
            if self.listener.running:
                return
            if self.thread is not threading.current_thread():
                self.thread.join(timeout=1.0)
        self.listener.running = True
        self.thread = threading.Thread(target=self.listener.listen, daemon=True)
        self.thread.start()


    def stop(self):
        self.listener.stop()


    # ---------- Events ----------

    def handle_detected(self, name: str, score: float):
        if self.logger:
            self.logger.info(f"Wake word '{name}' detected ({score:.2f})")
        self.callback(name, score)


class VoiceCommandController:

    # ---------- Main ----------

    def __init__(self, logger, function):
        self.logger = logger
        self.function = function
        self.listener = CommandListener()


    # ---------- Control ----------

    def start(self, gaming=False):
        threading.Thread(target=self.listen, args=(gaming,), daemon=True).start()


    def listen(self, gaming):
        text = self.listener.listen_for_command(None if gaming else COMMAND_SILENCE_SECONDS)
        if text:
            self.function(text.split())
        else:
            self.logger.info("Nothing heard...")
            self.function(-1)



class GameVoiceController:

    # ---------- Main ----------

    def __init__(self, logger, model, game_controller):
        self.logger = logger
        self.game_controller = game_controller
        self.stop_phrases = set(utils.phrases["game"]["stop"])
        self.listener = GameVoiceListener(model, self.handle_phrase)
        self.thread: threading.Thread | None = None


    # ---------- Control ----------

    def start(self):
        self.refresh()
        if self.thread and self.thread.is_alive():
            if self.listener.running:
                return
            self.thread.join(timeout=1.0)
        self.listener.running = True
        self.thread = threading.Thread(target=self.listener.listen, daemon=True)
        self.thread.start()
        if self.logger:
            self.logger.info("Hands-free game voice started")


    def stop(self):
        if self.listener.running and self.logger:
            self.logger.info("Hands-free game voice stopped")
        self.listener.stop()


    def pause(self):
        self.listener.pause()


    def resume(self):
        self.listener.resume()


    def refresh(self):
        self.listener.set_phrases(self.game_controller.voice_phrases() | self.stop_phrases)


    # ---------- Events ----------

    def handle_phrase(self, phrase):
        if phrase in self.game_controller.voice_phrases():
            if self.logger:
                self.logger.info(f"Hands-free game voice: '{phrase}', keys sent to '{utils.foreground_window()}'")
            self.game_controller.voice(phrase)
        elif phrase in self.stop_phrases:
            if self.logger:
                self.logger.info(f"Hands-free game voice: '{phrase}', releasing all keys")
            self.game_controller.release_all()


# ---------- Command controller ----------

class CommandController:

    # ---------- Main ----------

    def __init__(self, logger, game_controller=None):
        self.logger = logger
        self.commands = commands.COMMANDS
        self.game_controller = game_controller
        self.match_threshold = utils.phrases["match_threshold"]

        self.phrase_to_intent = {
            phrase: intent
            for intent, phrase_list in utils.phrases["special"].items()
            for phrase in phrase_list
        }
        self.phrase_to_control = {
            phrase: CONTROL_CODES[name]
            for name, phrase_list in utils.phrases["control"].items()
            for phrase in phrase_list
        }


    # ---------- Matching ----------

    def command_names(self):
        return list(self.commands.keys())


    def game_voice_phrases(self):
        if self.game_controller:
            return self.game_controller.voice_phrases()
        return set()


    def best_match(self, parts, candidates):
        best_key, best_score, words_consumed = None, 0, 0
        for key in candidates:
            word_count = len(key.split())
            if word_count > len(parts):
                continue
            candidate = " ".join(parts[:word_count])
            score = fuzz.WRatio(candidate, key)
            if score > best_score:
                best_key, best_score, words_consumed = key, score, word_count
        return best_key, best_score, words_consumed


    def parse_duration(self, parts):
        if not parts:
            return None
        joined = " ".join(parts)
        match = re.match(r"^(\d+)\s*(s|sec|secs|second|seconds)?$", joined)
        if match:
            return f"{match.group(1)}s"
        number = commands.parse_number(parts)
        if number is not None:
            return f"{number}s"
        return None


    # ---------- Execution ----------

    def execute(self, parts):
        if not parts:
            return -1

        control_key, control_score, _ = self.best_match(parts, self.phrase_to_control)
        phrase_key, phrase_score, _ = self.best_match(parts, self.phrase_to_intent)
        cmd_name, cmd_score, cmd_len = self.best_match(parts, self.commands)
        action_phrase, action_score, action_len = self.best_match(parts, self.game_voice_phrases())

        if (control_score >= self.match_threshold and control_score >= phrase_score
                and control_score >= action_score and control_score >= cmd_score):
            return self.phrase_to_control[control_key]

        if phrase_score >= self.match_threshold and phrase_score >= cmd_score and phrase_score >= action_score:
            intent = self.phrase_to_intent[phrase_key]
            if self.logger:
                self.logger.info(f"Matched phrase '{phrase_key}' -> {intent} (score={phrase_score:.0f})")
            return intent

        if action_phrase and action_score >= self.match_threshold and action_score >= cmd_score:
            duration = self.parse_duration(parts[action_len:])
            if self.logger:
                self.logger.info(f"Game voice command: '{action_phrase}' duration={duration} (score={action_score:.0f}), keys sent to '{utils.foreground_window()}'")
            self.game_controller.voice(action_phrase, duration)
            return 1

        if not cmd_name or cmd_score < self.match_threshold:
            if self.logger:
                self.logger.info(f"No confident match for '{' '.join(parts)}'")
            return 0

        args = parts[cmd_len:]
        if self.logger:
            self.logger.info(f"Executing: {cmd_name} (score={cmd_score:.0f}) args={args}")
        try:
            self.commands[cmd_name](args)
        except Exception as e:
            if self.logger:
                self.logger.error(f"Command '{cmd_name}' failed: {e}")
            return -1
        return 1



# ---------- Gesture controllers ----------

class GestureController:

    # ---------- Main ----------

    def __init__(self, logger, gesture_command_controller, game_callback=None, show_preview=False):
        self.logger = logger
        self.gesture_command_controller = gesture_command_controller
        self.game_callback = game_callback
        self.show_preview = show_preview

        self.game_mode = False
        self.running = False
        self.thread = None
        self.detector = None


    # ---------- Control ----------

    def set_game_mode(self, enabled):
        self.game_mode = enabled
        self.gesture_command_controller.set_mode("gaming" if enabled else "standard")


    def start(self):
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()


    def stop(self):
        self.running = False

        if self.thread:
            self.thread.join(timeout=2)

        if self.detector:
            self.detector.close()
            self.detector = None


    # ---------- Loop ----------

    def run(self):
        self.detector = GestureDetector(logger=self.logger)

        if not self.detector.open_camera():
            if self.logger:
                self.logger.error("GestureController could not open webcam")
            self.running = False
            return

        if self.logger:
            self.logger.info("GestureController started")

        while self.running:
            frame = self.detector.read_frame()

            if frame is None:
                continue

            events = self.detector.process_frame(frame)

            if self.game_mode:
                self.game_callback(self.detector.active_gestures)
            else:
                if self.detector.cursor_positions:
                    self.gesture_command_controller.handle_move(self.detector.cursor_positions)

                for hand, gesture in events:
                    if self.logger:
                        self.logger.info(f"Gesture recognized: {hand} {gesture}")
                    self.gesture_command_controller.handle_gesture(hand, gesture)

            if self.show_preview:
                active_region = self.gesture_command_controller.get_active_region()
                if not self.detector.render_preview(frame, active_region, self.game_mode):
                    self.running = False
            else:
                self.detector.close_preview()

        if self.game_mode and self.game_callback:
            self.game_callback({})

        if self.logger:
            self.logger.info("GestureController stopped")

        self.detector.close()
        self.detector = None


class GestureCommandController:

    # ---------- Main ----------

    MODES = {
        "standard": gesture_commands.STANDARD_GESTURE_COMMANDS,
        "gaming": gesture_commands.GAMING_GESTURE_COMMANDS,
    }


    def __init__(self, logger):
        self.logger = logger
        self.mode = "standard"


    # ---------- Control ----------

    def set_mode(self, mode):
        if mode not in self.MODES:
            if self.logger:
                self.logger.error(f"Unknown gesture mode: {mode}")
            return

        self.mode = mode
        gesture_commands.reset_mouse_smoothing()

        if self.logger:
            self.logger.info(f"Gesture control mode set to: {mode}")


    # ---------- Handling ----------

    def handle_gesture(self, hand, gesture_name):
        mode_commands = self.MODES[self.mode]
        action = mode_commands.get(f"{hand}_{gesture_name}") or mode_commands.get(gesture_name)

        if not action:
            if self.logger:
                self.logger.info(f"No action bound to gesture '{hand}_{gesture_name}' in mode '{self.mode}'")
            return

        if self.logger:
            self.logger.info(f"Executing gesture action: {hand}_{gesture_name} (mode={self.mode})")
        try:
            action()
        except Exception as e:
            if self.logger:
                self.logger.error(f"Gesture action '{hand}_{gesture_name}' failed: {e}")


    def handle_move(self, positions):
        if self.mode != "standard":
            return

        for hand in gesture_commands.CURSOR_HAND_PRIORITY:
            if hand in positions:
                x, y = positions[hand]
                gesture_commands.move_mouse(x, y)
                return


    def get_active_region(self):
        return (
            gesture_commands.ACTIVE_REGION_X_MIN,
            gesture_commands.ACTIVE_REGION_X_MAX,
            gesture_commands.ACTIVE_REGION_Y_MIN,
            gesture_commands.ACTIVE_REGION_Y_MAX,
        )



# ---------- Game controllers ----------

class GameProfilerController:

    # ---------- Main ----------

    def __init__(self):
        self.profilers = []
        self.triggered = {}


    # ---------- Profilers ----------

    def add(self, profiler):
        if profiler not in self.profilers:
            profiler.start()
            self.profilers.append(profiler)


    def remove(self, profiler):
        if profiler in self.profilers:
            profiler.stop()
            self.profilers.remove(profiler)
            self.triggered.pop(profiler, None)


    # ---------- Actions ----------

    def action(self, name, argument=None, duration=None):
        for profiler in self.profilers:
            profiler.action(name, argument, duration)


    def voice_phrases(self):
        return {phrase for profiler in self.profilers for phrases in profiler.get_voice().values() for phrase in phrases}


    def voice(self, phrase, duration=None):
        for profiler in self.profilers:
            action = profiler.voice_action(phrase)
            if action:
                profiler.action(action, None, duration)


    def triggered_keys(self, profiler, active):
        gestures = set()
        for hand, names in active.items():
            for name in names:
                gestures.add(f"{hand}_{name}")
                gestures.add(name)
                if name.startswith("swipe_"):
                    gestures.add(f"{hand}_swipe")
                    gestures.add("swipe")
        return {key for key, assigned in profiler.get_keys().items() if assigned.lower() in gestures}


    def update(self, active):
        for profiler in list(self.profilers):
            wanted = self.triggered_keys(profiler, active)
            previous = self.triggered.get(profiler, set())
            for key in wanted - previous:
                name, _, argument = key.partition(".")
                profiler.action(name, argument or None)
            for key in previous - wanted:
                name, _, argument = key.partition(".")
                profiler.end(name, argument or None)
            self.triggered[profiler] = wanted


    def release(self, name, argument=None):
        for profiler in self.profilers:
            profiler.release(name, argument)


    def release_all(self):
        for profiler in self.profilers:
            profiler.release_all()
