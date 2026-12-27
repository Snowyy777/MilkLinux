"""Compatibility entry point for the Milk benchmark."""

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.exit(
        subprocess.call(
            [
                sys.executable,
                str(Path(__file__).resolve().parents[1] / "milk"),
                "benchmark",
                "--machine",
                *sys.argv[1:],
            ]
        )
    )
