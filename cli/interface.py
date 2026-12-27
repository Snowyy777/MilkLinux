"""Host CLI presentation. No shell interpolation and no argv logging."""

import argparse
import difflib
import json
import shlex
import subprocess
import sys

from core.runtime import BASE, require


def choices(p):
    return next(a.choices for a in p._actions if isinstance(a, argparse._SubParsersAction))


def completion(p, shell):
    names = " ".join(choices(p))
    if shell == "bash":
        print(f"complete -W '{names}' milk")
    elif shell == "zsh":
        print(f"compdef '_arguments \"1:command:({names})\"' milk")
    else:
        print(f"complete -c milk -f -n '__fish_use_subcommand' -a '{names}'")


def menu(p):
    require(sys.stdin.isatty(), "Menu needs a terminal")
    print("MilkLinux ·", " ".join(choices(p)))
    while True:
        try:
            line = input("milk › ").strip()
        except EOFError:
            return
        if line in ("quit", "exit"):
            return
        if not line:
            continue
        try:
            args = shlex.split(line)
        except ValueError as e:
            print(e)
            continue
        if not args or args[0] not in choices(p) or args[0] == "menu":
            print("Use help or exit")
            continue
        subprocess.run([sys.executable, str(BASE / "milk"), *args], check=False)


def parse(p):
    args = sys.argv[1:]
    for token in args:
        if token.startswith("-"):
            continue
        if token not in choices(p):
            suggestions = difflib.get_close_matches(token, choices(p), 1)
            if suggestions:
                p.error(f"Unknown command {token!r}. Try milk {suggestions[0]}")
        break
    a = p.parse_args(args)
    if a.verbose:
        print(f"milk · {a.cmd} · {getattr(a, 'instance', None) or 'default'}", file=sys.stderr)
    if a.dry_run:
        print(
            json.dumps(
                {
                    "command": a.cmd,
                    "instance": getattr(a, "instance", None),
                    "action": getattr(a, "action", None),
                    "executed": False,
                }
            )
        )
        return None
    if a.as_json:
        require(
            a.cmd not in ("login", "shell", "menu", "run", "control")
            and not getattr(a, "interactive", False)
            and not getattr(a, "password", False)
            and getattr(a, "action", None) != "passwd",
            "Interactive commands need a TTY",
        )
        args.remove("--json")
        result = subprocess.run(
            [sys.executable, str(BASE / "milk"), *args],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
        )
        try:
            data = json.loads(result.stdout)
        except ValueError:
            data = result.stdout.splitlines()
        print(
            json.dumps(
                {
                    "command": a.cmd,
                    "code": result.returncode,
                    "data": data,
                    "error": result.stderr.strip(),
                },
                ensure_ascii=False,
            )
        )
        raise SystemExit(result.returncode)
    return a
