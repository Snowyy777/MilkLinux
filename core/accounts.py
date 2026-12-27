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
    rule = root / "etc/sudoers.d" / ("milk-" + a.name)
    if a.action in ("sudo", "unsudo"):
        require(1000 <= int(account(root, a.name)[1]) < 60000, "Select an ordinary account")
        require(
            rule == inside(root, rule.relative_to(root).as_posix()) and not rule.is_symlink(),
            "Invalid sudoers path",
        )
        text = f"{a.name} ALL=(ALL:ALL) PASSWD: ALL\n"
        if a.action == "unsudo":
            require(rule.read_text() == text, "Only managed rules can be removed")
            rule.unlink()
            return
        require(
            any(
                line.startswith(a.name + ":$")
                for line in inside(root, "etc/shadow").read_text().splitlines()
            ),
            "Set a password first",
        )
        require(
            inside(root, "usr/bin/visudo").is_file()
            and "@includedir /etc/sudoers.d"
            in inside(root, "etc/sudoers").read_text().splitlines(),
            "Install sudo and check includedir",
        )
        import os

        with rule.open("x") as f:
            os.fchmod(f.fileno(), 0o440)
            f.write(text)
        try:
            launch(root, cfg, ["visudo", "-cf", "/etc/sudoers"], user="root", check=True)
        except BaseException:
            rule.unlink()
            raise
        return
    if a.action in ("add", "remove"):
        require(
            not rule.exists() and not rule.is_symlink(),
            "Review sudo privileges or use user unsudo first",
        )
    if a.action == "add":
        require(not (root / "home").is_symlink(), "Home directory link refused")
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
