import os
import sys
import urllib.request
import zipfile

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

os.chdir(APP_DIR)
sys.path.insert(0, os.path.join(APP_DIR, "scripts"))

from listener import VOSK_MODEL_PATH



VOSK_MODELS_URL = "https://alphacephei.com/vosk/models"



# ---------- Download ----------

def show_progress(blocks, block_size, total):
    done = min(blocks * block_size, total)
    print(f"\r{done // 1048576} / {total // 1048576} MB", end="", flush=True)


def download_vosk_model():
    if os.path.isdir(VOSK_MODEL_PATH):
        print(f"Vosk model already exists: {VOSK_MODEL_PATH}")
        return

    name = os.path.basename(VOSK_MODEL_PATH)
    target_dir = os.path.dirname(VOSK_MODEL_PATH)
    archive = os.path.join(target_dir, f"{name}.zip")
    os.makedirs(target_dir, exist_ok=True)

    print(f"Downloading {name}...")
    try:
        urllib.request.urlretrieve(f"{VOSK_MODELS_URL}/{name}.zip", archive, show_progress)
        print()
        print("Extracting...")
        with zipfile.ZipFile(archive) as zip_file:
            zip_file.extractall(target_dir)
    finally:
        if os.path.exists(archive):
            os.remove(archive)

    print(f"Vosk model ready: {VOSK_MODEL_PATH}")



download_vosk_model()
