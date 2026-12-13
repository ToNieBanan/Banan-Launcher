#!/usr/bin/env python3
"""Rebrand Amethyst/PojavLauncher source tree to Banan Launcher.

Only changes the visible app name and launcher icon. The package name
(applicationId) is intentionally left unchanged: renaming it breaks
native JNI class paths, file providers and update compatibility.
Usage: rebrand.py <source-dir> <icon.png>
"""
import re
import shutil
import sys
from pathlib import Path

APP_NAME = "Banan Launcher"


def patch_strings(src: Path) -> int:
    changed = 0
    for xml in src.rglob("strings.xml"):
        if "build" in xml.parts:
            continue
        text = xml.read_text(encoding="utf-8", errors="ignore")
        new = re.sub(
            r'(<string name="app_(?:short_)?name"[^>]*>).*?(</string>)',
            r"\g<1>" + APP_NAME + r"\g<2>",
            text,
        )
        if new != text:
            xml.write_text(new, encoding="utf-8")
            changed += 1
            print("patched app_name:", xml.relative_to(src))
    return changed


def patch_manifest_label(src: Path) -> int:
    changed = 0
    for manifest in src.rglob("AndroidManifest.xml"):
        if "build" in manifest.parts or "src" not in manifest.parts:
            continue
        text = manifest.read_text(encoding="utf-8", errors="ignore")
        # Only a literal label, never @string/... references (strings.xml covers those)
        new = re.sub(
            r'android:label="(?!@)[^"]*"',
            'android:label="' + APP_NAME + '"',
            text,
            count=1,
        )
        if new != text:
            manifest.write_text(new, encoding="utf-8")
            changed += 1
            print("patched manifest label:", manifest.relative_to(src))
    return changed


def replace_icons(src: Path, icon: Path) -> int:
    """Overwrite every launcher icon png/webp with the banana icon.

    Adaptive-icon XML foregrounds point at mipmap drawables; replacing the
    raster files keeps all references valid. Sizes are kept by resizing
    with Pillow when available, otherwise the source png is copied as-is
    (Android scales launcher icons).
    """
    try:
        from PIL import Image
    except ImportError:
        Image = None
    changed = 0
    patterns = ("ic_launcher*.png", "ic_launcher*.webp", "icon*.png")
    seen = set()
    for pattern in patterns:
        for target in src.rglob(pattern):
            if "build" in target.parts or "mipmap" not in str(target):
                continue
            if target in seen:
                continue
            seen.add(target)
            if Image is not None:
                with Image.open(target) as old:
                    size = old.size
                fmt = "WEBP" if target.suffix.lower() == ".webp" else "PNG"
                with Image.open(icon) as banana:
                    banana.convert("RGBA").resize(size).save(target, format=fmt)
            else:
                shutil.copyfile(icon, target)
            changed += 1
            print("icon:", target.relative_to(src))
    return changed


def main() -> int:
    src = Path(sys.argv[1]).resolve()
    icon = Path(sys.argv[2]).resolve()
    if not src.is_dir() or not icon.is_file():
        print("usage: rebrand.py <source-dir> <icon.png>", file=sys.stderr)
        return 2
    n_strings = patch_strings(src)
    n_manifest = patch_manifest_label(src)
    n_icons = replace_icons(src, icon)
    print(f"strings={n_strings} manifests={n_manifest} icons={n_icons}")
    if n_strings == 0 and n_manifest == 0:
        print("ERROR: app name not found anywhere", file=sys.stderr)
        return 1
    if n_icons == 0:
        print("ERROR: no launcher icons found", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
