"""PulseAudio output only. One private Unix transport per installation."""

import os
import re
import subprocess
import time
from contextlib import contextmanager

from core.runtime import atomic, inside, launch, require
from desktop import terminate


def paths(state):
    folder = state / "audio"
    require(not folder.is_symlink(), "Unexpected audio link")
    folder.mkdir(exist_ok=True, mode=0o700)
    sock = folder / "pulse"
    cookie = folder / "cookie"
    require(
        len(os.fsencode(sock)) < 104 and not cookie.is_symlink() and not sock.is_symlink(),
        "Invalid audio path",
    )
    return sock, cookie


def host(state):
    sock, cookie = paths(state)
    return dict(os.environ, PULSE_SERVER="unix:" + str(sock), PULSE_COOKIE=str(cookie))


@contextmanager
def output(state):
    sock, cookie = paths(state)
    env = host(state)
    proc = None
    try:
        if sock.is_socket():
            subprocess.run(
                ["pactl", "info"], env=env, check=True, stdout=subprocess.DEVNULL, timeout=6
            )
        else:
            require(not sock.exists(), "Socket path occupied")
            if not cookie.exists():
                atomic(cookie, os.urandom(256))
            folder = sock.parent
            env.update(PULSE_RUNTIME_PATH=str(folder), PULSE_STATE_PATH=str(folder))
            proc = subprocess.Popen(
                [
                    "pulseaudio",
                    "-n",
                    "--daemonize=no",
                    "--use-pid-file=no",
                    "--exit-idle-time=-1",
                    "--disallow-module-loading=yes",
                    "-L",
                    "module-aaudio-sink",
                    "-L",
                    f"module-native-protocol-unix socket={sock} auth-cookie={cookie}",
                ],
                env=env,
            )
            for _ in range(60):
                if proc.poll() is not None or sock.is_socket():
                    break
                time.sleep(0.1)
            require(
                proc.poll() is None and sock.is_socket(),
                "PulseAudio could not create its output socket",
            )
        yield (
            [str(sock) + ":/tmp/milk-pulse", str(cookie) + ":/tmp/milk-cookie"],
            {"PULSE_SERVER": "unix:/tmp/milk-pulse", "PULSE_COOKIE": "/tmp/milk-cookie"},
        )
    finally:
        terminate(proc)


def audio(target, cfg, a):
    env = host(target.state)
    if a.action == "volume":
        require(a.value and a.value.isdecimal() and 0 <= int(a.value) <= 100, "Volume 0–100")
        return subprocess.run(
            ["pactl", "set-sink-volume", "@DEFAULT_SINK@", a.value + "%"], check=True, env=env
        ).returncode
    if a.action == "select":
        require(a.value and re.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.:-]*", a.value), "Invalid sink")
        return subprocess.run(
            ["pactl", "set-default-sink", a.value], env=env, check=True
        ).returncode
    with output(target.state) as (binds, extra):
        if a.action == "play":
            require(
                a.value and a.value.startswith("/home/") and inside(target.root, a.value).is_file(),
                "Select a regular guest file under /home",
            )
            return launch(
                target.root,
                cfg,
                ["mpv", "--no-config", "--no-video", "--ao=pulse", "--", a.value],
                extra=extra,
                binds=binds,
            )
        subprocess.run(["pactl", "list", "short", "sinks"], env=env, check=True)
        if a.action == "test":
            subprocess.run(
                ["pacat", "--playback", "--raw", "--channels=1", "--rate=8000", "--format=s16le"],
                env=env,
                input=bytes(3200),
                check=True,
                timeout=12,
            )
            print("Silent PCM stream accepted")
