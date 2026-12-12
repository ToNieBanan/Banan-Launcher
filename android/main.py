# -*- coding: utf-8 -*-
"""Banan Launcher v1.0 na Androida (Kivy).

Prawdziwy Minecraft Java na telefonie uruchamia PojavLauncher
(pakiet net.kdt.pojavlaunch). Przycisk GRAJ otwiera PojavLauncher,
a jesli go nie ma - pokazuje ekran instalacji z instrukcja.
Ekran "Moj serwer" pomaga dodac bananearthsmp.minekeep.gg.
Przyciski dotykowe jak na komputerze sa wbudowane w PojavLauncher;
ekran przyciskow w tej aplikacji pokazuje, jak wygladaja i co robia.
"""
import webbrowser

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.graphics import Color, Rectangle, Triangle
from kivy.utils import platform
from kivy.core.clipboard import Clipboard

DARK = (0.09, 0.09, 0.12, 1)
PANEL = (0.15, 0.15, 0.20, 1)
YELLOW = (1.0, 0.84, 0.15, 1)
GREEN = (0.25, 0.75, 0.30, 1)
BLUE = (0.20, 0.45, 0.90, 1)
WHITE = (1, 1, 1, 1)
GREY = (0.75, 0.75, 0.8, 1)
BLACK = (0, 0, 0, 1)

POJAV_PACKAGE = "net.kdt.pojavlaunch"
POJAV_DOWNLOAD_URL = "https://github.com/PojavLauncherTeam/PojavLauncher/releases"
SERVER_ADDRESS = "bananearthsmp.minekeep.gg"

VERSIONS = ["1.21.11", "1.21.4", "1.21", "1.20.6", "1.20.1", "1.19.4"]


def bg(widget, color):
    with widget.canvas.before:
        Color(*color)
        rect = Rectangle(pos=widget.pos, size=widget.size)
    widget.bind(pos=lambda w, v: setattr(rect, "pos", v),
                size=lambda w, v: setattr(rect, "size", v))
    return widget


def open_url(url):
    """Otworz link w przegladarce / Sklepie. Zwraca (ok, komunikat)."""
    if platform == "android":
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            PythonActivity.mActivity.startActivity(intent)
            return True, "Otwieram strone pobierania..."
        except Exception as e:  # noqa
            return False, "Nie udalo sie otworzyc linku: %s" % e
    webbrowser.open(url)
    return True, "Otwieram strone pobierania PojavLauncher..."


def launch_pojav():
    """Otworz PojavLauncher. Zwraca (status, komunikat).

    status: "ok" uruchomiono, "brak" nie ma PojavLaunchera,
    "podglad" komputerowy podglad aplikacji.
    """
    if platform != "android":
        return "podglad", ("To jest podglad na komputerze. Na telefonie "
                           "przycisk GRAJ otworzy PojavLauncher "
                           "z prawdziwym Minecraftem Java.")
    try:
        from jnius import autoclass
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        activity = PythonActivity.mActivity
        pm = activity.getPackageManager()
        intent = pm.getLaunchIntentForPackage(POJAV_PACKAGE)
        if intent is None:
            return "brak", "Nie ma jeszcze PojavLaunchera na telefonie."
        activity.startActivity(intent)
        return "ok", "Uruchamiam PojavLauncher - prawdziwy Minecraft Java..."
    except Exception as e:  # noqa
        return "brak", "Nie udalo sie otworzyc PojavLaunchera: %s" % e


def big_button(text, color, text_color=WHITE, height=64, font=22):
    return Button(text=text, font_size=font, bold=True,
                  background_color=color, color=text_color,
                  size_hint_y=None, height=height)


def back_button(screen, target="launcher"):
    btn = big_button("Wroc", YELLOW, BLACK, height=56, font=20)
    btn.bind(on_release=lambda *_: setattr(screen.manager, "current", target))
    return btn


class LauncherScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=24, spacing=12)
        bg(root, DARK)
        root.add_widget(Label(text="Banan Launcher", font_size=38,
                              bold=True, color=YELLOW, size_hint_y=None,
                              height=56))
        root.add_widget(Label(
            text="v1.0 na telefon - prawdziwy Minecraft Java",
            font_size=18, color=GREY, size_hint_y=None, height=30))
        root.add_widget(Label(text="Nick gracza:", color=WHITE,
                              size_hint_y=None, height=26, halign="left"))
        self.nick = TextInput(text="ToNieBanan_", multiline=False,
                              font_size=20, size_hint_y=None, height=50,
                              background_color=PANEL,
                              foreground_color=WHITE)
        root.add_widget(self.nick)
        root.add_widget(Label(text="Wersja Minecrafta Java:", color=WHITE,
                              size_hint_y=None, height=26))
        self.version = Spinner(text=VERSIONS[0], values=VERSIONS,
                               font_size=20, size_hint_y=None, height=50,
                               background_color=PANEL, color=WHITE)
        root.add_widget(self.version)
        play = big_button("GRAJ", GREEN, WHITE, height=84, font=32)
        play.bind(on_release=self.on_play)
        root.add_widget(play)
        row = BoxLayout(orientation="horizontal", spacing=12,
                        size_hint_y=None, height=64)
        server = big_button("Moj serwer", BLUE, WHITE)
        server.bind(on_release=lambda *_: setattr(
            self.manager, "current", "serwer"))
        row.add_widget(server)
        touch = big_button("Przyciski dotykowe", YELLOW, BLACK)
        touch.bind(on_release=lambda *_: setattr(
            self.manager, "current", "przyciski"))
        row.add_widget(touch)
        root.add_widget(row)
        self.status = Label(text="", color=GREY, font_size=16,
                            halign="center", valign="middle")
        self.status.bind(size=lambda w, v: setattr(w, "text_size", v))
        root.add_widget(self.status)
        self.add_widget(root)

    def on_play(self, *_):
        status, msg = launch_pojav()
        self.status.text = msg
        self.status.color = GREEN if status == "ok" else GREY
        if status == "brak":
            # Nie ma PojavLaunchera - pokaz ekran instalacji.
            self.manager.current = "instalacja"


class InstallScreen(Screen):
    """Instrukcja instalacji PojavLaunchera krok po kroku."""
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=24, spacing=12)
        bg(root, DARK)
        root.add_widget(Label(
            text="Zainstaluj PojavLauncher", font_size=30, bold=True,
            color=YELLOW, size_hint_y=None, height=48))
        steps = Label(
            text=(
                "PojavLauncher uruchamia prawdziwy Minecraft Java "
                "na telefonie.\n\n"
                "1. Pobierz i zainstaluj PojavLauncher (przycisk nizej).\n"
                "2. Otworz PojavLauncher i zaloguj sie kontem Microsoft, "
                "na ktorym masz Minecraft Java.\n"
                "3. Wybierz wersje gry i kliknij Play.\n"
                "4. W grze wejdz w Multiplayer -> Add Server i wpisz:\n"
                "    %s\n"
                "5. Graj na swoim serwerze z telefonu!" % SERVER_ADDRESS),
            color=WHITE, font_size=18, halign="left", valign="top")
        steps.bind(size=lambda w, v: setattr(w, "text_size", v))
        root.add_widget(steps)
        download = big_button("Pobierz PojavLauncher", GREEN, WHITE,
                              height=72, font=24)
        download.bind(on_release=self.on_download)
        root.add_widget(download)
        self.status = Label(text="", color=GREY, font_size=15,
                            size_hint_y=None, height=40, halign="center")
        self.status.bind(size=lambda w, v: setattr(w, "text_size", v))
        root.add_widget(self.status)
        root.add_widget(back_button(self))
        self.add_widget(root)

    def on_download(self, *_):
        ok, msg = open_url(POJAV_DOWNLOAD_URL)
        self.status.text = msg
        self.status.color = GREEN if ok else GREY


class ServerScreen(Screen):
    """Ekran 'Moj serwer' z adresem i instrukcja dodania."""
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=24, spacing=12)
        bg(root, DARK)
        root.add_widget(Label(text="Moj serwer", font_size=32, bold=True,
                              color=YELLOW, size_hint_y=None, height=52))
        root.add_widget(Label(text="Adres serwera BananEarthSMP:",
                              color=GREY, font_size=18,
                              size_hint_y=None, height=32))
        address = Label(text=SERVER_ADDRESS, font_size=30, bold=True,
                        color=WHITE, size_hint_y=None, height=56)
        bg(address, PANEL)
        root.add_widget(address)
        copy_btn = big_button("Kopiuj adres", BLUE, WHITE, height=64)
        copy_btn.bind(on_release=self.on_copy)
        root.add_widget(copy_btn)
        how = Label(
            text=(
                "Jak wejsc na serwer z telefonu:\n"
                "1. Kliknij GRAJ - otworzy sie PojavLauncher.\n"
                "2. Zaloguj konto Microsoft z Minecraft Java i uruchom gre.\n"
                "3. W Minecraft wybierz Multiplayer -> Add Server.\n"
                "4. Wpisz adres serwera (mozesz go wkleic po skopiowaniu) "
                "i kliknij Done.\n"
                "5. Wybierz serwer z listy i graj!"),
            color=WHITE, font_size=18, halign="left", valign="top")
        how.bind(size=lambda w, v: setattr(w, "text_size", v))
        root.add_widget(how)
        self.status = Label(text="", color=GREEN, font_size=16,
                            size_hint_y=None, height=36, halign="center")
        root.add_widget(self.status)
        root.add_widget(back_button(self))
        self.add_widget(root)

    def on_copy(self, *_):
        Clipboard.copy(SERVER_ADDRESS)
        self.status.text = "Skopiowano: %s" % SERVER_ADDRESS


class TouchButton(Button):
    def __init__(self, label, action, arrow=None, **kw):
        kw.setdefault("font_size", 20)
        self.arrow = arrow
        super().__init__(text=label, bold=True, halign="center", valign="bottom",
                         background_color=(0.2, 0.2, 0.28, 0.9),
                         color=WHITE, **kw)
        self.action = action
        if arrow:
            self.bind(pos=self._draw_arrow, size=self._draw_arrow)
            self._draw_arrow()

    def _draw_arrow(self, *_):
        # Duza strzalka rysowana na przycisku (czcionka nie ma strzalek).
        self.canvas.after.clear()
        x, y = self.pos
        w, h = self.size
        cx, cy = x + w / 2, y + h * 0.68
        a, b = w * 0.22, h * 0.20
        pts = {
            "up": [cx, cy + b, cx - a, cy - b, cx + a, cy - b],
            "down": [cx, cy - b, cx - a, cy + b, cx + a, cy + b],
            "left": [cx - a, cy, cx + a, cy + b, cx + a, cy - b],
            "right": [cx + a, cy, cx - a, cy + b, cx - a, cy - b],
        }[self.arrow]
        with self.canvas.after:
            Color(1, 1, 1, 1)
            Triangle(points=pts)

    def on_press(self):
        self.background_color = YELLOW
        self.color = BLACK
        app = App.get_running_app()
        if app and hasattr(app, "set_action"):
            app.set_action(self.action)

    def on_release(self):
        self.background_color = (0.2, 0.2, 0.28, 0.9)
        self.color = WHITE


class TouchScreen(Screen):
    """Przyciski jak na komputerze: W/A/S/D, spacja, shift, mysz, E, Esc."""
    def __init__(self, **kw):
        super().__init__(**kw)
        root = FloatLayout()
        bg(root, (0.12, 0.35, 0.55, 1))  # niebo jak w grze
        root.add_widget(Label(
            text="Przyciski jak na komputerze",
            pos_hint={"center_x": 0.5, "top": 0.99},
            size_hint=(0.9, 0.07), color=WHITE, font_size=20, bold=True))
        root.add_widget(Label(
            text=("Takie przyciski sa wbudowane w PojavLauncher - "
                  "w grze mozesz je przesuwac i ustawic po swojemu "
                  "(Settings -> Controls)."),
            pos_hint={"center_x": 0.5, "top": 0.93},
            size_hint=(0.94, 0.08), color=WHITE, font_size=15,
            halign="center", valign="middle"))
        self.action_label = Label(
            text="", pos_hint={"center_x": 0.34, "center_y": 0.60},
            size_hint=(0.62, 0.07), color=YELLOW, font_size=19, bold=True)
        root.add_widget(self.action_label)

        def btn(label, action, x, y, w=0.13, h=0.16, font=20, arrow=None):
            b = TouchButton(label, action, arrow=arrow, size_hint=(w, h),
                            font_size=font,
                            pos_hint={"x": x, "y": y})
            root.add_widget(b)
            return b

        # Ruch (lewa strona) - strzalki na telefonie, ktore dzialaja
        # jak klawisze W A S D na komputerze
        btn("\nW", "Strzalka w gore = klawisz W - idzie do przodu",
            0.14, 0.34, font=26, arrow="up")
        btn("\nA", "Strzalka w lewo = klawisz A - idzie w lewo",
            0.01, 0.16, font=26, arrow="left")
        btn("\nS", "Strzalka w dol = klawisz S - idzie do tylu",
            0.14, 0.16, font=26, arrow="down")
        btn("\nD", "Strzalka w prawo = klawisz D - idzie w prawo",
            0.27, 0.16, font=26, arrow="right")
        # Akcje (prawa strona) - jak spacja, shift, mysz, E, Esc
        btn("SKOK", "Skok (spacja)", 0.84, 0.16, w=0.15)
        btn("KUC", "Kucanie (Shift)", 0.84, 0.34, w=0.15)
        btn("ATAK", "Atak / kopanie (lewy przycisk myszy)", 0.68, 0.16,
            w=0.15)
        btn("UZYJ", "Uzywanie / stawianie (prawy przycisk myszy)",
            0.68, 0.34, w=0.15)
        btn("EQ", "Ekwipunek EQ (klawisz E)", 0.68, 0.52, w=0.15)
        btn("PAUZA", "Pauza (Esc)", 0.84, 0.52, w=0.15)
        # Gorny rzad - jak klawisze na komputerze: czat, komenda, Q, F,
        # sprint i perspektywa
        btn("CZAT\nT", "Pisanie na czacie (klawisz T)", 0.02, 0.68,
            w=0.11, h=0.14, font=17)
        btn("KOMENDA\n/", "Komenda (klawisz /)", 0.14, 0.68,
            w=0.13, h=0.14, font=17)
        btn("WYRZUC\nQ", "Wyrzucanie przedmiotu (klawisz Q)", 0.28, 0.68,
            w=0.13, h=0.14, font=17)
        btn("REKA\nF", "Zmiana reki (klawisz F)", 0.42, 0.68,
            w=0.11, h=0.14, font=17)
        btn("SPRINT\nCtrl", "Sprint - szybkie bieganie (Ctrl)", 0.54, 0.68,
            w=0.13, h=0.14, font=17)
        btn("WIDOK\nF5", "Perspektywa - zmiana widoku (F5)", 0.68, 0.68,
            w=0.13, h=0.14, font=17)
        btn("MAPA", "Mapa / kompas - otworz EQ i wez mape do reki",
            0.82, 0.68, w=0.16, h=0.14, font=17)
        back = Button(text="Wroc do launchera", font_size=18,
                      background_color=YELLOW, color=BLACK,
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
        sm.add_widget(InstallScreen(name="instalacja"))
        sm.add_widget(ServerScreen(name="serwer"))
        self.touch = TouchScreen(name="przyciski")
        sm.add_widget(self.touch)
        return sm

    def set_action(self, text):
        self.touch.action_label.text = text


if __name__ == "__main__":
    BananLauncherApp().run()
