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
                  background_normal="", background_down="",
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
        root.add_widget(Label(text="Rodzaj konta:", color=WHITE,
                              size_hint_y=None, height=26, halign="left"))
        self.account_type = "premium"
        acct_row = BoxLayout(orientation="horizontal", spacing=12,
                             size_hint_y=None, height=54)
        self.btn_premium = big_button("Premium (Microsoft)", GREEN, WHITE,
                                      height=54, font=18)
        self.btn_premium.bind(on_release=lambda *_: self.set_account(
            "premium"))
        acct_row.add_widget(self.btn_premium)
        self.btn_nonpremium = big_button("Non-premium (sam nick)", PANEL,
                                         WHITE, height=54, font=18)
        self.btn_nonpremium.bind(on_release=lambda *_: self.set_account(
            "nonpremium"))
        acct_row.add_widget(self.btn_nonpremium)
        root.add_widget(acct_row)
        self.account_info = Label(
            text=("Konto Premium: zalogujesz sie kontem Microsoft "
                  "z Minecraft Java. Dziala na wszystkich serwerach."),
            color=GREY, font_size=15, size_hint_y=None, height=44,
            halign="center", valign="middle")
        self.account_info.bind(
            size=lambda w, v: setattr(w, "text_size", v))
        root.add_widget(self.account_info)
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

    def set_account(self, kind):
        self.account_type = kind
        if kind == "premium":
            self.btn_premium.background_color = GREEN
            self.btn_nonpremium.background_color = PANEL
            self.account_info.text = (
                "Konto Premium: zalogujesz sie kontem Microsoft "
                "z Minecraft Java. Dziala na wszystkich serwerach.")
        else:
            self.btn_premium.background_color = PANEL
            self.btn_nonpremium.background_color = BLUE
            self.account_info.text = (
                "Konto Non-premium (offline): grasz samym nickiem, "
                "bez logowania. Dziala TYLKO na serwerach offline "
                "(online-mode=false). Na serwerach premium trzeba "
                "konto Microsoft z Minecraft Java.")

    def on_play(self, *_):
        status, msg = launch_pojav()
        if self.account_type == "nonpremium" and status == "ok":
            msg = ("Uruchamiam PojavLauncher. W PojavLauncher dodaj "
                   "konto offline (sam nick: %s). Pamietaj: dziala "
                   "tylko na serwerach offline (online-mode=false)."
                   % (self.nick.text.strip() or "Gracz"))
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
        kw.setdefault("font_size", 14)
        self.arrow = arrow
        # Male, polprzezroczyste przyciski - nie zaslaniaja ekranu gry.
        super().__init__(text=label, bold=True, halign="center", valign="bottom",
                         background_normal="", background_down="",
                         background_color=(0.15, 0.15, 0.22, 0.45),
                         color=(1, 1, 1, 0.9), **kw)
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
            Color(1, 1, 1, 0.85)
            Triangle(points=pts)

    def on_press(self):
        self.background_color = (1.0, 0.84, 0.15, 0.85)
        self.color = BLACK
        app = App.get_running_app()
        if app and hasattr(app, "set_action"):
            app.set_action(self.action)

    def on_release(self):
        self.background_color = (0.15, 0.15, 0.22, 0.45)
        self.color = (1, 1, 1, 0.9)


class TouchScreen(Screen):
    """Male polprzezroczyste przyciski przy krawedziach ekranu.

    Strzalki w lewym dolnym rogu, akcje w prawym dolnym rogu,
    maly rzad na gorze. Srodek ekranu jest wolny, zeby przyciski
    nie zaslanialy gry.
    """
    def __init__(self, **kw):
        super().__init__(**kw)
        root = FloatLayout()
        bg(root, (0.12, 0.35, 0.55, 1))  # niebo jak w grze
        # Mala podpowiedz na gorze, pod rzadem przyciskow.
        self.action_label = Label(
            text="Male przyciski przy krawedziach - srodek ekranu wolny",
            pos_hint={"center_x": 0.5, "top": 0.90},
            size_hint=(0.7, 0.05), color=(1, 1, 1, 0.85), font_size=14,
            bold=True, halign="center")
        root.add_widget(self.action_label)

        def btn(label, action, x, y, w=0.07, h=0.11, font=13, arrow=None):
            b = TouchButton(label, action, arrow=arrow, size_hint=(w, h),
                            font_size=font,
                            pos_hint={"x": x, "y": y})
            root.add_widget(b)
            return b

        # Strzalki - lewy dolny rog (jak W A S D na komputerze)
        btn("\nW", "Strzalka w gore = W - do przodu",
            0.085, 0.19, font=15, arrow="up")
        btn("\nA", "Strzalka w lewo = A - w lewo",
            0.01, 0.06, font=15, arrow="left")
        btn("\nS", "Strzalka w dol = S - do tylu",
            0.085, 0.06, font=15, arrow="down")
        btn("\nD", "Strzalka w prawo = D - w prawo",
            0.16, 0.06, font=15, arrow="right")
        # Akcje - prawy dolny rog
        btn("SKOK", "Skok (spacja)", 0.92, 0.06, w=0.07)
        btn("KUC", "Kucanie (Shift)", 0.92, 0.19, w=0.07)
        btn("ATAK", "Atak / kopanie (lewy przycisk myszy)", 0.84, 0.06,
            w=0.07)
        btn("UZYJ", "Uzywanie / stawianie (prawy przycisk myszy)",
            0.84, 0.19, w=0.07)
        # Maly rzad na gorze ekranu
        top = [("EQ\nE", "Ekwipunek EQ (E)"),
               ("CZAT\nT", "Pisanie na czacie (T)"),
               ("KOM.\n/", "Komenda (/)"),
               ("WYRZ.\nQ", "Wyrzucanie przedmiotu (Q)"),
               ("REKA\nF", "Zmiana reki (F)"),
               ("SPRINT", "Sprint (Ctrl)"),
               ("WIDOK\nF5", "Perspektywa (F5)"),
               ("MAPA", "Mapa / kompas z EQ"),
               ("PAUZA", "Pauza (Esc)")]
        for i, (label, action) in enumerate(top):
            btn(label, action, 0.155 + i * 0.078, 0.915,
                w=0.07, h=0.075, font=11)
        # Maly przycisk powrotu w lewym gornym rogu
        back = Button(text="Wroc", font_size=13, bold=True,
                      background_normal="", background_down="",
                      background_color=(1.0, 0.84, 0.15, 0.75),
                      color=BLACK,
                      size_hint=(0.07, 0.075),
                      pos_hint={"x": 0.01, "y": 0.915})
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
