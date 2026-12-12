# 🍌 Banan Launcher v1.0 — Android (.apk)

Banan Launcher na telefon otwiera **prawdziwy Minecraft Java**
przez **PojavLauncher** — taki jak na komputerze, z serwerami i modami.

## Co działa
- **Ekran launchera** — nick gracza, wybór wersji Minecrafta Java,
  duży przycisk **GRAJ**.
- **GRAJ** otwiera PojavLauncher (`net.kdt.pojavlaunch`), jeśli jest
  zainstalowany na telefonie.
- **Ekran instalacji** — jeśli PojavLaunchera nie ma, aplikacja pokazuje
  instrukcję krok po kroku i przycisk pobrania PojavLauncher
  z GitHub Releases:
  https://github.com/PojavLauncherTeam/PojavLauncher/releases
- **Ekran „Mój serwer"** — adres `bananearthsmp.minekeep.gg`
  z przyciskiem kopiowania i instrukcją dodania serwera w grze
  (Multiplayer → Add Server).
- **Ekran przycisków dotykowych** — duże strzałki ↑ ↓ ← →, które
  działają jak klawisze komputera (↑ = W / do przodu, ← = A,
  ↓ = S, → = D), plus SKOK (spacja), KUC (Shift), ATAK (lewy przycisk
  myszy), UŻYJ (prawy przycisk myszy), EQ (E), PAUZA (Esc),
  CZAT (T), KOMENDA (/), WYRZUC (Q), REKA (F), SPRINT (Ctrl),
  WIDOK (F5) i MAPA.

## Jak grać na swoim serwerze z telefonu
1. Zainstaluj PojavLauncher (przycisk w aplikacji).
2. Zaloguj się w PojavLauncher kontem Microsoft, na którym masz
   Minecraft Java.
3. Wybierz wersję gry i uruchom Minecrafta.
4. W grze: **Multiplayer → Add Server**, wpisz
   `bananearthsmp.minekeep.gg` i kliknij Done.
5. Wybierz serwer z listy i graj!

## Przyciski w grze
Przyciski dotykowe jak na komputerze są **wbudowane w PojavLauncher**
(strzałki/klawisze ruchu, skok, atak itd.). W grze można je przesuwać
i ustawić po swojemu w ustawieniach sterowania
(Settings → Controls). Ekran przycisków w Banan Launcherze pokazuje,
jak wyglądają i co robią — sam nie steruje grą, bo Android nie pozwala
jednej aplikacji rysować przycisków nad drugą bez osobnej usługi
nakładki.

## Budowanie .apk
GitHub Actions (`.github/workflows/build-apk.yml`) buduje
`Banan-Launcher.apk` przez buildozer i publikuje do Releases
repozytorium ToNieBanan/Banan-Launcher.
To debug APK — na telefonie trzeba zezwolić na instalację
z nieznanych źródeł.

## Konto Premium / Non-premium

W launcherze wybierasz rodzaj konta:
- **Premium (Microsoft)** — logowanie kontem Microsoft z Minecraft Java, działa na wszystkich serwerach.
- **Non-premium (sam nick, offline)** — grasz samym nickiem, bez logowania. Działa TYLKO na serwerach offline (`online-mode=false`). Na serwerach premium trzeba konto Microsoft z Minecraft Java.

Przyciski dotykowe są małe i półprzezroczyste, przy krawędziach ekranu, żeby nie zasłaniały gry.
