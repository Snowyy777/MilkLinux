import argparse
import json
import platform
import sys
from pathlib import Path

from core import config, instances
from core.i18n import tr
from core.runtime import (
    VERSION,
    account,
    atomic,
    inside,
    launch,
    lock,
    require,
    resolver,
)


def parser(session_only=False):
    p = argparse.ArgumentParser(prog="milk", description=tr("MilkLinux · Termux host controller"))
    p.add_argument("--json", dest="as_json", action="store_true")
    p.add_argument("--dry-run", action="store_true", help=tr("Parse only. No state changes."))
    p.add_argument("--verbose", "-v", action="store_true")
    subs = p.add_subparsers(dest="cmd")

    def command(name):
        sub = subs.add_parser(name)
        if name not in ("help", "list", "version", "logout"):
            sub.add_argument(
                "--name",
                dest="instance",
                metavar="NAME",
                help=tr("MilkLinux installation (see milk list)"),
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
    command("completion").add_argument("shell", choices=["bash", "zsh", "fish"])
    command("menu")
    command("sessions")
    from desktop.gpu import BACKENDS

    sub = command("gpu")
    sub.add_argument("action", choices=["info", "check", "set", "bench", "vulkan"])
    sub.add_argument("backend", choices=list(BACKENDS), nargs="?")
    sub = command("audio")
    sub.add_argument("action", choices=["devices", "test", "volume", "select", "play"])
    sub.add_argument("value", nargs="?")
    sub = command("service")
    sub.add_argument(
        "action",
        choices=[
            "list",
            "status",
            "health",
            "logs",
            "start",
            "stop",
            "restart",
            "enable",
            "disable",
            "watch",
        ],
    )
    sub.add_argument("key", nargs="?")
    sub = command("repo")
    sub.add_argument("action", choices=["show", "enable", "disable"])
    sub.add_argument("channel", nargs="?", choices=["stable", "beta", "nightly"])
    sub.add_argument("url", nargs="?")
    from core.android import TOOLS

    sub = command("android")
    sub.add_argument("action", choices=["status", *TOOLS])
    sub.add_argument("value", nargs="?")
    sub.add_argument(
        "--pipe", nargs=argparse.REMAINDER, help="Feed the requested result once to a guest program"
    )
    sub = command("files")
    sub.add_argument("action", choices=["status", "mount", "unmount", "import", "export", "usage"])
    sub.add_argument("path", nargs="?")
    sub.add_argument("--to")
    sub = command("edition")
    sub.add_argument("action", choices=["list", "show", "apply"])
    sub.add_argument("edition", nargs="?")
    from core.performance import MODES as PERF

    command("performance").add_argument("mode", choices=PERF, nargs="?")
    sub = command("benchmark")
    sub.add_argument("--samples", type=int, default=5)
    sub.add_argument("--machine", action="store_true")
    sub = command("extension")
    sub.add_argument("action", choices=["check", "run"])
    sub.add_argument("manifest", type=Path)
    sub.add_argument("--sha256")
    command("control")
    from core.store import ACTIONS

    for verb in ("store", "package"):
        sub = command(verb)
        sub.add_argument("action", choices=ACTIONS)
        sub.add_argument("package", nargs="?")
        sub.add_argument("--yes", action="store_true")
    subs.choices["help"].add_argument("topic", nargs="?")

    command("link").add_argument("--bin", type=Path)
    command("auto-update").add_argument("policy", choices=("off", "daily", "status"))
    from core.health import SCOPES

    sub = command("doctor")
    sub.add_argument("--network", action="store_true")
    modes = sub.add_mutually_exclusive_group()
    for flag in ("quick", "full", "fix-dns"):
        modes.add_argument("--" + flag, action="store_true")
    sub.add_argument("--scope", choices=SCOPES)
    sub.add_argument("--report", action="store_true")
    sub = command("user")
    sub.add_argument(
        "action", choices=["add", "remove", "passwd", "groups", "list", "default", "sudo", "unsudo"]
    )
    sub.add_argument("name", nargs="?")
    sub.add_argument("groups", nargs="?")
    sub.add_argument("--password", action="store_true")
    sub = command("group")
    sub.add_argument("action", choices=["add", "remove", "list", "join", "leave"])
    sub.add_argument("name", nargs="?")
    sub.add_argument("member", nargs="?")
    command("logs").add_argument("--lines", type=int, default=30)
    sub = command("config")
    sub.add_argument("action", choices=["show", "set", "migrate"], default="show", nargs="?")
    sub.add_argument("key", nargs="?")
    sub.add_argument("value", nargs="?")
    sub = command("profile")
    sub.add_argument("action", choices=["list", "show", "apply"], default="list", nargs="?")
    sub.add_argument("name", nargs="?")
    from desktop.style import VALUES

    sub = command("appearance")
    for k, values in VALUES.items():
        sub.add_argument("--" + k, choices=values)
    from desktop import MODES

    sub = command("desktop")
    sub.add_argument("mode", choices=["install", "check", "logs", "stop", "password", *MODES])
    sub.add_argument("environment", nargs="?", default="openbox", choices=list(MODES))
    sub.add_argument("--backend", choices=["x11", "vnc"], default="x11")
    sub = command("dev")
    sub.add_argument("profile")
    sub.add_argument("--apply", action="store_true")
    sub.add_argument("--check", action="store_true")
    sub.add_argument("--task", choices=["venv", "test", "lint", "format"])
    group = sub.add_mutually_exclusive_group()
    group.add_argument("--new")
    group.add_argument("--project")
    for cmd in ("keys", "history", "update"):
        command(cmd)
    sub = command("upgrade")
    sub.add_argument("--resume", action="store_true")
    sub.add_argument("--overlay", action="store_true")
    from installer.lifecycle import register

    register(command)
    return p


def main():
    # Preserve opaque guest argv without constructing an option parser on simple launches.
    argv = sys.argv[1:]
    if argv in (["login"], ["shell"]) or (
        len(argv) > 1 and argv[0] == "run" and not argv[1].startswith("-")
    ):
        a = argparse.Namespace(cmd=argv[0], instance=None, user=None, args=argv[1:])
    else:
        p = parser(argv[:1] in (["login"], ["shell"], ["run"]))
        from cli.interface import choices, completion, menu, parse

        a = parse(p)
    if a is None:
        return
    if a.cmd == "completion":
        return completion(p, a.shell)
    if a.cmd == "menu":
        return menu(p)
    if a.cmd == "help" and a.topic:
        require(a.topic in choices(p), "Unknown help topic")
        return choices(p)[a.topic].print_help()
    cmd = a.cmd
    if cmd in (None, "help"):
        return p.print_help()
    if cmd == "version":
        return print(VERSION)
    if cmd == "list":
        return instances.list_instances()
    if cmd == "logout":
        raise ValueError("Use exit or Ctrl-D in the guest. Milk does not kill unrelated sessions.")
    if cmd == "link":
        from installer.catalog import link

        return link(a.bin)
    if cmd == "install":
        if a.interactive:
            require(sys.stdin.isatty(), "Interactive mode needs a terminal")
            a.instance = input(tr("Instance") + f" [{a.instance or 'full'}] ").strip() or a.instance
            a.user = input(tr("Account") + f" [{a.user}] ").strip() or a.user
            a.profile = input(tr("Profile") + f" [{a.profile}] ").strip() or a.profile
            a.password = a.password or input(tr("Set password? [y/N] ")).strip().lower() in (
                "y",
                "s",
            )
        require(
            not a.password or (not a.non_interactive and sys.stdin.isatty()),
            "Password requires interactive TTY",
        )
    creating = cmd in ("install", "restore")
    target = instances.select(a.instance, create=creating)
    root = target.root
    if a.instance is not None and not creating:
        require(root.is_dir(), f"Unknown installation {target.name}. Use ./milk list")
    if cmd in ("store", "package") and a.action == "gui":
        from desktop.control import control

        return control(target, "Store")
    if cmd == "control":
        from desktop.control import control

        return control(target)
    if cmd == "sessions":
        from core.session import sessions

        return sessions(target.state)
    if cmd == "logs":
        require(1 <= a.lines <= 500, "Expected 1–500 lines")
        from collections import deque

        with inside(root, "var/log/pacman.log").open(errors="replace") as log:
            return print("".join(deque(log, maxlen=a.lines)), end="")
    if cmd == "info":
        from core.runtime import guest_version

        return print(
            "MilkLinux",
            guest_version(root),
            "· CLI",
            VERSION,
            target.name,
            platform.machine(),
            "Pacman:",
            (root / "usr/bin/pacman").exists(),
        )
    pref = target.state / "update-policy"
    if cmd in ("login", "shell") and pref.is_file() and pref.read_text().strip() == "daily":
        import time

        if time.time() - pref.stat().st_mtime >= 86400:
            from core.packages import update

            with lock(state=target.state):
                update(root, config.read(target.config))
                atomic(pref, "daily")
    read_only = cmd in ("run", "login", "shell", "doctor", "info") or (
        cmd in ("profile", "config", "user", "group") and a.action in ("show", "list")
    )
    if cmd == "desktop" and a.mode not in ("install", "password"):
        read_only = True
    if cmd in ("store", "package") and a.action not in ("install", "remove", "update"):
        read_only = True
    if cmd == "audio":
        read_only = True
    if cmd == "service":
        read_only = True
    if cmd == "android" and a.action != "pick":
        read_only = True
    if cmd == "edition" and a.action != "apply":
        read_only = True
    if cmd == "benchmark":
        read_only = True
    if cmd == "doctor" and a.fix_dns:
        read_only = False
    with lock(not read_only, state=target.state):
        if cmd == "auto-update":
            if a.policy != "status":
                require(root.is_dir(), "Install first")
                atomic(pref, a.policy)
            return print(pref.read_text().strip() if pref.is_file() else "off")
        if cmd == "doctor":
            if a.quick or a.full or a.scope or a.report or a.fix_dns:
                from core.health import repair, report

                require(not a.network, "Use --network separately from shareable checks")
                return repair(target) if a.fix_dns else report(target, a)
            from core.doctor import doctor

            return doctor(a.network, root=root, config_path=target.config)
        cfg = config.read(target.config)
        if cmd == "service" or (cmd == "login" and (target.state / "services").exists()):
            from core.services import service

            if cmd == "service":
                return service(target, cfg, a.action, a.key)
            service(target, cfg, "boot")
        if cmd in ("store", "package"):
            from core.store import store

            return store(target, cfg, a)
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
            from core.files import binds

            return launch(
                root, cfg, args, user=a.user, session_state=target.state, binds=binds(target)
            )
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
        if cmd in ("user", "group"):
            from core.accounts import handle

            return handle(target, cfg, a)
        if cmd == "audio":
            from desktop.audio import audio

            return audio(target, cfg, a)
        if cmd == "repo":
            from core.repository import configure

            return configure(root, a)
        if cmd == "android":
            from core.android import bridge

            return bridge(target, cfg, a)
        if cmd == "files":
            from core.files import files

            return files(target, cfg, a)
        if cmd == "snapshot":
            from core.snapshots import snapshot

            return snapshot(target, a.action, a.id)
        if cmd == "edition":
            from core.editions import edition

            return edition(target, cfg, a)
        if cmd == "performance":
            from core.performance import set_mode

            return set_mode(target.state, a.mode)
        if cmd == "benchmark":
            from core.benchmark import report

            return report(target, cfg, a)
        if cmd == "extension":
            from core.extensions import invoke

            return invoke(target, cfg, a)
        if cmd == "gpu":
            from desktop.gpu import gpu

            return gpu(target, cfg, a)
        if cmd == "appearance":
            from desktop.style import set_style

            return set_style(target, a)
        if cmd == "desktop":
            from desktop import desktop

            return desktop(cfg, a, target=target)
        if cmd == "dev":
            from core.development import setup

            require(a.profile in config.profiles(), "Unknown profile")
            if a.new or a.task or a.check or a.project:
                from core.development import project

                if a.apply:
                    setup(root, cfg, a.profile, True)
                return project(root, cfg, a)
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
