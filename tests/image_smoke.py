"""Exercise the installer only in a new temporary directory."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from builder.build import DIST, IMAGE
from core.config import DEFAULT
from core.packages import refresh
from core.runtime import STATE, account, atomic, launch, manage, require
from installer.lifecycle import install, resolve_image
from tests.password_probe import probe


def smoke():
    cfg = dict(DEFAULT, user="milk", dns="1.1.1.1")
    opts = SimpleNamespace(
        cmd="install",
        image=str(DIST / IMAGE),
        sha256=None,
        user="milk",
        profile="minimal",
        signature=None,
        keyring=None,
    )
    resolve_image(opts)
    with TemporaryDirectory(dir=STATE) as tmp:
        root = Path(tmp) / "rootfs"
        install(opts, cfg, root)
        install(opts, cfg, root)
        launch(root, cfg, ["pacman", "-Dk"], check=True)
        launch(
            root, cfg, ["bash", "-lc", 'test "$UID" = 1000 && test "$HOME" = "$PWD"'], check=True
        )
        # The guest sees host processes via /proc. Reserve the runner's UID
        # in this disposable tree if useradd would assign it to the deletion test.
        if os.getuid() == int(account(root, "milk")[1]) + 1:
            require(manage(root, cfg, "add", "milkpeer") == 0, "Could not reserve host UID")
            require(int(account(root, "milkpeer")[1]) == os.getuid(), "Unexpected peer UID")
        require(manage(root, cfg, "add", "milktest") == 0, "useradd failed")
        require(int(account(root, "milktest")[1]) != os.getuid(), "Host UID collision")
        probe(root, cfg)
        require("users:" in (root / "etc/group").read_text(), "Missing default group")
        launch(root, cfg, ["bash", "-lc", 'test -n "$MILK_VERSION"'], check=True)
        sentinel = root / "home/milktest/keep"
        atomic(sentinel, "test")
        require(manage(root, cfg, "groups", "milktest", "users") == 0, "usermod failed")
        require(manage(root, cfg, "remove", "milktest") == 0, "userdel failed")
        require(sentinel.read_text() == "test", "home data loss")
        # Exercise an explicit overlay refresh on a disposable guest. Only the
        # version file is a fixture. The package database and shell are real.
        before = account(root, "milk")
        atomic(root / "etc/os-release", "ID=milklinux\nVERSION_ID=0.1.0-alpha\n")
        refresh(root)
        launch(root, cfg, ["bash", "-lc", 'test "$MILK_VERSION" = "$MILK_CLI_VERSION"'], check=True)
        require(
            account(root, "milk") == before and sentinel.read_text() == "test",
            "Overlay changed guest data",
        )
        print("Image smoke passed")


if __name__ == "__main__":
    smoke()
