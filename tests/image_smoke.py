"""Exercise the installer only in a new temporary directory."""

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from builder.build import DIST, IMAGE
from core.config import DEFAULT
from core.runtime import STATE, account, atomic, launch, manage, require
from installer.lifecycle import install
from tests.password_probe import probe


def smoke():
    cfg = dict(DEFAULT, user="milk", dns="1.1.1.1")
    sha = (DIST / "SHA256SUMS").read_text().split()[0]
    opts = SimpleNamespace(
        cmd="install",
        image=str(DIST / IMAGE),
        sha256=sha,
        name="milk",
        profile="minimal",
        signature=None,
        keyring=None,
    )
    with TemporaryDirectory(dir=STATE) as tmp, patch("installer.lifecycle.config.save"):
        root = Path(tmp) / "rootfs"
        install(opts, cfg, root)
        install(opts, cfg, root)
        launch(root, cfg, ["pacman", "-Dk"], check=True)
        launch(
            root, cfg, ["bash", "-lc", 'test "$UID" = 1000 && test "$HOME" = "$PWD"'], check=True
        )
        require(manage(root, cfg, "add", "milktest") == 0, "useradd failed")
        account(root, "milktest")
        probe(root, cfg)
        require("users:" in (root / "etc/group").read_text(), "Missing default group")
        launch(root, cfg, ["bash", "-lc", 'test -n "$MILK_VERSION"'], check=True)
        sentinel = root / "home/milktest/keep"
        atomic(sentinel, "test")
        require(manage(root, cfg, "groups", "milktest", "users") == 0, "usermod failed")
        require(manage(root, cfg, "remove", "milktest") == 0, "userdel failed")
        require(sentinel.read_text() == "test", "home data loss")
        print("Image smoke passed")


if __name__ == "__main__":
    smoke()
