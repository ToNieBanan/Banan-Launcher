# Banan Launcher APK — silnik w środku

Banan Launcher na telefon z silnikiem Minecraft Java **w jednej aplikacji**
(bez pobierania osobnego PojavLaunchera).

## Jak to działa

- Silnik: **AngelAuraMC/Amethyst-Android** — oficjalny następca
  PojavLaunchera (oryginalny PojavLauncher jest zamknięty/archiwalny od
  września 2025, a jego README wskazuje Amethyst). Ten sam kod Pojav,
  dalej rozwijany, obsługuje nowe wersje Minecraft (też 1.21.11)
  i pobiera JRE 17/21/25 w aplikacji przy pierwszym uruchomieniu.
- Workflow `build-banan-launcher-apk.yml` klonuje Amethyst w przypiętym
  commicie `9423d6054115767b56de7ed0b83ed18fc1eba3c2` (gałąź v3_openjdk),
  zmienia nazwę na **Banan Launcher** i ikonkę na banana (`rebrand.py`),
  nakłada `patch.py` (konto lokalne, żółte kolory, nazwa/wersja — niżej),
  buduje debug APK i publikuje jako `Banan-Launcher.apk` do release v1.0
  (pliki exe w release zostają nietknięte).
- **Konto lokalne (sam nick, non-premium):** czysty Amethyst blokował
  dodanie konta lokalnego bez konta Microsoft z Minecraft Java
  (komunikat „Nie znaleziono konta Minecraft…"). `patch.py` usuwa tę
  blokadę (`SelectAuthFragment` + `LocalLoginFragment`), jak w dawnym
  PojavLauncherze: wpisujesz nick 3–16 znaków i grasz na serwerach
  offline (`online-mode=false`) oraz w singleplayer.
  Uwaga: pobranie plików gry po raz pierwszy nadal wymaga konta
  Microsoft z Minecraft Java (silnik nie pobiera gry dla konta
  lokalnego) — konto lokalne działa na wersjach już zainstalowanych
  na telefonie. Gdy wersja nie jest jeszcze pobrana, GRAJ pokazuje
  czytelny polski komunikat („Minecraft nie jest pobrany… najpierw
  dodaj konto Microsoft… potem konto lokalne będzie działać”)
  zamiast angielskiego błędu ze stack trace'em
  (`FileNotFoundException: versions/<wersja>/<wersja>.json`).
  Ten sam komunikat pokazuje się przy częściowo pobranej wersji
  (jest `.json`, brakuje `.jar`). Dodatkowo `patch.py` zabezpiecza
  przewidywalne crashe ścieżki GRAJ: brak listy wersji przy braku
  internetu (null w `AsyncMinecraftDownloader`), spacje wokół nicku
  i duplikat nicku („Konto już istnieje…”) oraz błąd LWJGL3ify
  (polski dialog zamiast crasha aplikacji).
- **Kolory:** fioletowy akcent Amethyst (`minebutton_color #9649b8`,
  pasek konta, pasek postępu, zaznaczenia) zamieniony na żółty/bananowy
  `#FFC107`/`#FFD21F`, do tego akcenty motywu AppCompat i żółte tło
  ikonki adaptacyjnej.
- **Nazwa/wersja:** `app_name` w `build.gradle` (resValue, nadpisywało
  strings.xml — aplikacja nazywała się „Amethyst (Debug)”) ustawione na
  Banan Launcher, `versionName "1.0.1-banan"`, `versionCode 10000002`
  (aktualizacja na poprzedni APK bez odinstalowywania).
- Package name zostaje oryginalny (`org.angelauramc.amethyst.debug`) —
  zmiana grozi zepsuciem kodu natywnego (JNI) i providerów plików.
  Widoczna nazwa i ikonka to Banan Launcher.

## Licencja

Amethyst/PojavLauncher: **LGPLv3**. Przy publikacji APK trzeba zachować
informację o licencji i dostęp do kodu źródłowego silnika
(link do repo AngelAuraMC/Amethyst-Android + commit w opisie release).
Nie usuwać plików LICENSE z silnika.

## Co wgrać na GitHub (ToNieBanan/Banan-Launcher)

1. `pojav-fork/rebrand.py`
2. `pojav-fork/patch.py`
3. `pojav-fork/icon.png`
4. `pojav-fork/README.md`
5. `.github/workflows/build-banan-launcher-apk.yml`
   (plik `build-banan-launcher-apk.yml` z tego folderu)

Po wgraniu workflow ruszy sam (push na main w `pojav-fork/**`)
albo ręcznie: Actions → Build Banan Launcher APK → Run workflow.

## Uwagi / ryzyka

- Budowa jest ciężka (kod natywny + submoduły): licz się z kilkunastoma–
  kilkudziesięcioma minutami w GitHub Actions.
- APK będzie wyraźnie większy niż poprzedni (silnik + JRE 8 w środku;
  JRE 17/21/25 dociąga się przy pierwszym starcie — potrzebny internet).
- Logowanie: konto Microsoft z Minecraft Java (premium) działa w silniku.
  Non-premium (sam nick) działa jako konto lokalne po `patch.py`, ale
  wejdzie tylko na serwery offline (`online-mode=false`), a pierwsze
  pobranie plików gry wymaga konta Microsoft z Minecraft Java.
- Stary APK (Kivy, otwierający PojavLauncher) zostanie zastąpiony tym
  samym plikiem `Banan-Launcher.apk` w release v1.0 — to inny podpis
  aplikacji, więc na telefonie trzeba odinstalować stary przed instalacją
  nowego (albo instalacja zgłosi konflikt podpisu).
- W CI Amethyst używany jest sekret `CURSEFORGE_API_KEY` (integracja
  modpacków). Bez niego budowa powinna przejść, ale funkcja CurseForge
  może nie działać — do sprawdzenia przy pierwszej budowie.
- Instalacja na telefonie nadal wymaga zgody rodzica w Family Link
  (aplikacje z nieznanych źródeł), jak przy poprzednim APK.
