"""Supervise a foreground guest without detaching it from its terminal."""

import fcntl
import os
import signal
import subprocess
from contextlib import contextmanager

from core.runtime import require


@contextmanager
def record(state):
    directory = state / "sessions"
    require(not directory.is_symlink(), "Refusing session symlink")
    directory.mkdir(mode=0o700, exist_ok=True)
    path = directory / str(os.getpid())
    require(not path.is_symlink(), "Session marker link refused")
    with path.open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            path.unlink(missing_ok=True)


def sessions(state):
    directory = state / "sessions"
    require(not directory.is_symlink(), "Refusing session symlink")
    for path in directory.glob("*"):
        if not path.name.isdecimal() or path.is_symlink() or not path.is_file():
            continue
        try:
            with path.open("r") as f:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(path.name, "active")
        except FileNotFoundError:
            continue


def foreground(state, argv, env):
    with record(state), subprocess.Popen(argv, env=env) as child:

        def stop(sig, frame):
            if child.poll() is None:
                child.send_signal(sig)

        handlers = {
            sig: signal.signal(sig, stop) for sig in (signal.SIGHUP, signal.SIGTERM, signal.SIGINT)
        }
        try:
            return child.wait()
        finally:
            for sig, fn in handlers.items():
                signal.signal(sig, fn)
