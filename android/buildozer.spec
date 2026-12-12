[app]
title = Banan Launcher
package.name = bananlauncher
package.domain = pl.toniebanan
source.dir = .
source.include_exts = py,png
source.include_patterns = main.py,icon.png
version = 1.0
requirements = python3,kivy,pyjnius
orientation = sensorLandscape
fullscreen = 0
icon.filename = icon.png
presplash.filename = icon.png
# SYSTEM_ALERT_WINDOW: pozwolenie na wyswietlanie nad innymi aplikacjami
# (nakladka przyciskow). Samo uprawnienie nie wystarczy - patrz README.
android.permissions = SYSTEM_ALERT_WINDOW,INTERNET
android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0
