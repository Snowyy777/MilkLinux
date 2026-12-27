"""Run an owned display and foreground session, preserving existing servers."""

import fcntl
import os
import signal
import socket
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path

from core.runtime import BASE, atomic, inside, launch, require

MODES = {
    "openbox": "desktop",
    "xfce": "xfce",
    "lxqt": "lxqt",
    "mate": "mate",
    "icewm": "icewm",
    "fluxbox": "fluxbox",
    "i3": "i3",
}


def reachable(path):
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(1)
        try:
            client.connect(str(path))
        except OSError:
            return False
        return True


def terminate(child):
    if child and child.poll() is None:
        child.terminate()
        try:
            child.wait(8)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


@contextmanager
def xserver(display, dpi, start, log=None):
    folder = Path(os.environ.get("TMPDIR", "/tmp")) / ".X11-unix"
    sock = folder / ("X" + display[1:])
    server = None
    try:
        if start and not reachable(sock):
            server = subprocess.Popen(
                ["termux-x11", display, "-nolisten", "tcp", "-dpi", str(dpi)],
                stdout=log,
                stderr=log,
            )
            for _ in range(120):
                if reachable(sock) or server.poll() is not None:
                    break
                time.sleep(0.2)
        require(reachable(sock), "Termux:X11 unavailable. Check app, display and desktop logs")
        yield folder
    finally:
        terminate(server)


def desktop(cfg, a, *, target):
    mode = a.mode
    root = target.root
    display = cfg["display"]
    state = target.state
    logfile = state / "desktop.log"
    stop = state / "desktop.stop"
    if mode == "logs":
        from collections import deque

        with logfile.open(errors="replace") as f:
            return print("".join(deque(f, 60)))
    if mode == "stop":
        return atomic(stop, "stop")
    if mode == "install":
        from core.packages import apply_profile

        apply_profile(root, cfg, MODES[a.environment])
        if a.backend == "vnc":
            apply_profile(root, cfg, "vnc")
        return
    if mode == "password":
        require(os.isatty(0), "Use a terminal")
        return launch(root, cfg, ["vncpasswd", ".milk-vncpasswd"])
    require(inside(root, "usr/bin/xdpyinfo").is_file(), "Run milk desktop install first")
    env = {"DISPLAY": display, "MILK_DPI": str(cfg["dpi"]), "MILK_RESOLUTION": cfg["resolution"]}
    from core.performance import env as performance_env

    env.update(performance_env(state))
    from desktop.style import read

    env.update({"MILK_" + k.upper(): v for k, v in read(state).items()})
    binds = []
    if mode == "check":
        with xserver(display, cfg["dpi"], False) as folder:
            return launch(
                root, cfg, ["xdpyinfo"], extra=env, binds=[str(folder) + ":/tmp/.X11-unix"]
            )
    with (state / "desktop.lock").open("a") as lease:
        fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        stop.unlink(missing_ok=True)
        require(not logfile.is_symlink(), "Refusing log symlink")
        if logfile.exists() and logfile.stat().st_size > 1024**2:
            logfile.replace(logfile.with_suffix(".log.old"))
        with logfile.open("a") as log:

            def request_stop(sig, frame):
                atomic(stop, "stop")

            old = {
                s: signal.signal(s, request_stop)
                for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)
            }
            from contextlib import ExitStack

            try:
                with ExitStack() as stack:
                    import shutil
                    import tempfile

                    tmp = stack.enter_context(tempfile.TemporaryDirectory(dir=state))
                    assets = Path(tmp) / "desktop"
                    shutil.copytree(
                        BASE / "desktop",
                        assets,
                        ignore=shutil.ignore_patterns("*.py", "__pycache__"),
                    )
                    mount = root / "opt/milk-desktop"
                    require(
                        inside(root, "opt/milk-desktop") == mount, "Unexpected desktop mount link"
                    )
                    mount.mkdir(mode=0o700, parents=True, exist_ok=True)
                    if not os.access(mount, os.R_OK):
                        mount.chmod(0o700)
                    binds.append(str(assets) + ":/opt/milk-desktop")
                    if cfg["audio"] == "pulse":
                        from desktop.audio import output

                        sockets, variables = stack.enter_context(output(state))
                        binds.extend(sockets)
                        env.update(variables)
                    if a.backend == "x11":
                        folder = stack.enter_context(xserver(display, cfg["dpi"], True, log))
                        binds.append(str(folder) + ":/tmp/.X11-unix")
                        from desktop.gpu import BACKENDS, probe, setting

                        renderer = setting(state)
                        if renderer != "auto":
                            if not probe(root, cfg, folder, renderer):
                                print("Preferred renderer unavailable. Trying Mesa software.")
                                renderer = "software"
                            env.update(BACKENDS[renderer])
                    print(
                        f"MilkLinux {mode} {display} · milk desktop stop --name {target.name}",
                        flush=True,
                    )
                    child = launch(
                        root,
                        cfg,
                        ["bash", "/opt/milk-desktop/session.sh", mode, a.backend],
                        extra=env,
                        binds=binds,
                        spawn=True,
                        stdout=log,
                        stderr=log,
                    )
                    stack.callback(terminate, child)
                    while child.poll() is None:
                        if stop.exists():
                            return 0
                        time.sleep(0.4)
                    return child.returncode
            finally:
                for sig, fn in old.items():
                    signal.signal(sig, fn)
