"""Pacman is the only package resolver. Compatibility requires a recorded probe."""

import re
import tempfile

from core import config, packages
from core.i18n import tr
from core.runtime import inside, launch, require

ACTIONS = (
    "gui",
    "search",
    "info",
    "installed",
    "size",
    "install",
    "remove",
    "update",
    "categories",
    "history",
    "dependencies",
    "repos",
    "check",
)


def store(target, cfg, a):
    root = target.root
    action = a.action
    if action == "categories":
        for name, item in config.profiles().items():
            print(name, " ".join(item["packages"]))
        return
    if action == "history":
        from collections import deque

        with inside(root, "var/log/pacman.log").open(errors="replace") as f:
            for line in deque((l for l in f if "[ALPM]" in l), 60):
                print(line.rstrip())
        return
    packages.policy(root)
    if action == "update":
        return packages.update(root, cfg)
    pkg = a.package
    for act, cmd in {
        "installed": ["pacman", "-Q"],
        "repos": ["pacman-conf", "--repo-list"],
        "check": ["pacman", "-Dk"],
    }.items():
        if act == action:
            return launch(root, cfg, cmd)
    if action == "search":
        require(
            pkg and re.fullmatch(r"[a-zA-Z0-9+._ -]{1,80}", pkg) and not pkg.startswith("-"),
            "Enter a search term",
        )
        return launch(root, cfg, ["pacman", "-Ss", "--", re.escape(pkg)])
    require(packages.valid_name(pkg), "Expected a package name")
    if action == "remove":
        require(a.yes, "Review package and repeat with --yes")
        import json

        from builder.sources import LOCK

        require(pkg not in json.loads(LOCK.read_text()), "Base package protected")
        require(
            not inside(root, "var/lib/milk/pending.json").exists(),
            "Resolve the pending transaction first",
        )
        return launch(root, cfg, ["pacman", "-R", "--noconfirm", "--", pkg], user="root")
    if action == "install":
        require(a.yes, "Review with store size first and use --yes")
        return packages.update(root, cfg, [pkg])
    if action == "size":
        with tempfile.TemporaryFile() as f:
            launch(
                root,
                cfg,
                ["pacman", "-Sp", "--needed", "--print-format", "%n %s", "--", pkg],
                stdout=f,
                check=True,
            )
            f.seek(0)
            result = [row.decode().split() for row in f]
        print(
            tr("Estimated package bytes including unresolved dependencies:"),
            sum(int(size) for _, size in result),
        )
        return
    if action == "dependencies" and inside(root, "usr/bin/pactree").is_file():
        return launch(root, cfg, ["pactree", "-s", pkg])
    print(
        tr("Compatibility: untested for this version. Graphics:"),
        tr("desktop profile")
        if any(
            pkg in spec["packages"]
            for name, spec in config.profiles().items()
            if name in ("desktop", "mate", "xfce", "i3", "lxqt", "icewm", "fluxbox")
        )
        else tr("unknown"),
        flush=True,
    )
    return launch(root, cfg, ["pacman", "-Si", "--", pkg])
