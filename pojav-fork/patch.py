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
            (r"versionCode 10000000\b", "versionCode 10000001", 1),
            (r"versionName getVersionName\(\)", 'versionName "1.0-banan"', 1),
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
