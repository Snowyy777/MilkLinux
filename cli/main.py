import argparse
import json
import platform
import sys

from core import config
from core.runtime import (
    ROOT,
    VERSION,
    account,
    atomic,
    inside,
    launch,
    lock,
    manage,
    require,
    resolver,
)


def parser(session_only=False):
    p = argparse.ArgumentParser(prog="milk", description="MilkLinux · Termux host controller")
    subs = p.add_subparsers(dest="cmd")
    for cmd in ("help", "info", "version", "logout"):
        subs.add_parser(cmd)
    for cmd in ("login", "shell", "run"):
        sub = subs.add_parser(cmd)
        sub.add_argument("-u", "--user")
        if cmd == "run":
            sub.add_argument("args", nargs=argparse.REMAINDER)
    if session_only:
        return p
    subs.add_parser("doctor").add_argument("--network", action="store_true")
    sub = subs.add_parser("user")
    sub.add_argument("action", choices=["add", "remove", "passwd", "groups"])
    sub.add_argument("name")
    sub.add_argument("groups", nargs="?")
    sub = subs.add_parser("config")
    sub.add_argument("action", choices=["show", "set", "migrate"], default="show", nargs="?")
    sub.add_argument("key", nargs="?")
    sub.add_argument("value", nargs="?")
    sub = subs.add_parser("profile")
    sub.add_argument("action", choices=["list", "show", "apply"], default="list", nargs="?")
    sub.add_argument("name", nargs="?")
    subs.add_parser("desktop").add_argument("mode", choices=["check", "openbox", "xfce", "lxqt"])
    sub = subs.add_parser("dev")
    sub.add_argument("profile")
    sub.add_argument("--apply", action="store_true")
    for cmd in ("keys", "history", "update"):
        subs.add_parser(cmd)
    sub = subs.add_parser("upgrade")
    sub.add_argument("--resume", action="store_true")
    sub.add_argument("--overlay", action="store_true")
    from installer.lifecycle import register

    register(subs)
    return p


def main():
    p = parser(sys.argv[1:2] in (["login"], ["shell"], ["run"]))
    a = p.parse_args()
    cmd = a.cmd
    if cmd in (None, "help"):
        return p.print_help()
    if cmd == "version":
        return print(VERSION)
    if cmd == "info":
        return print(
            "MilkLinux", VERSION, platform.machine(), "Pacman:", (ROOT / "usr/bin/pacman").exists()
        )
    if cmd == "logout":
        raise ValueError("Use exit or Ctrl-D in the guest. Milk does not kill unrelated sessions.")
    with lock(cmd not in ("run", "login", "shell", "doctor", "info")):
        if cmd == "doctor":
            from core.doctor import doctor

            return doctor(a.network)
        cfg = config.read()
        require(not ROOT.is_symlink(), "Rootfs symlink refused")
        if cmd in ("update", "upgrade", "keys", "history"):
            from core.packages import keys, refresh, update

            if cmd == "keys":
                return keys(ROOT, cfg)
            if cmd == "history":
                for path in sorted(inside(ROOT, "var/lib/milk").glob("*/completed.json")):
                    print(path.parent.name, path.read_text().strip())
                return
            if cmd == "upgrade" and a.overlay:
                require(not a.resume, "Choose one operation")
                account(ROOT, cfg["user"])
                refresh(ROOT)
                return config.save(cfg)
            return update(ROOT, cfg, resume=cmd == "upgrade" and a.resume)
        if cmd in ("install", "restore", "uninstall", "backup", "clean"):
            from installer.lifecycle import lifecycle

            return lifecycle(a, cfg)
        if cmd in ("run", "login", "shell"):
            args = a.args if cmd == "run" else ["/bin/bash", "--login", "-i"]
            if args[:1] == ["--"]:
                args = args[1:]
            require(args, "Provide a command")
            return launch(ROOT, cfg, args, user=a.user)
        if cmd == "config":
            if a.action == "set":
                require(
                    a.key in cfg and a.key != "schema" and a.value is not None,
                    "Expected key and value",
                )
                cfg[a.key] = int(a.value) if a.key == "dpi" else a.value
                config.validate(cfg)
                if a.key == "user":
                    account(ROOT, a.value)
                if a.key == "timezone" and a.value != "UTC":
                    require(
                        inside(ROOT, "usr/share/zoneinfo/" + a.value).is_file(),
                        "Missing timezone data",
                    )
                if a.key == "dns":
                    require((ROOT / "etc").is_dir(), "No installed tree")
                    target = ROOT / "etc/resolv.conf"
                    require(not target.is_symlink(), "Refusing DNS symlink")
                    atomic(inside(ROOT, "etc/resolv.conf"), resolver(a.value))
            if a.action != "show":
                config.save(cfg)
            return print(json.dumps(cfg, indent=2))
        if cmd == "user":
            return manage(ROOT, cfg, a.action, a.name, a.groups)
        if cmd == "desktop":
            from desktop import desktop

            return desktop(cfg, a.mode)
        if cmd == "dev":
            from core.development import setup

            require(a.profile in config.profiles(), "Unknown profile")
            return setup(ROOT, cfg, a.profile, a.apply)
        if cmd == "profile":
            profiles = config.profiles()
            if a.action == "list":
                return print(*profiles)
            require(a.name in profiles, "Unknown profile")
            if a.action == "show":
                return print(json.dumps(profiles[a.name], indent=2))
            from core.packages import apply_profile

            return apply_profile(ROOT, cfg, a.name)
        raise ValueError("Unknown command")
