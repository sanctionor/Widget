"""Utility to manage Windows autostart entry for the to-do widget."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import winreg  # type: ignore[attr-defined]
except ModuleNotFoundError as exc:  # pragma: no cover - only on non-Windows
    raise SystemExit("This utility must be run on Windows.") from exc

APP_NAME = "WidgetToDo"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def _script_path() -> Path:
    """Return the path to the widget app script."""
    return Path(__file__).resolve().parent / "widget" / "app.py"


def install() -> None:
    """Install the widget as a startup program."""
    python_exe = Path(sys.executable).resolve()
    target = f'"{python_exe}" "{_script_path()}"'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, target)
    print(f"Autostart entry created for {APP_NAME}.")


def remove() -> None:
    """Remove the widget from startup programs."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, APP_NAME)
    except FileNotFoundError:
        print("Autostart entry not found.")
    else:
        print(f"Autostart entry removed for {APP_NAME}.")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Manage autostart for the to-do widget.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--install", action="store_true", help="Add the widget to Windows startup")
    group.add_argument("--remove", action="store_true", help="Remove the widget from Windows startup")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv or sys.argv[1:])
    if args.install:
        install()
    elif args.remove:
        remove()


if __name__ == "__main__":
    main()
