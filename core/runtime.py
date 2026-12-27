"""Host-side session primitives. Never source guest configuration on the host."""

import fcntl
import ipaddress
import os
import re
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE / "rootfs"
STATE = BASE / ".local"
VERSION = "0.2.0-alpha.1"
NAME = r"[A-Za-z_][A-Za-z0-9_-]{0,31}"


def require(test, message):
    if not test:
        raise ValueError(message)


def inside(root, path):
    path = (root / path.lstrip("/")).resolve()
    require(path.is_relative_to(root.resolve()), "Path outside rootfs")
    return path


def atomic(path, data, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data.encode() if isinstance(data, str) else data)
            f.flush()
            os.fchmod(f.fileno(), mode)
            os.fsync(f.fileno())
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


@contextmanager
def lock(exclusive=True, *, state=None):
    state = STATE if state is None else state
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    require(not (state / "operation.lock").is_symlink(), "Refusing lock link")
    with (state / "operation.lock").open("a") as f:
        try:
            fcntl.flock(f, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Busy. Close sessions and finish other operations first.") from None
        yield


def account(root, name="auto"):
    require(root.is_dir() and not root.is_symlink(), "Expected a real rootfs directory")
    rows = [line.split(":") for line in inside(root, "etc/passwd").read_text().splitlines()]
    for row in rows:
        require(len(row) == 7 and row[2].isdigit() and row[3].isdigit(), "Invalid passwd")
        if (name == "auto" and int(row[2]) == 1000) or name == row[0]:
            user, _, uid, gid, _, home, shell = row
            expected_home = "/root" if user == "root" else "/home/" + user
            require(
                re.fullmatch(NAME, user)
                and home == expected_home
                and (user == "root") == (int(uid) == 0)
                and shell in ("/bin/bash", "/usr/bin/bash", "/bin/sh"),
                "Unsupported account",
            )
            require(inside(root, home).is_dir(), "Missing home")
            require(
                any(
                    r.split(":")[2:3] == [gid]
                    for r in inside(root, "etc/group").read_text().splitlines()
                ),
                "Missing primary group",
            )
            return user, uid, gid, home
    raise ValueError("Account not found. Select --user or create an account.")


def resolver(dns):
    if dns == "termux":
        lines = (
            (Path(os.environ.get("PREFIX", "/usr")) / "etc/resolv.conf").read_text().splitlines()
        )
        servers = [
            l.split()[1] for l in lines if l.startswith("nameserver ") and len(l.split()) >= 2
        ]
    else:
        servers = dns.split(",")
    require(1 <= len(servers) <= 3, "Configure 1-3 DNS addresses")
    return "".join(f"nameserver {ipaddress.ip_address(ip)}\n" for ip in servers)


def guest_version(root):
    """Read data only. Never source an installation's shell metadata."""
    path = inside(root, "etc/os-release")
    if path.is_file() and path.stat().st_size < 16384:
        lines = path.read_text(errors="replace").splitlines()
        if "ID=milklinux" in lines:
            for line in lines:
                match = re.fullmatch(r"VERSION_ID=([0-9][A-Za-z0-9._-]{0,50})", line)
                if match:
                    return match[1]
    return "unknown"


def proot():
    prefix = os.environ.get("PREFIX", "/usr")
    local = STATE / "tools" / prefix.lstrip("/")
    system = shutil.which("proot")
    if system:
        return system, {}
    require((local / "bin/proot").is_file(), "Install proot in Termux")
    return str(local / "bin/proot"), {
        "LD_LIBRARY_PATH": str(local / "lib"),
        "PROOT_LOADER": str(local / "libexec/proot/loader"),
    }


def launch(root, cfg, args, *, user=None, binds=(), extra=None, **options):
    require(root.is_dir() and not root.is_symlink(), "Expected a real rootfs directory")
    name, uid, gid, home = account(root, user or cfg["user"])
    exe, env = proot()
    locale = cfg["locale"]
    if locale == "auto":
        locale = "C.UTF-8" if inside(root, "usr/lib/locale/C.utf8").is_dir() else "C"
    env.update(
        HOME=home,
        USER=name,
        LOGNAME=name,
        SHELL="/bin/bash",
        LANG=locale,
        TZ=cfg["timezone"],
        TERM=os.environ.get("TERM", "xterm-256color"),
        PATH="/usr/local/bin:/usr/local/sbin:/usr/bin:/bin:/usr/sbin:/sbin",
        TMPDIR="/tmp",
        MILK_VERSION=guest_version(root),
        MILK_CLI_VERSION=VERSION,
    )
    if options.get("session_state"):
        from core.performance import env as settings

        env.update(settings(options["session_state"]))
    env.update(extra or {})
    argv = [
        exe,
        "--kill-on-exit",
        "-r",
        str(root),
        "-i",
        uid + ":" + gid,
        "-w",
        home,
        "-b",
        "/dev",
        "-b",
        "/proc",
    ]
    if "PREFIX" in os.environ:
        env["PROOT_TMP_DIR"] = os.environ.get("TMPDIR", os.environ["PREFIX"] + "/tmp")
        argv += ["--link2symlink", "--sysvipc"]
    for bind in binds:
        argv += ["-b", str(bind)]
    # The portable diagnostic PRoot uses a local library directory. Remove
    # loader settings before handing control to a guest program.
    script = 'unset LD_LIBRARY_PATH PROOT_LOADER PROOT_TMP_DIR; exec -- "$@"'
    argv += ["/bin/bash", "--noprofile", "--norc", "-c", script, "milk", *args]
    if options.pop("spawn", False):
        return subprocess.Popen(argv, env=env, **options)
    state = options.pop("session_state", None)
    if state is not None:
        from core.session import foreground

        return foreground(state, argv, env)
    return subprocess.run(
        argv,
        env=env,
        check=options.pop("check", False),
        **options,
    ).returncode


def manage(root, cfg, action, name, groups=None):
    require(
        re.fullmatch(NAME, name) and name != "auto" and not name.startswith("-"), "Invalid username"
    )
    if action == "add":
        require(re.fullmatch("[a-z_][a-z0-9_-]{0,30}", name), "Use lowercase names")
        require(not inside(root, "home/" + name).exists(), "Home already exists")
        cmd = ["useradd", "-m", "-U", "-s", "/bin/bash", name]
    else:
        _, uid, _, _ = account(root, name)
        require(action == "passwd" or 1000 <= int(uid) < 60000, "Protected account")
        if action == "groups":
            require(
                groups and all(re.fullmatch(NAME, g) for g in groups.split(",")), "Invalid groups"
            )
            cmd = ["usermod", "-aG", groups, name]
        elif action == "remove":
            require(name != account(root, cfg["user"])[0], "Change default user first")
            cmd = ["userdel", name]  # intentionally no -r
        else:
            require(action == "passwd" and os.isatty(0), "passwd requires a TTY")
            cmd = ["passwd", name]
    require(inside(root, "usr/bin/" + cmd[0]).is_file(), "Missing shadow tools. Incomplete rootfs.")
    return launch(root, cfg, cmd, user="root")
