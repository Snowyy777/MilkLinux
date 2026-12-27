"""Shareable diagnostics only expose predefined labels and status values."""

import json
import os
import platform
import shutil
import subprocess

from core import config, packages
from core.i18n import tr
from core.runtime import BASE, VERSION, account, atomic, inside, launch, proot, require, resolver

SCOPES = (
    "base",
    "packages",
    "desktop",
    "audio",
    "services",
    "android",
    "delivery",
    "dev",
    "storage",
)


def checks(target, scope=None, full=False):
    root = target.root
    rows = []

    def add(section, label, fn, tip, optional=False):
        if scope and scope != section:
            return
        try:
            ok = fn()
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
            ok = False
        rows.append(
            {
                "section": section,
                "check": label,
                "status": "ok" if ok else "optional" if optional else "failed",
                "hint": "" if ok else tip,
            }
        )

    def cfg():
        return config.read(target.config)

    def run(args):
        return (
            launch(
                root, cfg(), args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=25
            )
            == 0
        )

    add(
        "base",
        "native ARM64",
        lambda: platform.machine() in ("aarch64", "arm64"),
        "Use ARM64 Termux",
    )
    add("base", "configuration", cfg, "milk config show")
    add("base", "login account", lambda: account(root, cfg()["user"]), "milk user list")
    add("base", "PRoot", proot, "pkg install proot")
    add(
        "base",
        "resolver",
        lambda: "nameserver " in inside(root, "etc/resolv.conf").read_text(),
        "milk config set dns termux",
    )
    add(
        "base",
        "PAM password stack",
        lambda: all(
            inside(root, p).is_file()
            for p in ("etc/pam.d/passwd", "usr/lib/security/pam_unix.so", "usr/bin/passwd")
        ),
        "Check shadow, pambase and pam",
    )
    add(
        "base",
        "sudo",
        lambda: inside(root, "usr/bin/visudo").is_file(),
        "milk profile apply sudo",
        True,
    )
    add(
        "storage",
        "free space",
        lambda: shutil.disk_usage(BASE).free > 512 * 1024**2,
        "milk files usage",
    )
    from core.files import shared

    add(
        "storage",
        "mount policy",
        lambda: not (target.state / "share").exists() or bool(shared(target.state)),
        "milk files unmount",
    )
    add(
        "packages",
        "signature policy",
        lambda: packages.policy(root) is None,
        "Review pacman.conf and lock",
    )
    add(
        "packages",
        "keyring",
        lambda: inside(root, "etc/pacman.d/gnupg/trustdb.gpg").is_file(),
        "milk keys",
    )
    add(
        "packages",
        "transaction",
        lambda: not inside(root, "var/lib/milk/pending.json").exists(),
        "milk upgrade --resume",
    )
    add(
        "packages",
        "overlay migration",
        lambda: not inside(root, "var/lib/milk/overlay-pending.json").exists(),
        "Review the original revision, then milk upgrade --overlay --resume",
    )
    from desktop.gpu import setting
    from desktop.style import read

    add(
        "desktop",
        "appearance",
        lambda: read(target.state) and setting(target.state),
        "milk appearance",
    )
    add(
        "desktop",
        "Termux X11",
        lambda: shutil.which("termux-x11") and inside(root, "usr/bin/xdpyinfo").is_file(),
        "milk desktop install",
        True,
    )
    add(
        "desktop",
        "GLX",
        lambda: inside(root, "usr/bin/glxinfo").exists(),
        "milk profile apply graphics",
        True,
    )
    add(
        "desktop",
        "VNC",
        lambda: inside(root, "usr/bin/Xvnc").exists(),
        "milk profile apply vnc",
        True,
    )
    add(
        "audio",
        "PulseAudio tools",
        lambda: shutil.which("pulseaudio") and shutil.which("pactl"),
        "pkg install pulseaudio",
        True,
    )
    from core.services import active, definitions, listening

    add("services", "service manifest", definitions, "Review configs/services.json")
    if full and scope in (None, "services"):
        for name, row in definitions().items():
            if active(target.state / "services" / name):
                add("services", name, lambda p=row["port"]: listening(p), "milk service logs")
    add("android", "Termux", lambda: os.environ.get("PREFIX"), "Run in Termux", True)
    add(
        "android",
        "Termux API",
        lambda: shutil.which("termux-battery-status"),
        "Review Termux:API setup",
        True,
    )
    add("dev", "profiles", config.profiles, "milk profile list")
    from core.editions import manifests

    add("dev", "editions", manifests, "milk edition list")
    for tool in ("curl", "tar", "gzip", "gpgv", "ssh-keygen"):
        add(
            "delivery",
            tool,
            lambda name=tool: shutil.which(name),
            "Check Termux dependencies",
            tool == "ssh-keygen",
        )
    if full:
        add("base", "shell launch", lambda: run(["bash", "-c", ":"]), "Check guest loader")
        add("packages", "pacman -Dk", lambda: run(["pacman", "-Dk"]), "Inspect pacman.log")
    return rows


def report(target, a):
    rows = checks(target, a.scope, a.full)
    if a.report:
        print(json.dumps({"version": VERSION, "checks": rows}, ensure_ascii=False))
    else:
        for row in rows:
            print(tr(row["status"].upper()), tr(row["section"]), tr(row["check"]), tr(row["hint"]))
    return int(any(r["status"] == "failed" for r in rows))


def repair(target):
    cfg = config.read(target.config)
    path = target.root / "etc/resolv.conf"
    require(path == inside(target.root, "etc/resolv.conf") and path.is_file(), "Unsafe DNS file")
    data = resolver(cfg["dns"]).encode()
    if path.read_bytes() == data:
        return print("DNS unchanged")
    atomic(target.state / "dns.previous", path.read_bytes())
    atomic(path, data, 0o644)
    print("Previous resolver saved in the private instance state")
