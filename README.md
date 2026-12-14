<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/handpilot/banner.svg" alt="HandPilot — control your PC and games with your voice and hands" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/about.svg" alt="About" width="100%"></a>
</p>

HandPilot is a desktop assistant for Windows that lets you control your PC and games with your voice and hands. Say **"Hey, Handy"** and tell it what to do, or turn on gesture control and your webcam turns hand gestures into mouse moves, clicks and shortcuts. With game profiles, the same gestures and voice phrases become keyboard, mouse or gamepad input in your favorite games.

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/handpilot/hp_1.jpg" alt="Meet Handy" width="32%"></a>&nbsp;
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/handpilot/hp_2.jpg" alt="Talk. Wave. Play." width="32%"></a>&nbsp;
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/handpilot/hp_3.jpg" alt="Set up every game" width="32%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/features.svg" alt="Features" width="100%"></a>
</p>

- **Wake word** — say "Hey, Handy" to start listening; works fully offline.
- **Voice commands** — open and close apps, search the web, control volume, media, brightness and the microphone, take screenshots, manage windows, files and folders, lock, sleep or shut down the PC.
- **Small talk** — Handy answers greetings, thanks and questions with voice replies.
- **Gesture control** — move the cursor, click and run shortcuts with hand gestures from your webcam.
- **Game profiles** — ready profiles for games like Minecraft, Counter-Strike 2, Skyrim, Rocket League and Euro Truck Simulator 2; map gestures and voice phrases to keyboard, mouse or gamepad input.
- **Combos and sequences** — chain actions with holds and delays into one gesture or phrase.
- **Per-game customization** — rebind gestures and voice phrases right in the app; your changes are saved.
- **Unified look** — built with [UnifiedUI](https://github.com/Ilyuxadwa/UnifiedUI) and its themes.

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/installation.svg" alt="Installation" width="100%"></a>
</p>

Requires **Windows**, a microphone, and a webcam for gestures.

1. Download `HandPilot <version>.exe` from the **Assets** of the **[latest release](https://github.com/Ilyuxadwa/HandPilot/releases/latest)**.
2. Put it in its own folder, for example `Documents\HandPilot`, and run it. The app is portable: no setup, it starts right away. Game profiles and screenshots are kept in that folder.
3. If Windows SmartScreen says it protected your PC, click **More info** → **Run anyway**. The app is not signed with a paid certificate, so Windows does not know it yet.
4. Allow access to the microphone and camera if Windows asks.

Say **"Hey, Handy"** to start. Your own game profiles (`.hpgame` files) go into `assets\games\` next to the `.exe`.

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/developers_guide.svg" alt="Developers Guide" width="100%"></a>
</p>

Want to add a voice command, a game profile or fix a bug? Contributions are welcome.

### Setup

Requires **Windows**, **Python 3.14+** and **Git**.

1. **Fork** this repository on GitHub (the **Fork** button at the top right).
2. Clone your fork and install the dependencies:

```bash
git clone https://github.com/<your-username>/HandPilot.git
cd HandPilot
pip install -r requirements.txt
```

This also installs [UnifiedUI](https://github.com/Ilyuxadwa/UnifiedUI) from its GitHub release. The speech and wake word models are in `assets/models/`; the gesture model is downloaded on the first start if it is missing.

3. Run the app:

```bash
python __init__.py
```

### Making a change

1. Create a branch for your change:

```bash
git checkout -b my-change
```

2. Make your changes and check them in the app.
3. Commit and push them to your fork:

```bash
git add .
git commit -m "Add a profile for Terraria"
git push origin my-change
```

4. On GitHub, open a **pull request** from your branch to `main` of [Ilyuxadwa/HandPilot](https://github.com/Ilyuxadwa/HandPilot). Describe what you changed and why, and how you tested it.

### Repository layout

```
HandPilot/
├── __init__.py              # launcher, starts the app from scripts/
├── scripts/                 # all Python code
│   ├── application.py       # UI pages and dialogs
│   ├── main.py              # app context, controllers and callbacks
│   ├── utils.py             # config loading and helpers
│   ├── info.py              # app name and version
│   ├── controllers.py       # wake word, voice, command and gesture controllers
│   ├── commands.py          # voice commands and the command registry
│   ├── listener.py          # speech recognition (Vosk)
│   ├── wake_word.py         # "Hey, Handy" detection (openWakeWord)
│   ├── gesture_detection.py # hand tracking and gestures (MediaPipe)
│   ├── gesture_commands.py  # gesture actions on the desktop
│   ├── game_parser.py       # .hpgame file parser
│   └── game_profiler.py     # turns gestures and voice into game input
├── config/                  # phrases, commands, sounds, icons, gestures
├── assets/
│   ├── games/               # game profiles (.hpgame)
│   ├── models/              # speech, wake word and gesture models
│   └── sounds/              # Handy's voice replies and effects
└── pyproject.toml           # project info and Flet build settings
```

All paths (`config/...`, `assets/...`) are relative to the project root; the launcher switches to it, so `python __init__.py` works from any folder. Dependencies go one way: `__init__.py` → `application.py` / `main.py` → feature modules → `utils.py`. Feature modules never import `main`.

### Adding features

- **New voice command** — write a function `name(args)` in `commands.py` under the right category and add it to the `COMMANDS` registry. The registry key is the phrase the user says.
- **New phrase or reply** — add phrases to `config/phrases.json`, the sound file to `assets/sounds/` (it is loaded automatically; its file name without extension is the sound's name) and the reply group to `config/sounds.json`.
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
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/stay_with_us.svg" alt="Stay with us" width="100%"></a>
</p>

<p align="center">
  <a href="https://discord.gg/AHPcRheFX9"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/discord.svg" alt="Join the Discord" height="56"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://ko-fi.com/IleafDevelopment"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/kofi.svg" alt="Support me on Ko-fi" height="56"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://github.com/Ilyuxadwa/HandPilot"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/github.svg" alt="Leave a star on GitHub" height="56"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/license.svg" alt="License" width="100%"></a>
</p>

HandPilot is released under the [MIT License](LICENSE). © 2026 Ilyuxadwa
