import json
import queue
import sounddevice as sd
from vosk import KaldiRecognizer, Model



SAMPLE_RATE = 16000
VOSK_MODEL_PATH = "assets/models/vosk/vosk-model-en-us-0.22-lgraph"
COMMAND_SILENCE_SECONDS = 4.0
BLOCK_SAMPLES = 1600
UNKNOWN_WORD = "[unk]"



# ---------- Listener ----------

class CommandListener:

    # ---------- Main ----------

    def __init__(self, model_path=VOSK_MODEL_PATH):
        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, SAMPLE_RATE)


    # ---------- Listening ----------

    def listen_for_command(self, silence_timeout=COMMAND_SILENCE_SECONDS):
        audio_q: "queue.Queue[bytes]" = queue.Queue()
        self.recognizer.Reset()
        silent_seconds = 0.0

        with sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="int16",
            blocksize=BLOCK_SAMPLES,
            callback=lambda indata, frames, time_info, status: audio_q.put(bytes(indata)),
        ):
            while True:
                try:
                    data = audio_q.get(timeout=0.5)
                except queue.Empty:
                    continue

                if self.recognizer.AcceptWaveform(data):
                    text = json.loads(self.recognizer.Result()).get("text", "").strip()
                    if text:
                        return text
                elif json.loads(self.recognizer.PartialResult()).get("partial", ""):
                    silent_seconds = 0.0
                    continue

                silent_seconds += BLOCK_SAMPLES / SAMPLE_RATE
                if silence_timeout is not None and silent_seconds >= silence_timeout:
                    return ""



# ---------- Game listener ----------

class GameVoiceListener:

    # ---------- Main ----------

    def __init__(self, model, on_phrase):
        self.model = model
        self.on_phrase = on_phrase

        self.phrases: set[str] = set()
        self.prefixes: set[str] = set()
        self.changed = False

        self.recognizer = None
        self.handled = 0
        self.last_partial = ""

        self.audio_q: "queue.Queue[bytes]" = queue.Queue()
        self.running = False
        self.paused = False


    # ---------- Control ----------

    def set_phrases(self, phrases):
        phrases = {phrase for phrase in phrases if phrase}
        if phrases != self.phrases:
            self.prefixes = {" ".join(phrase.split()[:size]) for phrase in phrases for size in range(1, len(phrase.split()) + 1)}
            self.phrases = phrases
            self.changed = True


    def listen(self):
        self.running = True
        self.flush()
        with sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="int16",
            blocksize=BLOCK_SAMPLES,
            callback=self.audio_callback,
        ):
            while self.running:
                try:
                    data = self.audio_q.get(timeout=0.5)
                except queue.Empty:
                    continue
                if self.paused:
                    continue
                if self.changed:
                    self.build()
                if self.recognizer is not None:
                    self.feed(data)


    def stop(self):
        self.running = False


    def pause(self):
        self.paused = True


    def resume(self):
        self.flush()
        self.restart()
        self.paused = False


    # ---------- Audio ----------

    def audio_callback(self, indata, frames, time_info, status):
        self.audio_q.put(bytes(indata))


    def flush(self):
        while True:
            try:
                self.audio_q.get_nowait()
            except queue.Empty:
                break


    # ---------- Recognition ----------

    def build(self):
        self.changed = False
        grammar = json.dumps(sorted(self.phrases) + [UNKNOWN_WORD])
        self.recognizer = KaldiRecognizer(self.model, SAMPLE_RATE, grammar) if self.phrases else None
        self.restart()


    def restart(self):
        if self.recognizer is not None:
            self.recognizer.Reset()
        self.handled = 0
        self.last_partial = ""


    def feed(self, data):
        if self.recognizer.AcceptWaveform(data):
            words = json.loads(self.recognizer.Result()).get("text", "").split()
            self.emit(words, final=True)
            self.handled = 0
            self.last_partial = ""
            return

        partial = json.loads(self.recognizer.PartialResult()).get("partial", "")
        if partial and partial == self.last_partial:
            self.emit(partial.split(), final=False)
        self.last_partial = partial


    def emit(self, words, final):
        index = self.handled
        while index < len(words):
            rest = " ".join(words[index:])
            match = next((" ".join(words[index:end]) for end in range(len(words), index, -1)
                          if " ".join(words[index:end]) in self.phrases), None)

            if match is None:
                if not final and rest in self.prefixes:
                    break
                index += 1
                continue

            size = len(match.split())
            if not final and index + size == len(words) and any(p.startswith(match + " ") for p in self.phrases):
                break
            index += size
            self.on_phrase(match)
        self.handled = index
