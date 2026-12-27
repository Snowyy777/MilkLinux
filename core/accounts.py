import re
import sys

from core import config
from core.runtime import account, inside, launch, manage, require


def handle(target, cfg, a):
    root = target.root
    if a.action == "list":
        for row in (
            inside(root, "etc/" + ("passwd" if a.cmd == "user" else "group"))
            .read_text()
            .splitlines()
        ):
            fields = row.split(":")
            if len(fields) >= 4 and fields[2].isdigit() and 1000 <= int(fields[2]) < 60000:
                print(fields[0], fields[2], fields[5] if a.cmd == "user" else fields[3])
        return
    require(a.name and re.fullmatch("[a-z_][a-z0-9_-]{0,30}", a.name), "Invalid name")
    if a.cmd == "group":
        if a.action == "add":
            args = ["groupadd", a.name]
        else:
            rows = [
                s.split(":")
                for s in inside(root, "etc/group").read_text().splitlines()
                if s.startswith(a.name + ":")
            ]
            require(len(rows) == 1 and 1000 <= int(rows[0][2]) < 60000, "Protected group")
            if a.action == "remove":
                args = ["groupdel", a.name]
            else:
                require(a.member and int(account(root, a.member)[1]) >= 1000, "Invalid member")
                args = ["gpasswd", "-a" if a.action == "join" else "-d", a.member, a.name]
        return launch(root, cfg, args, user="root")
    if a.action == "default":
        require(int(account(root, a.name)[1]) >= 1000, "Choose a normal account")
        return config.save(dict(cfg, user=a.name), target.config)
    require(
        not a.password or (a.action == "add" and sys.stdin.isatty()),
        "Use user add NAME --password in a terminal",
    )
    result = manage(root, cfg, a.action, a.name, a.groups)
    if result == 0 and a.action == "add" and a.password:
        require(manage(root, cfg, "passwd", a.name) == 0, "Account created. Retry user passwd")
    return result
