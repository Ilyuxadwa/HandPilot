<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/handpilot/banner.svg" alt="HandPilot — control your PC and games with your voice and hands" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/about.svg" alt="About" width="100%">
</p>

HandPilot is a desktop assistant for Windows that lets you control your PC and games with your voice and hands. Say **"Hey, Handy"** and tell it what to do, or turn on gesture control and your webcam turns hand gestures into mouse moves, clicks and shortcuts. With game profiles, the same gestures and voice phrases become keyboard, mouse or gamepad input in your favourite games.

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/handpilot/hp_0.jpg" alt="HandPilot" width="48%">&nbsp;&nbsp;&nbsp;
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/handpilot/hp_1.jpg" alt="Meet Handy" width="48%">
  <br><br>
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/handpilot/hp_2.jpg" alt="Talk. Wave. Play." width="48%">&nbsp;&nbsp;&nbsp;
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/handpilot/hp_3.jpg" alt="Set up every game" width="48%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/features.svg" alt="Features" width="100%">
</p>

- **Wake word** — say "Hey, Handy" to start listening; works fully offline.
- **Voice commands** — open and close apps, search the web, control volume, media, brightness and the microphone, take screenshots, manage windows, files and folders, lock, sleep or shut down the PC.
- **Small talk** — Handy answers greetings, thanks and questions with voice replies.
- **Gesture control** — move the cursor, click and run shortcuts with hand gestures from your webcam.
- **Game profiles** — map gestures and voice phrases to keyboard, mouse or gamepad input with simple `.hpgame` files.
- **Combos and sequences** — chain actions with holds and delays into one gesture or phrase.
- **Per-game customisation** — rebind gestures and voice phrases right in the app; your changes are saved.
- **Unified look** — built with [UnifiedUI](https://github.com/Ilyuxadwa/UnifiedUI) and its themes.

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/installation.svg" alt="Installation" width="100%">
</p>

Requires **Windows**, **Python 3.14+**, a microphone and a webcam (for gestures).

```bash
git clone https://github.com/Ilyuxadwa/HandPilot.git
cd HandPilot
pip install -r requirements.txt
```

This also installs [UnifiedUI](https://github.com/Ilyuxadwa/UnifiedUI) 1.0.0 from GitHub. To install it on its own:

```bash
pip install https://github.com/Ilyuxadwa/UnifiedUI/releases/download/v1.0.0/unified_ui-1.0.0-py3-none-any.whl
```

Run it from the project root:

```bash
python __init__.py
```

The speech, wake word and gesture models are included in `assets/models/`. If the gesture model is missing, it is downloaded on the first start.

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/developers_guide.svg" alt="Developers Guide" width="100%">
</p>

### Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python __init__.py
```

Always run the app from the project root: all paths (`config/...`, `assets/...`) are relative to it.

### Repository layout

```
HandPilot/
├── __init__.py             # launcher, starts the app from scripts/
├── scripts/                # all Python code
│   ├── application.py      # UI pages and dialogs
│   ├── main.py             # app context, controllers and callbacks
│   ├── utils.py            # config loading and helpers
│   ├── info.py             # app name and version
│   ├── controllers.py      # wake word, voice, command and gesture controllers
│   ├── commands.py         # voice commands and the command registry
│   ├── listener.py         # speech recognition (Vosk)
│   ├── wake_word.py        # "Hey, Handy" detection (openWakeWord)
│   ├── gesture_detection.py# hand tracking and gestures (MediaPipe)
│   ├── gesture_commands.py # gesture actions on the desktop
│   ├── game_parser.py      # .hpgame file parser
│   └── game_profiler.py    # turns gestures and voice into game input
├── config/                 # phrases, commands, sounds, icons, gestures
├── assets/
│   ├── games/              # game profiles (.hpgame)
│   ├── models/             # speech, wake word and gesture models
│   └── sounds/             # Handy's voice replies and effects
└── pyproject.toml          # Flet build settings
```

Dependencies go one way: `__init__.py` → `application.py` / `main.py` → feature modules → `utils.py`. Feature modules never import `main`.

### Adding features

- **New voice command** — write a function `name(args)` in `commands.py` under the right category and add it to the `COMMANDS` registry. The registry key is the phrase the user says.
- **New phrase or reply** — add phrases to `config/phrases.json`, the sound file to `assets/sounds/`, its name to `config/sound_files.json` and the reply group to `config/sounds.json`.
- **New game** — add a `.hpgame` file to `assets/games/` (see [minecraft.hpgame](assets/games/minecraft.hpgame)). It is loaded automatically:
  - `[game]` — name and controls (`keyboard_mouse`, or `gamepad` for a virtual Xbox controller)
  - `[settings]` — mouse speed, tick rate, tap time
  - `[bindings]` — actions mapped to keys, mouse buttons, mouse axes or gamepad input
  - `[defaults]` — default gesture for each action
  - `[combos]` — chained actions with holds and waits
  - `[voice]` — voice phrases for actions
- **New gesture** — add detection in `gesture_detection.py`, the desktop action in `gesture_commands.py` and the gesture name to `config/game_gestures.json` so it shows up in the profile editor.
- **New feature module** — create `scripts/<feature>.py`, put tunable values in `config/` and load them through `utils.py`, then wire it up in `main.py`.

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/stay_with_us.svg" alt="Stay with us" width="100%">
</p>

<p align="center">
  <a href="https://discord.gg/AHPcRheFX9"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/discord.svg" alt="Join the Discord" height="56"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://ko-fi.com/IleafDevelopment"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/kofi.svg" alt="Support me on Ko-fi" height="56"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://github.com/Ilyuxadwa/HandPilot"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/github.svg" alt="Leave a star on GitHub" height="56"></a>
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/license.svg" alt="License" width="100%">
</p>

HandPilot is released under the [MIT License](LICENSE). © 2026 Ilyuxadwa
