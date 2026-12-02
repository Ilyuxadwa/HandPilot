# CLAUDE.md

Guidance for Claude Code when working on projects. Follow these conventions for every change.

## Folder Structure

```
<project-root>/
├── scripts/            # ALL Python source code lives here
│   ├── __init__.py     # Entry point – starts the application (see rules below)
│   ├── application.py  # Application/UI construction (optional, if the app has a UI)
│   ├── main.py         # Runtime context + main logic
│   ├── utils.py        # Config loading and shared helper functions
│   └── <feature>.py    # One module per feature/domain (controllers, parsers, detectors, ...)
├── assets/             # All app assets: sounds, models, user content (e.g. game profiles); may be written at runtime
├── config/             # App configuration/specification: icons, messages, phrases, mappings, tunables
│   └── *.json or *.txt
├── requirements.txt    # Python dependencies (pinned where it matters)
├── README.md
├── LICENSE
├── .gitignore
└── CLAUDE.md
```

Rules:
- **Code goes in `scripts/` only.** Do not put `.py` files in the project root.
- **Assets go in `assets/`**, grouped in subfolders by type: sounds, models, images, and content the app or
  user creates (e.g. game profiles, downloaded models). Code may read and write here. Do not hardcode large data inside code.
- **App configuration goes in `config/`** as files (prefer JSON): the app's own specification such as icons,
  emojis, messages, phrases, name-to-file mappings and tunable values. Not constants scattered across code.
- The app is run from the **project root**, so all paths are relative to root:
  `"config/icons.json"`, `"assets/sounds/ok.mp3"` (not `"../config/..."`).
- Modules inside `scripts/` import each other **by plain module name**
  (`import utils`, `from controllers import X`), not as a package-relative path,
  because `scripts/` is the working import root.

## Script Roles

### `scripts/__init__.py` — launcher only
- Its **only** job is to start the application.
- It imports one module and calls **one function**. Nothing else: no logic, no config, no classes.
- Canonical content:
  ```python
  import application

  application.build()
  ```
  (If the project has no separate `application.py`, call the single start function of `main.py` instead, e.g. `main.run()`.)

### `scripts/main.py` — context and main logic
- Holds the **application context**: shared state, singletons, controller instances, loggers, and module-level globals other code needs.
- Holds the **main logic**: event handlers/callbacks, wiring between components, the start/stop flow.
- Orchestrates; it does not implement low-level details. Delegate those to feature modules.
- Exposes the functions that the launcher (or UI layer) calls.

### `scripts/utils.py` — config and helpers
- Reads and loads **config files** from `config/` (once, at import or via a loader function).
- Contains small, stateless **helper functions** (lookups, formatting, file discovery, random picks, mapping names to values).
- Raises clear errors on missing keys (e.g. `KeyError(f"No icon mapped for '{name}'")`).
- Must not contain application flow or hold runtime state. That belongs in `main.py`.

### Feature modules (`scripts/<feature>.py`)
- One responsibility per file (e.g. `controllers.py`, `listener.py`).
- Classes/functions that implement a feature live here and are consumed by `main.py`.
- Feature modules may import `utils`, but must **not import `main`** (avoid circular dependencies).

### Dependency direction
```
__init__.py  ->  application.py / main.py  ->  feature modules  ->  utils.py
```
Lower layers never import upper layers.

## Conventions

- **Config over code:** new tunable values (names, mappings, messages, thresholds) go to `config/*.json` and are read via `utils.py`.
- **Assets:** add new resources under the proper `assets/<type>/` folder and reference them by relative path. Code may create or update files there (e.g. downloaded models, user content).
- **Naming:** files and functions `snake_case`, classes `PascalCase`, constants `UPPER_SNAKE_CASE`. Config keys are descriptive and kebab- or snake-case consistently within a file.
- **Encoding:** open text/JSON files with `encoding="utf-8"`.
- **Dependencies:** when adding a library, add it to `requirements.txt` in the same change.
- **Keep it small:** prefer extending an existing module over creating new ones, but create a new feature module when a file gets a second responsibility.
- **No unrequested extras:** don't add tests, docs, or refactors that were not asked for.

## Code Layout and Commenting Style

Code is organised with **category header comments** and fixed blank-line spacing. Follow this in every script.

### Category headers (module level)
- Group related functions/classes into categories, each introduced by a header comment in the form `# ---------- Category name ----------`.
- Use short, descriptive names in Title case (e.g. `Shared helpers`, `Dialog builders`, `UI builders`).
- Don't add per-function docstring blocks or comment every line. Header comments plus clear names are the norm. Add a short inline `#` comment only where the logic isn't obvious.

### Blank-line spacing
- **2 empty lines between functions** (and between top-level classes).
- **3 empty lines before a category header** (between categories). The header is followed by one empty line, then the first function.
- Inside a function, use single blank lines sparingly to separate logical steps.

### Inside classes
- The same category headers are used **inside a class body**, indented one level, directly after the class line (separated from it by one empty line).
- Within a category, group related fields together with a single empty line between groups.
- **2 empty lines between categories** inside a class (not 3).
- Short trailing `#` comments explain a field's meaning or how it changes.

## How to Run

```bash
pip install -r requirements.txt
python scripts/__init__.py      # run from the project root
```

## When Adding a New Feature

1. Create `scripts/<feature>.py` with the implementation.
2. Add any tunable data to `config/` and loader/helper code to `utils.py`.
3. Put new static resources in `assets/<type>/`.
4. Wire it up in `main.py` (instantiate, register callbacks).
5. Only touch `__init__.py` if the single start call itself must change.