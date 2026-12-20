import queue
import time
from typing import Callable, Optional

import numpy as np
import sounddevice as sd
from openwakeword.model import Model



SAMPLE_RATE = 16000
FRAME_SAMPLES = 1280
DETECTION_THRESHOLD = 0.5
COOLDOWN_SECONDS = 1.5
GRACE_SECONDS = 1.0
FLUSH_SECONDS = 2.0
NOISE_FLOOR_DBFS = -55

WAKEWORD_MODEL_PATHS = ["assets/models/wakeword/handy.onnx"]



# ---------- Listener ----------

class WakeWordListener:

    # ---------- Main ----------

    def __init__(
        self,
        on_detected: Callable[[str, float], None],
        logger=None,
        model_paths: Optional[list[str]] = WAKEWORD_MODEL_PATHS,
        threshold: float = DETECTION_THRESHOLD,
        cooldown: float = COOLDOWN_SECONDS,
    ):
        self.on_detected = on_detected
        self.logger = logger
        self.threshold = threshold
        self.cooldown = cooldown
        self.last_trigger_time = 0.0
        self.started_at = 0.0

        try:
            self.model = Model(wakeword_models=model_paths or [], inference_framework="onnx")
        except TypeError:
            try:
                self.model = Model(wakeword_model_paths=model_paths or [], inference_framework="onnx")
            except TypeError:
                self.model = Model(wakeword_model_paths=model_paths or [])

        self.audio_q: "queue.Queue[np.ndarray]" = queue.Queue()
        self.running = False
        self.rng = np.random.default_rng()


    # ---------- Control ----------

    def listen(self):
        self.running = True
        self.flush()
        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            blocksize=FRAME_SAMPLES,
            callback=self.audio_callback,
        ):
            self.started_at = time.time()
            while self.running:
                try:
                    chunk = self.audio_q.get(timeout=0.5)
                except queue.Empty:
                    continue
                predictions = self.model.predict(chunk)

                now = time.time()
                if now - self.started_at < GRACE_SECONDS:
                    continue
                if now - self.last_trigger_time < self.cooldown:
                    continue

                for name, score in predictions.items():
                    if score >= self.threshold:
                        self.last_trigger_time = now
                        self.on_detected(name, score)
                        break


    def stop(self):
        self.running = False


    # ---------- Audio ----------

    def audio_callback(self, indata, frames, time_info, status):
        if status and self.logger:
            self.logger.warn(f"Mic status: {status}")
        self.audio_q.put(self.to_pcm16(indata[:, 0]))


    def to_pcm16(self, samples):
        noise = self.rng.normal(0.0, 10 ** (NOISE_FLOOR_DBFS / 20), len(samples))
        return (np.clip(samples + noise, -1.0, 1.0) * 32767).astype(np.int16)


    def flush(self):
        self.model.reset()
        for i in range(int(FLUSH_SECONDS * SAMPLE_RATE / FRAME_SAMPLES)):
            self.model.predict(self.to_pcm16(np.zeros(FRAME_SAMPLES)))
        self.model.reset()

        while True:
            try:
                self.audio_q.get_nowait()
            except queue.Empty:
                break
