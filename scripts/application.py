from unified_ui import App, tools
import flet as ft

import info
import main
import utils



PAGE_W = 80                 # width of the cards on the main page, percent of the work area width
CONTENT_W = 72              # width of the rows inside those cards
SWITCH_H = 9                # height of the drawn switches, percent of the work area height
DIALOG_FONT = 18            # text, fields and buttons of the profiler dialog
CONFIG_COLUMNS = (("Action", 18), ("Gesture", 26), ("Voice", 26))      # profiler dialog column title -> width, percent of the work area width



# ---------- Shared helpers ----------

def page_column(app, *controls, **kwargs):
    return app.alignment("cstart", *controls, w = 100, spacing = tools.adapt_height(app, 3), **kwargs)


def section_title(app, text):
    return app.alignment("rstart", tools.heading(app, text, 28), w = PAGE_W)



# ---------- Dialog builders ----------

def profiler_config_dialog(app, profiler):
    gesture_entries = {}
    voice_entries = {}

    def config_row(*controls):
        return app.alignment("rstart", *controls, spacing = tools.adapt_width(app, 2))

    def build_rows():
        gestures = main.profilers[profiler].get_keys()
        voices = main.profilers[profiler].get_voice()
        rows = [config_row(*(tools.secondary_text(app, title.upper(), DIALOG_FONT * 0.75, bold = True, width = tools.adapt_width(app, w)) for title, w in CONFIG_COLUMNS))]
        for action in main.profilers[profiler].actions():
            gesture_entries[action] = tools.entry(app, w = CONFIG_COLUMNS[1][1], font_size = DIALOG_FONT, value = gestures.get(action, ""), hint_text = "No gesture")
            voice_entries[action] = tools.entry(app, w = CONFIG_COLUMNS[2][1], font_size = DIALOG_FONT, value = ", ".join(voices[action]), hint_text = "Phrases, comma separated")
            rows.append(config_row(tools.primary_text(app, action, DIALOG_FONT + 2, width = tools.adapt_width(app, CONFIG_COLUMNS[0][1])), gesture_entries[action], voice_entries[action]))
        return rows

    def save(e):
        error = main.save_profiler_config(app, profiler, {action: entry.value for action, entry in gesture_entries.items()}, {action: entry.value for action, entry in voice_entries.items()})
        if error:
            message.value = error
            message.update()
            return
        app.page.pop_dialog()

    gestures_help = tools.secondary_text(app, "Gestures: " + ", ".join(utils.game_gestures["gestures"]) + ". Add left_ or right_ to use one hand only.", DIALOG_FONT * 0.8)
    message = ft.Text("", color = app.theme.error_color, size = tools.adapt_font(app, DIALOG_FONT * 0.85), font_family = app.theme.font_family)
    content = ft.Column([gestures_help, *build_rows()], spacing = tools.adapt_px(app, 14), scroll = ft.ScrollMode.AUTO)
    actions = [message, tools.cancel_button(app, "Cancel", font_size = DIALOG_FONT, on_click = lambda e: app.page.pop_dialog()),
               tools.ok_button(app, "Save", font_size = DIALOG_FONT, icon = ft.Icons.SAVE_ROUNDED, on_click = save)]
    app.open_dialog(tools.dialog(app, title = profiler, font_size = 22, content = content, actions = actions, w = 74, h = 60, modal = True))



# ---------- Page builders ----------

def loading_ui(app):
    app.add_element(app.alignment("ccenter",
                        tools.progress_ring(app, 6),
                        tools.heading(app, "Your assistant is preparing!", 48),
                        tools.secondary_text(app, "Waiting for initialization...", 20),
                        w = 100, h = 85, spacing = tools.adapt_height(app, 3)))


def main_ui(app):
    def toggle(text, switch):
        return app.alignment("rcenter", tools.primary_text(app, text, 26), switch, spacing = tools.adapt_px(app, 20))

    def profiler_row(name):
        switch = tools.switch(app, h = SWITCH_H, on_change = lambda: main.toggle_game_profiler(name, switch.value))
        return app.alignment("rspace_between",
                    tools.primary_text(app, name, 24),
                    app.alignment("rend",
                        tools.icon_button(app, utils.icon("settings"), "main", lambda: profiler_config_dialog(app, name), h = 7, tooltip = "Configure"),
                        switch,
                        spacing = tools.adapt_px(app, 24)),
                    w = CONTENT_W)

    icon, msg = utils.welcome_message()

    main.voice_toggle = tools.switch(app, h = SWITCH_H, on_change = lambda: main.toggle_voice_helper(main.voice_toggle.value))
    main.gesture_toggle = tools.switch(app, h = SWITCH_H, on_change = lambda: main.toggle_gestures_controls(main.gesture_toggle.value))

    rows = [profiler_row(name) for name in main.profilers]
    if not rows:
        rows = [tools.secondary_text(app, "No game profilers found", 20)]
    profilers = ft.Column(rows, spacing = tools.adapt_height(app, 2.5), tight = True)

    app.add_element(page_column(app,
        app.alignment("rcenter", ft.Icon(icon, color = app.theme.primary, size = tools.adapt_height(app, 9)), tools.heading(app, msg, 40),
                      w = PAGE_W, spacing = tools.adapt_px(app, 20)),
        tools.card(app, app.alignment("rspace_evenly",
            toggle("Voice Helper", main.voice_toggle),
            toggle("Gestures Control", main.gesture_toggle),
            w = CONTENT_W), w = PAGE_W),
        section_title(app, "Game Profilers"),
        tools.card(app, profilers, w = PAGE_W),
        expand = True))



# ---------- Application ----------

def build():
    app = App()

    app.set_version(info.VERSION)
    app.set_theme("Graphite")
    app.set_logo("assets/icon.png")
    app.set_orientation("portrait")

    app.add_saved_keys("profilers_config")
    app.allow_delete_saved()

    app.add_page("loading_page", loading_ui)
    app.add_page("main_page", main_ui)

    app.set_async_next(main.start)
    app.run(info.APP_NAME)
