"""Build a standalone Windows executable with PyInstaller."""

from __future__ import annotations

import subprocess
import sys


def main() -> int:
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "RootCause",
        "--windowed",
        "--noconfirm",
        "--collect-all", "PyQt6",
        "run.py",
    ]
    print("Running:", " ".join(cmd))
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
