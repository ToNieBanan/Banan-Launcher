#!/usr/bin/env python3
"""Patch Amethyst/PojavLauncher sources for Banan Launcher.

Run AFTER rebrand.py. Usage: patch.py <source-dir> [icon.png]

Fixes:
1. Local (offline, nick-only) account: Amethyst blocks adding a local
   account unless a Microsoft account owning Minecraft Java is already
   present (SelectAuthFragment wraps the local button in
   Tools.hasNoOnlineProfileDialog, and LocalLoginFragment bounces back
   to the main menu when hasOnlineProfile() is false). That made the
   "Local account" button show "No Minecraft Account Found / This
   feature requires a Microsoft account that owns Minecraft Java
   Edition." Removing those two gates restores the original Pojav
   behaviour: type a nick (3-16 chars), account is saved locally
   (accessToken "0", MinecraftAccount.isLocal()) and can join offline
   servers (online-mode=false).
   NOTE: MinecraftDownloader still refuses to *download* game files
   for a local profile (isLocalProfile branch) - that ownership check
   is intentionally left alone. A local account can play versions
   already installed on the device.
   Friendly Polish message instead of a stack trace when a local
   account presses GRAJ before the version was ever downloaded:
   MinecraftDownloader catches the missing versions/<id>/<id>.json
   (FileNotFoundException from Tools.read) and used to show the
   English "is not currently installed. Please try again on your
   Microsoft Account" error dialog carrying the raw exception, which
   looks like a crash. Now it shows a plain Polish dialog explaining
   the version is not downloaded yet and Minecraft must first be
   downloaded with a Microsoft account owning the game; afterwards
   the local account works. The downloader gate itself is unchanged.
   Predicted-error hardening on the local-account / GRAJ path:
   - partially downloaded version (json present, jar missing) now
     gets the same Polish dialog instead of launching into a crash;
   - AsyncMinecraftDownloader null guards (missing latest-release
     entry / null version id used to NPE);
   - local nick is trimmed and a duplicate nick gets its own Polish
     "account already exists" dialog instead of "bad username";
   - LWJGL3ify IOException in the GRAJ listener shows a Polish
     dialog instead of an uncaught RuntimeException.
   Already handled upstream and left alone: no selected account,
   no/unknown version, bad nick characters/length, no internet
   (Polish strings exist in values-pl).
2. Banana-yellow accent instead of Amethyst purple: minebutton_color
   (#9649b8, used for the account bar, progress bar and selected
   outline), AppCompat theme accents, launcher-icon background, and
   any other hardcoded purple hex colours in res/ and Java sources.
3. Build-config leftovers rebrand.py missed:
   - app_name/app_short_name are set via resValue in
     app_pojavlauncher/build.gradle ("Amethyst (Debug)"/"Amethyst"),
     which overrides strings.xml - the installed app was not called
     Banan Launcher.
   - versionName came from git describe of the Amethyst checkout
     ("amethyst-legacy-...-debug-1.1.7"); set a Banan version and
     bump versionCode so the new APK installs over the previous one.
   - Extra Amethyst artwork not covered by rebrand.py:
     ic_launcher-playstore.png, assets/amethyst.png,
     drawable/ic_pojav_full.webp, drawable/ic_launcher_monochrome.webp,
     drawable/notif_icon.png, and the adaptive-icon background layer
     (rebrand.py put the full banana on both layers; background
     becomes solid banana yellow).

Every patch is verified: if an expected pattern is not found the
script exits non-zero so CI fails loudly instead of silently shipping
an unpatched APK.
"""
import re
import shutil
import sys
from pathlib import Path

APP_NAME = "Banan Launcher"
BANANA = "#FFC107"        # main accent (amber/banana)
BANANA_BRIGHT = "#FFD21F"  # bright banana yellow
BANANA_DARK = "#F9A825"    # darker yellow for primary-dark

failures = []


def patch_file(path: Path, replacements, label: str) -> None:
    """Apply (pattern, replacement, count) regex replacements to a file."""
    if not path.is_file():
        failures.append(f"{label}: missing file {path}")
        print("MISSING:", label, path)
        return
    text = path.read_text(encoding="utf-8", errors="ignore")
    original = text
    for pattern, replacement, count in replacements:
        text, n = re.subn(pattern, replacement, text, count=count)
        if n == 0:
            failures.append(f"{label}: pattern not found: {pattern!r}")
            print("NOT FOUND:", label, pattern)
    if text != original:
        path.write_text(text, encoding="utf-8")
        print("patched:", label)


def patch_local_account(src: Path) -> None:
    frag = src / "app_pojavlauncher/src/main/java/net/kdt/pojavlaunch/fragments"

    # 1a. SelectAuthFragment: local button must open LocalLoginFragment
    # directly, not through hasNoOnlineProfileDialog (which shows the
    # "requires a Microsoft account" dialog when no online profile exists).
    patch_file(
        frag / "SelectAuthFragment.java",
        [
            (
                r"mLocalButton\.setOnClickListener\(v -> hasNoOnlineProfileDialog\(requireActivity\(\), "
                r"\(\) -> Tools\.swapFragment\(requireActivity\(\), LocalLoginFragment\.class, "
                r"LocalLoginFragment\.TAG, null\)\)\);",
                "mLocalButton.setOnClickListener(v -> Tools.swapFragment(requireActivity(), "
                "LocalLoginFragment.class, LocalLoginFragment.TAG, null));",
                1,
            ),
            (r"import static net\.kdt\.pojavlaunch\.Tools\.hasNoOnlineProfileDialog;\n", "", 1),
        ],
        "SelectAuthFragment local button",
    )

    # 1b. LocalLoginFragment: remove the bounce back to MainMenu when
    # there is no online (Microsoft) profile yet.
    patch_file(
        frag / "LocalLoginFragment.java",
        [
            (
                r"\s*// This is overkill but meh\n"
                r"\s*if \(!hasOnlineProfile\(\)\)\{\n"
                r"\s*Tools\.swapFragment\(requireActivity\(\), MainMenuFragment\.class, MainMenuFragment\.TAG, null\);\n"
                r"\s*\}\n",
                "\n",
                1,
            ),
            (r"import static net\.kdt\.pojavlaunch\.Tools\.hasOnlineProfile;\n", "", 1),
        ],
        "LocalLoginFragment online-profile gate",
    )


def patch_downloader_message(src: Path) -> None:
    """Polish dialog instead of a FileNotFoundException stack trace.

    Local profile + version never downloaded: the isLocalProfile branch
    reads versions/<id>/<id>.json, Tools.read throws
    FileNotFoundException, and the catch showed an English error dialog
    carrying the raw exception (looks like a crash). Replace only the
    message: the gate that refuses to download game files for a local
    profile stays exactly as it is.
    """
    downloader = (
        src / "app_pojavlauncher/src/main/java/net/kdt/pojavlaunch"
        / "tasks/MinecraftDownloader.java"
    )
    # Note: the Java string below needs literal \n escapes, so the
    # replacement template carries quadrupled backslashes (re.subn
    # would otherwise turn them into real newlines inside the literal).
    patch_file(
        downloader,
        [
            (
                r"\} catch \(Exception e\) \{\n"
                r"\s*String tryagain = !isOnline \? \"Please ensure you have an internet connection\""
                r" : \"Please try again on your Microsoft Account\";\n"
                r"\s*Tools\.showErrorRemote\(versionMessage \+ \" is not currently installed\. \"\+ tryagain, e\);\n"
                r"\s*\}",
                "} catch (Exception e) {\n"
                "                        // Banan Launcher: czytelny komunikat zamiast stack trace'a.\n"
                "                        // Konto lokalne nie pobiera plików gry (zabezpieczenie własności\n"
                "                        // zostaje); wersję trzeba najpierw pobrać kontem Microsoft.\n"
                "                        String message = !isOnline\n"
                "                                ? \"Brak internetu. Połącz się z internetem i spróbuj ponownie.\"\n"
                "                                : \"Minecraft \" + versionMessage + \" nie jest jeszcze pobrany.\\\\n\\\\n\"\n"
                "                                + \"Najpierw dodaj konto Microsoft, które ma kupionego Minecrafta Java, \"\n"
                "                                + \"i pobierz tę wersję gry. Potem konto lokalne (sam nick) będzie działać.\";\n"
                "                        if (activity != null) {\n"
                "                            Tools.dialogOnUiThread(activity, \"Minecraft nie jest pobrany\", message);\n"
                "                        } else {\n"
                "                            Tools.showErrorRemote(message, new Exception(message));\n"
                "                        }\n"
                "                    }",
                1,
            ),
        ],
        "MinecraftDownloader Polish not-downloaded message",
    )

    # Partially downloaded version: json exists but the client jar is
    # missing (interrupted first download). Upstream only checked the
    # json, then launched into a crash. Treat missing jar (own or the
    # inherited vanilla one) as "not downloaded" -> Polish dialog above.
    patch_file(
        downloader,
        [
            (
                r"(// Ensure they're both not some 0 byte corrupted json\n"
                r"\s*if \(providedJsonFile\.length\(\) == 0 \|\| vanillaJsonFile\.exists\(\) && vanillaJsonFile\.length\(\) == 0\)\{\n"
                r"\s*throw new RuntimeException\(\"Minecraft \"\+versionMessage\+ \" is needed by \" \+realVersion\); \}\n)",
                r"\g<1>"
                "\n                        // Banan Launcher: json jest, ale brakuje jara gry (przerwane pobieranie).\n"
                "                        File providedJarFile = new File(Tools.DIR_HOME_VERSION + \"/\" + realVersion + \"/\" + realVersion + \".jar\");\n"
                "                        File vanillaJarFile = providedJson.inheritsFrom != null\n"
                "                                ? new File(Tools.DIR_HOME_VERSION + \"/\" + providedJson.inheritsFrom + \"/\" + providedJson.inheritsFrom + \".jar\")\n"
                "                                : providedJarFile;\n"
                "                        if (!providedJarFile.exists() && !vanillaJarFile.exists()) {\n"
                "                            throw new RuntimeException(\"Minecraft \" + versionMessage + \" jar missing\");\n"
                "                        }\n",
                1,
            ),
        ],
        "MinecraftDownloader missing-jar check",
    )


def patch_robustness(src: Path) -> None:
    """Predicted crashes on the account/GRAJ path -> Polish dialogs."""
    base = src / "app_pojavlauncher/src/main/java/net/kdt/pojavlaunch"

    # AsyncMinecraftDownloader: latest map/entry may be missing when the
    # version list failed to load (no internet on first start) -> NPE
    # before the downloader could show its message. Fall back to the
    # raw version id; getListedVersion must tolerate null ids.
    patch_file(
        base / "tasks/AsyncMinecraftDownloader.java",
        [
            (
                r"if\(versionList == null \|\| versionList\.versions == null\) return versionString;",
                "if(versionList == null || versionList.versions == null || versionList.latest == null) return versionString;",
                1,
            ),
            (
                r'if\(MinecraftProfile\.LATEST_RELEASE\.equals\(versionString\)\) versionString = versionList\.latest\.get\("release"\);',
                'if(MinecraftProfile.LATEST_RELEASE.equals(versionString) && versionList.latest.get("release") != null) versionString = versionList.latest.get("release");',
                1,
            ),
            (
                r'if\(MinecraftProfile\.LATEST_SNAPSHOT\.equals\(versionString\)\) versionString = versionList\.latest\.get\("snapshot"\);',
                'if(MinecraftProfile.LATEST_SNAPSHOT.equals(versionString) && versionList.latest.get("snapshot") != null) versionString = versionList.latest.get("snapshot");',
                1,
            ),
            (
                r"if\(version\.id\.equals\(normalizedVersionString\)\) return version;",
                "if(normalizedVersionString != null && normalizedVersionString.equals(version.id)) return version;",
                1,
            ),
        ],
        "AsyncMinecraftDownloader null guards",
    )

    # LocalLoginFragment: trim accidental spaces around the nick and
    # give a duplicate nick its own message (upstream lumped it into
    # "bad username", which confused Mateusz).
    patch_file(
        base / "fragments/LocalLoginFragment.java",
        [
            (
                r"(view\.findViewById\(R\.id\.login_button\)\.setOnClickListener\(v -> \{\n)",
                r"\g<1>"
                "            String trimmedNick = mUsernameEditText.getText().toString().trim();\n"
                "            if (new File(Tools.DIR_ACCOUNT_NEW + \"/\" + trimmedNick + \".json\").exists()) {\n"
                "                Tools.dialog(v.getContext(), \"Konto już istnieje\",\n"
                "                        \"Konto lokalne o nicku \" + trimmedNick + \" już jest dodane. \"\n"
                "                        + \"Wybierz je z listy kont albo wpisz inny nick.\");\n"
                "                return;\n"
                "            }\n",
                1,
            ),
            (
                r"mUsernameEditText\.getText\(\)\.toString\(\), \"\" \}\);",
                'trimmedNick, "" });',
                1,
            ),
            (
                r"String text = mUsernameEditText\.getText\(\)\.toString\(\);",
                "String text = mUsernameEditText.getText().toString().trim();",
                1,
            ),
        ],
        "LocalLoginFragment trim/duplicate nick",
    )

    # LauncherActivity GRAJ listener: LWJGL3ify IOException was rethrown
    # as an uncaught RuntimeException (hard crash). Show a dialog.
    patch_file(
        base / "LauncherActivity.java",
        [
            (
                r"\} catch \(IOException e\) \{\n"
                r"\s*throw new RuntimeException\(e\);\n"
                r"\s*\}",
                "} catch (IOException e) {\n"
                "                    Tools.dialogOnUiThread(this, \"Błąd uruchamiania\",\n"
                "                            \"Nie udało się przygotować plików gry. Sprawdź internet i spróbuj ponownie.\");\n"
                "                    return false;\n"
                "                }",
                0,  # both LWJGL3ify spots in the GRAJ listener
            ),
        ],
        "LauncherActivity LWJGL3ify dialog",
    )


def is_purple(r: int, g: int, b: int) -> bool:
    """Amethyst-style purple/violet, not blue (links, Microsoft, Discord)."""
    return 90 <= r <= 200 and b > r + 10 and b > 120 and g < r - 25


def patch_purple_hexes(src: Path) -> int:
    changed_files = 0
    hex_re = re.compile(r"#([0-9a-fA-F]{2})?([0-9a-fA-F]{6})\b")
    roots = [
        src / "app_pojavlauncher/src/main/res",
        src / "app_pojavlauncher/src/main/java",
    ]
    for root in roots:
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if path.suffix.lower() not in (".xml", ".java", ".kt"):
                continue
            if "build" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")

            def repl(m):
                alpha = m.group(1) or ""
                rgb = m.group(2)
                r, g, b = (int(rgb[i:i + 2], 16) for i in (0, 2, 4))
                if is_purple(r, g, b):
                    return "#" + alpha + BANANA[1:]
                return m.group(0)

            new = hex_re.sub(repl, text)
            if new != text:
                path.write_text(new, encoding="utf-8")
                changed_files += 1
                print("yellow accent:", path.relative_to(src))
    return changed_files


def patch_colors(src: Path) -> None:
    res = src / "app_pojavlauncher/src/main/res"

    # Main accent colour (account bar, progress bar, selected outline).
    patch_file(
        res / "values/colors.xml",
        [
            (
                r'(<color name="minebutton_color">)#[0-9a-fA-F]{6,8}(</color>)',
                r"\g<1>" + BANANA + r"\g<2>",
                1,
            )
        ],
        "colors.xml minebutton_color",
    )

    # Adaptive-icon background colour resource.
    bg = res / "values/ic_launcher_background.xml"
    if bg.is_file():
        patch_file(
            bg,
            [
                (
                    r'(<color name="ic_launcher_background">)#[0-9a-fA-F]{6,8}(</color>)',
                    r"\g<1>" + BANANA_BRIGHT + r"\g<2>",
                    1,
                )
            ],
            "ic_launcher_background colour",
        )

    # AppCompat theme accents (switches, seekbars, dialogs, ripples).
    # Insert once into AppTheme; skip if a previous run already did it.
    styles = res / "values/styles.xml"
    if not styles.is_file():
        failures.append(f"styles.xml AppTheme accents: missing file {styles}")
        print("MISSING: styles.xml", styles)
    if styles.is_file():
        text = styles.read_text(encoding="utf-8", errors="ignore")
        if 'name="colorAccent"' not in text:
            patch_file(
                styles,
                [
                    (
                        r'(<style name="AppTheme"[^>]*>)',
                        r"\g<1>\n"
                        f'        <item name="colorPrimary">{BANANA}</item>\n'
                        f'        <item name="colorPrimaryDark">{BANANA_DARK}</item>\n'
                        f'        <item name="colorAccent">{BANANA_BRIGHT}</item>\n'
                        f'        <item name="android:colorAccent">{BANANA_BRIGHT}</item>',
                        1,
                    )
                ],
                "styles.xml AppTheme accents",
            )
        else:
            print("styles.xml already has colorAccent, skipping")

    n = patch_purple_hexes(src)
    print(f"purple hex sweep: {n} file(s) recoloured")


def patch_build_config(src: Path) -> None:
    gradle = src / "app_pojavlauncher/build.gradle"
    patch_file(
        gradle,
        [
            # resValue app_name overrides strings.xml (debug + release).
            (
                r'(resValue "string", "app_name", ")[^"]*(")',
                r"\g<1>" + APP_NAME + r"\g<2>",
                0,  # all occurrences
            ),
            (
                r'(resValue "string", "app_short_name", ")[^"]*(")',
                r"\g<1>" + APP_NAME + r"\g<2>",
                0,
            ),
            # Banan version instead of Amethyst git-describe string,
            # versionCode bumped so it updates over the previous APK.
            (r"versionCode 10000000\b", "versionCode 10000002", 1),
            (r"versionName getVersionName\(\)", 'versionName "1.0.1-banan"', 1),
        ],
        "build.gradle name/version",
    )


def replace_image(target: Path, icon: Path, solid=None) -> bool:
    """Overwrite an image with the banana icon (or a solid colour),
    keeping the original size and format."""
    if not target.is_file():
        print("image not present, skipping:", target)
        return False
    try:
        from PIL import Image
    except ImportError:
        Image = None
    if Image is None:
        if solid:
            print("Pillow missing, cannot make solid image:", target)
            return False
        shutil.copyfile(icon, target)
        print("image (copied):", target)
        return True
    with Image.open(target) as old:
        size = old.size
    fmt = "WEBP" if target.suffix.lower() == ".webp" else "PNG"
    if solid:
        img = Image.new("RGBA", size, solid)
    else:
        with Image.open(icon) as banana:
            img = banana.convert("RGBA").resize(size)
    img.save(target, format=fmt)
    print("image:", target)
    return True


def patch_artwork(src: Path, icon: Path) -> None:
    main = src / "app_pojavlauncher/src/main"
    targets = [
        main / "ic_launcher-playstore.png",
        main / "assets/amethyst.png",
        main / "res/drawable/ic_pojav_full.webp",
        main / "res/drawable/ic_launcher_monochrome.webp",
        main / "res/drawable/notif_icon.png",
    ]
    for target in targets:
        replace_image(target, icon)
    # Adaptive-icon background layer: solid banana yellow instead of a
    # second copy of the full icon under the foreground banana.
    for target in (main / "res").rglob("ic_launcher_background.webp"):
        if "mipmap" in str(target):
            replace_image(target, icon, solid=(255, 210, 31, 255))
    for target in (main / "res").rglob("ic_launcher_background.png"):
        if "mipmap" in str(target):
            replace_image(target, icon, solid=(255, 210, 31, 255))


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: patch.py <source-dir> [icon.png]", file=sys.stderr)
        return 2
    src = Path(sys.argv[1]).resolve()
    icon = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
    if not src.is_dir():
        print("source dir not found:", src, file=sys.stderr)
        return 2

    patch_local_account(src)
    patch_downloader_message(src)
    patch_robustness(src)
    patch_colors(src)
    patch_build_config(src)
    if icon is not None and icon.is_file():
        patch_artwork(src, icon)
    else:
        print("no icon given, artwork patch skipped")

    if failures:
        print("\nPATCH FAILURES:", file=sys.stderr)
        for failure in failures:
            print(" -", failure, file=sys.stderr)
        return 1
    print("patch OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
