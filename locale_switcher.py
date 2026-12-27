#!/usr/bin/env python3
"""
locale_switcher.py — LocaleSwitcher (SudarshanTechLabs)

Sets a booted iOS simulator's language + locale for i18n testing, then restarts the app
domain so the change applies. Wraps simctl. Stdlib only.

Usage:
  python3 locale_switcher.py th_TH th          # locale, language
  python3 locale_switcher.py ja_JP ja --device "iPhone 17 Pro"
  python3 locale_switcher.py --about
"""
import re
import sys
import json
import argparse
import subprocess

ABOUT = ("\n  LocaleSwitcher v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. MIT License.\n  sunny.sudarshan@gmail.com\n")


# BCP 47 / Apple style: en, en_US, zh-Hans, sr_Latn_RS, es_419
TAG = re.compile(r"[A-Za-z]{2,3}([_-][A-Za-z0-9]{2,8})*")


def sim(*args):
    try:
        return subprocess.run(["xcrun", "simctl", *args], capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit("  ✗ xcrun not found — install Xcode command line tools")


def step(*args):
    r = sim(*args)
    if r.returncode != 0:
        sys.exit(f"  ✗ simctl {args[0]} failed: {r.stderr.strip()}")


def devices(*filters) -> dict:
    r = sim("list", "devices", *filters, "--json")
    try:
        return json.loads(r.stdout or "{}").get("devices", {})
    except json.JSONDecodeError:
        sys.exit(f"  ✗ simctl list failed: {r.stderr.strip()}")


def target(device: str) -> str:
    # a real UDID, because "booted" stops matching once the sim is shut down
    want = "booted" if not device else "available"
    for lst in devices(want).values():
        for d in lst:
            if not device or d.get("name") == device:
                return d.get("udid")
    sys.exit(f"  ✗ no simulator named {device!r}" if device
             else "  ✗ no booted simulator — boot one or pass --device")


def show_simulator():
    # Xcode 27 replaced Simulator.app with DeviceHub.app
    for app in ("Simulator", "DeviceHub"):
        if subprocess.run(["open", "-a", app], capture_output=True).returncode == 0:
            return
    print("  note: could not open the simulator window; the simulator still runs in the background")


def main():
    if "--about" in sys.argv:
        print(ABOUT); return
    ap = argparse.ArgumentParser(description="LocaleSwitcher — set sim language/locale")
    ap.add_argument("locale", help="e.g. th_TH, ja_JP, en_US")
    ap.add_argument("language", help="e.g. th, ja, en")
    ap.add_argument("--device", default="")
    a = ap.parse_args()
    for v in (a.locale, a.language):
        if not TAG.fullmatch(v):
            ap.error(f"not a locale/language code: {v!r}")
    t = target(a.device)
    # write the two prefs, then reboot the sim for a clean apply
    step("spawn", t, "defaults", "write", "-g", "AppleLocale", "-string", a.locale)
    step("spawn", t, "defaults", "write", "-g", "AppleLanguages", "-array", a.language)
    print(f"  set AppleLocale={a.locale}, AppleLanguages=[{a.language}]")
    print("  rebooting sim to apply…")
    step("shutdown", t)
    step("boot", t)
    show_simulator()
    print("  ✓ done — relaunch your app")


if __name__ == "__main__":
    main()
