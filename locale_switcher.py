#!/usr/bin/env python3
"""
locale_switcher.py — LocaleSwitcher (SudarshanTechLabs)   [UNVERIFIED — test on your Mac]

Sets a booted iOS simulator's language + locale for i18n testing, then restarts the app
domain so the change applies. Wraps simctl. Stdlib only.

Usage:
  python3 locale_switcher.py th_TH th          # locale, language
  python3 locale_switcher.py ja_JP ja --device "iPhone 17 Pro"
  python3 locale_switcher.py --about
"""
import sys
import json
import argparse
import subprocess

ABOUT = ("\n  LocaleSwitcher v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")


def sim(*args):
    return subprocess.run(["xcrun", "simctl", *args], capture_output=True, text=True)


def target(device: str) -> str:
    if not device:
        return "booted"
    data = json.loads(sim("list", "devices", "available", "--json").stdout).get("devices", {})
    for lst in data.values():
        for d in lst:
            if d.get("name") == device:
                return d.get("udid")
    return "booted"


def main():
    if "--about" in sys.argv:
        print(ABOUT); return
    ap = argparse.ArgumentParser(description="LocaleSwitcher — set sim language/locale")
    ap.add_argument("locale", help="e.g. th_TH, ja_JP, en_US")
    ap.add_argument("language", help="e.g. th, ja, en")
    ap.add_argument("--device", default="")
    a = ap.parse_args()
    t = target(a.device)
    # write the two prefs, then reboot the sim for a clean apply
    sim("spawn", t, "defaults", "write", "-g", "AppleLocale", "-string", a.locale)
    sim("spawn", t, "defaults", "write", "-g", "AppleLanguages", "-array", a.language)
    print(f"  set AppleLocale={a.locale}, AppleLanguages=[{a.language}]")
    print("  rebooting sim to apply…")
    sim("shutdown", t)
    sim("boot", t)
    subprocess.run(["open", "-a", "Simulator"], check=False)
    print("  ✓ done — relaunch your app")


if __name__ == "__main__":
    main()
