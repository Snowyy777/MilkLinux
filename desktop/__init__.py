"""Use only a local X11 Unix socket. Don't stop an existing user's server."""

import os
import subprocess
import time
from pathlib import Path

from core.runtime import inside, launch, require


def desktop(cfg, mode, *, root):
    display = cfg["display"]
    folder = (
        Path(os.environ["TMPDIR"]) / ".X11-unix"
        if os.environ.get("TMPDIR")
        else Path("/tmp/.X11-unix")
    )
    socket = folder / ("X" + display[1:])
    require(
        inside(root, "usr/bin/xdpyinfo").exists(), "Apply the desktop, xfce or lxqt profile first"
    )
    env = {"DISPLAY": display, "MILK_DPI": str(cfg["dpi"]), "MILK_RESOLUTION": cfg["resolution"]}
    binds = [str(folder) + ":/tmp/.X11-unix"]
    if cfg["audio"] == "pulse":
        pulse = folder.parent / "milk-pulse"
        require(pulse.is_socket(), "Provide an authorized PulseAudio socket in $TMPDIR/milk-pulse")
        binds.append(str(pulse) + ":/tmp/milk-pulse")
        env["PULSE_SERVER"] = "unix:/tmp/milk-pulse"
    server = None
    try:
        if mode != "check" and not socket.is_socket():
            server = subprocess.Popen(
                ["termux-x11", display, "-nolisten", "tcp", "-dpi", str(cfg["dpi"])]
            )
            for _ in range(60):
                if socket.is_socket() or server.poll() is not None:
                    break
                time.sleep(0.2)
        require(socket.is_socket(), "Missing Termux:X11 socket")
        command = (
            ["xdpyinfo"] if mode == "check" else ["/bin/bash", "/usr/share/milk/session.sh", mode]
        )
        return launch(root, cfg, command, extra=env, binds=binds)
    finally:
        if server and server.poll() is None:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
