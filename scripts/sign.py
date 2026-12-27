"""Sign one artifact or checksum list with an explicitly selected external key."""

import argparse
import subprocess
from pathlib import Path

from core.runtime import BASE, require
from installer.catalog import authenticate


def main():
    p = argparse.ArgumentParser()
    p.add_argument("artifact", type=Path)
    p.add_argument("--key", type=Path)
    p.add_argument("--trust", type=Path, required=True)
    a = p.parse_args()
    path = a.artifact.resolve(strict=True)
    if a.key:
        key = a.key.resolve(strict=True)
        require(
            not key.is_relative_to(BASE) and not key.stat().st_mode & 0o077,
            "Use an external private key with owner-only permissions",
        )
        sig = Path(str(path) + ".sig")
        require(not sig.exists() and not sig.is_symlink(), "Existing signature protected")
        subprocess.run(
            ["ssh-keygen", "-Y", "sign", "-f", str(key), "-n", "milklinux", str(path)], check=True
        )
    authenticate(path, a.trust)


if __name__ == "__main__":
    main()
