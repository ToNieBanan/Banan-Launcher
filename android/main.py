# -*- coding: utf-8 -*-
"""Banan Launcher v1.0 na Androida (Kivy).

Ekran launchera + ekran przyciskow dotykowych.
Przycisk GRAJ otwiera Minecrafta (com.mojang.minecraftpe), jesli jest
zainstalowany. Przyciski dotykowe pokazuja sie w aplikacji; prawdziwa
nakladka nad Minecraftem wymaga uslugi Androida (SYSTEM_ALERT_WINDOW) -
uprawnienie jest w buildozer.spec, a ograniczenie opisuje README.
"""
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.utils import platform
from kivy.clock import Clock

DARK = (0.09, 0.09, 0.12, 1)
PANEL = (0.15, 0.15, 0.20, 1)
YELLOW = (1.0, 0.84, 0.15, 1)
GREEN = (0.25, 0.75, 0.30, 1)
WHITE = (1, 1, 1, 1)
GREY = (0.75, 0.75, 0.8, 1)

VERSIONS = ["1.21.11", "1.21.4", "1.21", "1.20.6", "1.20.1", "1.19.4",
            "Najnowsza (telefon)"]


def bg(widget, color):
    with widget.canvas.before:
        Color(*color)
        rect = Rectangle(pos=widget.pos, size=widget.size)
    widget.bind(pos=lambda w, v: setattr(rect, "pos", v),
                size=lambda w, v: setattr(rect, "size", v))
    return widget


def launch_minecraft():
    """Otworz Minecrafta na Androidzie. Zwraca (ok, komunikat)."""
    if platform != "android":
        return False, ("To jest podglad na komputerze. Na telefonie "
                       "przycisk GRAJ otworzy Minecrafta.")
    try:
        from jnius import autoclass
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        activity = PythonActivity.mActivity
        pm = activity.getPackageManager()
        intent = pm.getLaunchIntentForPackage("com.mojang.minecraftpe")
        if intent is None:
            return False, ("Nie znaleziono Minecrafta na telefonie. "
                           "Zainstaluj Minecrafta ze Sklepu Play "
                           "i sprobuj ponownie.")
        activity.startActivity(intent)
        return True, "Uruchamiam Minecrafta..."
    except Exception as e:  # noqa
        return False, "Nie udalo sie otworzyc Minecrafta: %s" % e


class LauncherScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=24, spacing=14)
        bg(root, DARK)
        root.add_widget(Label(text="Banan Launcher", font_size=38,
                              bold=True, color=YELLOW, size_hint_y=None,
                              height=60))
        root.add_widget(Label(text="v1.0 na telefon", font_size=18,
                              color=GREY, size_hint_y=None, height=30))
        root.add_widget(Label(text="Nick gracza:", color=WHITE,
                              size_hint_y=None, height=28,
                              halign="left"))
        self.nick = TextInput(text="ToNieBanan_", multiline=False,
                              font_size=20, size_hint_y=None, height=52,
                              background_color=PANEL,
                              foreground_color=WHITE)
        root.add_widget(self.nick)
        root.add_widget(Label(text="Wersja Minecrafta:", color=WHITE,
                              size_hint_y=None, height=28))
        self.version = Spinner(text=VERSIONS[0], values=VERSIONS,
                               font_size=20, size_hint_y=None, height=52,
                               background_color=PANEL, color=WHITE)
        root.add_widget(self.version)
        play = Button(text="GRAJ", font_size=32, bold=True,
                      background_color=GREEN, color=WHITE,
                      size_hint_y=None, height=84)
        play.bind(on_release=self.on_play)
        root.add_widget(play)
        touch = Button(text="Przyciski dotykowe", font_size=22,
                       background_color=YELLOW, color=(0, 0, 0, 1),
                       size_hint_y=None, height=64)
        touch.bind(on_release=lambda *_: setattr(
            self.manager, "current", "przyciski"))
        root.add_widget(touch)
        self.status = Label(text="", color=GREY, font_size=16)
        root.add_widget(self.status)
        self.add_widget(root)

    def on_play(self, *_):
        ok, msg = launch_minecraft()
        self.status.text = msg
        if ok:
            self.status.color = GREEN


class TouchButton(Button):
    def __init__(self, label, action, **kw):
        super().__init__(text=label, font_size=20, bold=True,
                         background_color=(0.2, 0.2, 0.28, 0.9),
                         color=WHITE, **kw)
        self.action = action

    def on_press(self):
        self.background_color = YELLOW
        self.color = (0, 0, 0, 1)
        scr = self.get_parent_window()
        app = App.get_running_app()
        if app and hasattr(app, "set_action"):
            app.set_action(self.action)

    def on_release(self):
        self.background_color = (0.2, 0.2, 0.28, 0.9)
        self.color = WHITE


class TouchScreen(Screen):
    """Przyciski jak sterowanie na telefonie: ruch, skok, atak itd."""
    def __init__(self, **kw):
        super().__init__(**kw)
        root = FloatLayout()
        bg(root, (0.12, 0.35, 0.55, 1))  # niebo jak w grze
        root.add_widget(Label(
            text="Przyciski dotykowe — tak beda wygladac przy grze",
            pos_hint={"center_x": 0.5, "top": 0.98},
            size_hint=(0.9, 0.08), color=WHITE, font_size=17, bold=True))
        self.action_label = Label(
            text="", pos_hint={"center_x": 0.5, "top": 0.90},
            size_hint=(0.9, 0.07), color=YELLOW, font_size=20, bold=True)
        root.add_widget(self.action_label)

        def btn(label, action, x, y, w=0.13, h=0.16):
            b = TouchButton(label, action,
                            size_hint=(w, h),
                            pos_hint={"x": x, "y": y})
            root.add_widget(b)
            return b

        # Ruch (lewa strona) — W A S D / strzalki
        btn("W", "Idzie do przodu (W)", 0.14, 0.34)
        btn("A", "Idzie w lewo (A)", 0.01, 0.16)
        btn("S", "Idzie do tylu (S)", 0.14, 0.16)
        btn("D", "Idzie w prawo (D)", 0.27, 0.16)
        # Akcje (prawa strona)
        btn("SKOK", "Skok (spacja)", 0.84, 0.16, w=0.15)
        btn("KUC", "Kucanie (Shift)", 0.84, 0.34, w=0.15)
        btn("ATAK", "Atak / kopanie (lewy klik)", 0.68, 0.16, w=0.15)
        btn("UZYJ", "Uzywanie / stawianie (prawy klik)", 0.68, 0.34,
            w=0.15)
        btn("EKWIP.", "Ekwipunek (E)", 0.68, 0.52, w=0.15)
        btn("PAUZA", "Pauza (Esc)", 0.84, 0.52, w=0.15)
        back = Button(text="Wroc do launchera", font_size=18,
                      background_color=YELLOW, color=(0, 0, 0, 1),
                      size_hint=(0.34, 0.09),
                      pos_hint={"center_x": 0.5, "y": 0.02})
        back.bind(on_release=lambda *_: setattr(
            self.manager, "current", "launcher"))
        root.add_widget(back)
        self.add_widget(root)


class BananLauncherApp(App):
    title = "Banan Launcher"

    def build(self):
        sm = ScreenManager()
        sm.add_widget(LauncherScreen(name="launcher"))
        self.touch = TouchScreen(name="przyciski")
        sm.add_widget(self.touch)
        return sm

    def set_action(self, text):
        self.touch.action_label.text = text


if __name__ == "__main__":
    BananLauncherApp().run()
