from unified_ui import App, tools
import flet as ft

import info
import main
import utils



# ---------- Dialog builders ----------

def profiler_config_dialog(app, profiler):
    gesture_entries = {}
    voice_entries = {}

    def config_row(*controls):
        return app.alignment("rspace_between", *controls, spacing = tools.adapt_width(app, 2))

    def build_rows():
        gestures = main.profilers[profiler].get_keys()
        voices = main.profilers[profiler].get_voice()
        rows = [config_row(*(tools.secondary_text(app, title, 16, bold = True, width = tools.adapt_width(app, w)) for title, w in (("Action", 20), ("Gesture", 25), ("Voice", 25))))]
        for action in main.profilers[profiler].actions():
            gesture_entries[action] = tools.entry(app, w = 25, font_size = 14, value = gestures.get(action, ""))
            voice_entries[action] = tools.entry(app, w = 25, font_size = 14, value = ", ".join(voices[action]))
            rows.append(config_row(tools.primary_text(app, action, 18, width = tools.adapt_width(app, 20)), gesture_entries[action], voice_entries[action]))
        return rows

    def save(e):
        main.save_profiler_config(profiler, {action: entry.value for action, entry in gesture_entries.items()}, {action: entry.value for action, entry in voice_entries.items()})
        app.page.pop_dialog()

    config_rows = build_rows()
    content = app.alignment("cstart", *config_rows, spacing = tools.adapt_height(app, 2), scroll = ft.ScrollMode.AUTO)
    actions = [tools.cancel_button(app, "Cancel", font_size = 14, on_click = lambda e: app.page.pop_dialog()), tools.ok_button(app, "Save", font_size = 14, on_click = save)]
    app.open_dialog(tools.dialog(app, title = profiler, font_size = 26, content = content, actions = actions, w = 80, h = 60, modal = True))



# ---------- Page builders ----------

def loading_ui(app):
    app.add_element(app.alignment("rcenter", tools.primary_text(app, "Your assistant is preparing!", 80), w = 100, spacing = tools.adapt_width(app, 4), expand = True))
    app.add_element(app.alignment("rcenter", tools.secondary_text(app, "Waiting for initialization...", 18), w = 100, spacing = tools.adapt_width(app, 4), expand = True))


def main_ui(app):
    def toggle_text(txt, font_size = 36):
        return tools.primary_text(app, txt, font_size)

    def profiler_row(name):
        row = None

        def on_change():
            main.toggle_game_profiler(name, row.controls[2].value)

        def open_config():
            profiler_config_dialog(app, name)

        row = app.alignment("rcenter", ft.IconButton(utils.icon("settings"), icon_color = app.theme.primary, bgcolor = app.theme.button, icon_size = tools.adapt_font(app, 18), on_click = open_config), app.alignment("rcenter", toggle_text(name, 28), w = 20), tools.switch(app, on_change = on_change), spacing = tools.adapt_width(app, 6))
        return row

    icon, msg = utils.welcome_message()
    app.add_element(app.alignment("rcenter", ft.Icon(icon, color = app.theme.primary, size = tools.adapt_width(app, 7)), tools.primary_text(app, msg, 48, bold = True), w = 100))

    main.voice_toggle = tools.switch(app, on_change = lambda: main.toggle_voice_helper(main.voice_toggle.value))
    main.gesture_toggle = tools.switch(app, on_change = lambda: main.toggle_gestures_controls(main.gesture_toggle.value))

    app.add_element(app.alignment("rspace_evenly",
                        app.alignment("rcenter", toggle_text("Voice Helper"), main.voice_toggle),
                        app.alignment("rcenter", toggle_text("Gestures Control"), main.gesture_toggle)))
    app.add_devider()
    app.add_element(app.alignment("rcenter", tools.primary_text(app, "Game Profilers", 36, bold = True, height = tools.adapt_height(app, 12))))

    profilers = [profiler_row(name) for name in main.profilers]
    app.add_element(app.alignment("cstart", *profilers, spacing = tools.adapt_height(app, 6)))



# ---------- Application ----------

def build():
    app = App()

    app.set_version(info.VERSION)
    app.set_orientation("portrait")

    app.allow_delete_saved()

    app.add_page("loading_page", loading_ui)
    app.add_page("main_page", main_ui)

    app.set_async_next(main.start)
    app.run(info.APP_NAME)
