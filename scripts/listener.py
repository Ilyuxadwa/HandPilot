import json
import queue
import sounddevice as sd
from vosk import KaldiRecognizer, Model



SAMPLE_RATE = 16000
VOSK_MODEL_PATH = "assets/models/vosk/vosk-model-small-en-us-0.15"
COMMAND_RECORD_SECONDS = 4.0
GAME_BLOCK_SAMPLES = 1600       # 0.1 s of audio per recognizer step in hands-free game mode
UNKNOWN_WORD = "[unk]"



# ---------- Listener ----------

class CommandListener:

    # ---------- Main ----------

    def __init__(self, model_path=VOSK_MODEL_PATH):
        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, SAMPLE_RATE)


    # ---------- Listening ----------

    def record_clip(self, seconds=COMMAND_RECORD_SECONDS):
        audio = sd.rec(int(seconds * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype="int16")
        sd.wait()
        return audio.flatten()


    def transcribe(self, audio):
        self.recognizer.Reset()
        self.recognizer.AcceptWaveform(audio.tobytes())
        result = json.loads(self.recognizer.FinalResult())
        return result.get("text", "").strip()


    def listen_for_command(self):
        audio = self.record_clip()
        return self.transcribe(audio)



# ---------- Game listener ----------

class GameVoiceListener:

    # ---------- Main ----------

    def __init__(self, model, on_phrase):
        self.model = model
        self.on_phrase = on_phrase

        self.phrases: set[str] = set()
        self.prefixes: set[str] = set()     # every word-prefix of every phrase, "move" for "move forward"
        self.changed = False                # set when phrases change, the recognizer is rebuilt in the loop

        self.recognizer = None
        self.handled = 0                    # words of the current utterance already turned into phrases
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
            blocksize=GAME_BLOCK_SAMPLES,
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
        # a grammar limited to the game phrases makes short words like "up" or "jump" reliable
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

        # act on a partial result once it is stable, without waiting for the pause after speech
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
                    break                   # the phrase is still being spoken
                index += 1
                continue

            size = len(match.split())
            if not final and index + size == len(words) and any(p.startswith(match + " ") for p in self.phrases):
                break                       # "move" may still become "move forward"
            index += size
            self.on_phrase(match)
        self.handled = index
