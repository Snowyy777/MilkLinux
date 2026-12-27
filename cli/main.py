import argparse
import json
import platform
import sys

from core import config, instances
from core.runtime import (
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

    def command(name):
        sub = subs.add_parser(name)
        if name not in ("help", "list", "version", "logout"):
            sub.add_argument(
                "--name",
                dest="instance",
                metavar="NAME",
                help="MilkLinux installation (see milk list)",
            )
        return sub

    for cmd in ("help", "info", "version", "logout", "list"):
        command(cmd)
    for cmd in ("login", "shell", "run"):
        sub = command(cmd)
        sub.add_argument("-u", "--user")
        if cmd == "run":
            sub.add_argument("args", nargs=argparse.REMAINDER)
    if session_only:
        return p
    command("doctor").add_argument("--network", action="store_true")
    sub = command("user")
    sub.add_argument("action", choices=["add", "remove", "passwd", "groups"])
    sub.add_argument("name")
    sub.add_argument("groups", nargs="?")
    sub = command("config")
    sub.add_argument("action", choices=["show", "set", "migrate"], default="show", nargs="?")
    sub.add_argument("key", nargs="?")
    sub.add_argument("value", nargs="?")
    sub = command("profile")
    sub.add_argument("action", choices=["list", "show", "apply"], default="list", nargs="?")
    sub.add_argument("name", nargs="?")
    command("desktop").add_argument("mode", choices=["check", "openbox", "xfce", "lxqt"])
    sub = command("dev")
    sub.add_argument("profile")
    sub.add_argument("--apply", action="store_true")
    for cmd in ("keys", "history", "update"):
        command(cmd)
    sub = command("upgrade")
    sub.add_argument("--resume", action="store_true")
    sub.add_argument("--overlay", action="store_true")
    from installer.lifecycle import register

    register(command)
    return p


def main():
    p = parser(sys.argv[1:2] in (["login"], ["shell"], ["run"]))
    a = p.parse_args()
    cmd = a.cmd
    if cmd in (None, "help"):
        return p.print_help()
    if cmd == "version":
        return print(VERSION)
    if cmd == "list":
        return instances.list_instances()
    if cmd == "logout":
        raise ValueError("Use exit or Ctrl-D in the guest. Milk does not kill unrelated sessions.")
    creating = cmd in ("install", "restore")
    target = instances.select(a.instance, create=creating)
    root = target.root
    if a.instance is not None and not creating:
        require(root.is_dir(), f"Unknown installation {target.name}. Use ./milk list")
    if cmd == "info":
        return print(
            "MilkLinux",
            VERSION,
            target.name,
            platform.machine(),
            "Pacman:",
            (root / "usr/bin/pacman").exists(),
        )
    with lock(cmd not in ("run", "login", "shell", "doctor", "info"), state=target.state):
        if cmd == "doctor":
            from core.doctor import doctor

            return doctor(a.network, root=root, config_path=target.config)
        cfg = config.read(target.config)
        if cmd in ("update", "upgrade", "keys", "history"):
            from core.packages import keys, refresh, update

            if cmd == "keys":
                return keys(root, cfg)
            if cmd == "history":
                for path in sorted(inside(root, "var/lib/milk").glob("*/completed.json")):
                    print(path.parent.name, path.read_text().strip())
                return
            if cmd == "upgrade" and a.overlay:
                require(not a.resume, "Choose one operation")
                account(root, cfg["user"])
                refresh(root)
                return config.save(cfg, target.config)
            return update(root, cfg, resume=cmd == "upgrade" and a.resume)
        if cmd in ("install", "restore", "uninstall", "backup", "clean"):
            from installer.lifecycle import lifecycle

            return lifecycle(a, cfg, target)
        if cmd in ("run", "login", "shell"):
            args = a.args if cmd == "run" else ["/bin/bash", "--login", "-i"]
            if args[:1] == ["--"]:
                args = args[1:]
            require(args, "Provide a command")
            return launch(root, cfg, args, user=a.user)
        if cmd == "config":
            if a.action == "set":
                require(
                    a.key in cfg and a.key != "schema" and a.value is not None,
                    "Expected key and value",
                )
                cfg[a.key] = int(a.value) if a.key == "dpi" else a.value
                config.validate(cfg)
                if a.key == "user":
                    account(root, a.value)
                if a.key == "timezone" and a.value != "UTC":
                    require(
                        inside(root, "usr/share/zoneinfo/" + a.value).is_file(),
                        "Missing timezone data",
                    )
                if a.key == "dns":
                    require((root / "etc").is_dir(), "No installed tree")
                    dns_path = root / "etc/resolv.conf"
                    require(not dns_path.is_symlink(), "Refusing DNS symlink")
                    atomic(inside(root, "etc/resolv.conf"), resolver(a.value))
            if a.action != "show":
                config.save(cfg, target.config)
            return print(json.dumps(cfg, indent=2))
        if cmd == "user":
            return manage(root, cfg, a.action, a.name, a.groups)
        if cmd == "desktop":
            from desktop import desktop

            return desktop(cfg, a.mode, root=root)
        if cmd == "dev":
            from core.development import setup

            require(a.profile in config.profiles(), "Unknown profile")
            return setup(root, cfg, a.profile, a.apply)
        if cmd == "profile":
            profiles = config.profiles()
            if a.action == "list":
                return print(*profiles)
            require(a.name in profiles, "Unknown profile")
            if a.action == "show":
                return print(json.dumps(profiles[a.name], indent=2))
            from core.packages import apply_profile

            return apply_profile(root, cfg, a.name)
        raise ValueError("Unknown command")
