# 🍌 Banan Launcher v1.0 — Android (.apk)

Wersja Banan Launchera na telefon.

## Co działa
- **Ekran launchera** — nazwa, nick gracza, wybór wersji Minecrafta,
  duży przycisk **GRAJ**.
- **GRAJ** otwiera Minecrafta na telefonie (`com.mojang.minecraftpe`),
  jeśli jest zainstalowany. Jeśli nie ma — pokazuje jasny komunikat,
  żeby zainstalować Minecrafta ze Sklepu Play.
- **Ekran przycisków dotykowych** — ruch W/A/S/D (strzałki), skok,
  kucanie, atak, używanie, ekwipunek, pauza. Przyciski reagują na
  dotyk i pokazują, co robią.

## ⚠️ Ważne ograniczenie — przyciski nad Minecraftem
Przyciski dotykowe pokazują się **w aplikacji Banan Launcher**.
Żeby przyciski były widoczne **nad uruchomionym Minecraftem** i nim
sterowały, Android wymaga osobnej usługi nakładki
(`SYSTEM_ALERT_WINDOW` + usługa w Javie/Kotlinie, która rysuje
przyciski i wysyła dotyki do gry). Sam Kivy (Python) takiej usługi
nie utworzy — uprawnienie jest już wpisane w `buildozer.spec`, ale
prawdziwa nakładka to kolejny krok (natywna usługa Androida).
Minecraft na telefonie ma też własne przyciski dotykowe w grze.

## Budowanie .apk
GitHub Actions (`.github/workflows/build-apk.yml`) buduje
`Banan-Launcher.apk` przez buildozer i publikuje do Releases.
To debug APK — na telefonie trzeba zezwolić na instalację
z nieznanych źródeł.
