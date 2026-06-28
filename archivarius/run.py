#!/usr/bin/env python3
"""Simple interactive entry point for Archivarius."""
import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(module, args=None):
    cmd = [sys.executable, "-m", f"archivarius.{module}"]
    if args:
        cmd.extend(args)
    subprocess.run(cmd, cwd=ROOT)


def main():
    print("Архивариус — Google Assistant")
    print("Доступные команды:")
    print("  auth                     — авторизация Google")
    print("  mail                     — непрочитанные письма")
    print("  calendar [today|date YYYY-MM-DD|upcoming] — календарь")
    print("  briefing                 — утренняя сводка")
    print("")

    if len(sys.argv) < 2:
        print("Укажите команду.")
        sys.exit(1)

    cmd = sys.argv[1]
    args = sys.argv[2:]

    if cmd == "auth":
        run("auth")
    elif cmd == "mail":
        run("gmail", ["list_unread", "--max", "10"])
    elif cmd == "calendar":
        if not args:
            args = ["today"]
        run("calendar", args)
    elif cmd == "briefing":
        run("briefing")
    else:
        print(f"Неизвестная команда: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
