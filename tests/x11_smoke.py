"""Opt-in device probe on a disposable Openbox installation, without screenshots."""

import argparse
import ctypes as c
import os
import subprocess
import sys
import time
from pathlib import Path

from core import config, instances
from core.runtime import BASE, require
from desktop import reachable


def wm_name(display):
    x = c.CDLL("libX11.so")
    x.XOpenDisplay.restype = c.c_void_p
    d = c.c_void_p(x.XOpenDisplay(display.encode()))
    require(d, "Cannot open X11 display")
    x.XDefaultRootWindow.restype = c.c_ulong

    def prop(win, name):
        atom = x.XInternAtom(d, name, 0)
        typ, count, left = c.c_ulong(), c.c_ulong(), c.c_ulong()
        fmt = c.c_int()
        ptr = c.c_void_p()
        x.XGetWindowProperty(
            d,
            c.c_ulong(win),
            c.c_ulong(atom),
            0,
            1024,
            0,
            0,
            c.byref(typ),
            c.byref(fmt),
            c.byref(count),
            c.byref(left),
            c.byref(ptr),
        )
        if not ptr.value:
            return None
        try:
            if fmt.value == 32 and count.value:
                return c.c_ulong.from_address(ptr.value).value
            if fmt.value == 8:
                return c.string_at(ptr, count.value)
        finally:
            x.XFree(ptr)

    try:
        wm = prop(x.XDefaultRootWindow(d), b"_NET_SUPPORTING_WM_CHECK")
        if isinstance(wm, int) and wm:
            return prop(wm, b"_NET_WM_NAME")
    finally:
        x.XCloseDisplay(d)


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    a = parser.parse_args()
    target = instances.select(a.name)
    require(target.name not in ("full", "original"), "Use a disposable instance")
    display = config.read(target.config)["display"]
    sock = Path(os.environ["TMPDIR"]) / ".X11-unix" / ("X" + display[1:])
    require(not reachable(sock), "Select an unused display")
    cmd = [sys.executable, str(BASE / "milk"), "desktop", "--name", a.name]
    with subprocess.Popen([*cmd, "openbox"]) as proc:
        try:
            for _ in range(100):
                require(proc.poll() is None, "Session ended early")
                if reachable(sock) and wm_name(display) == b"Openbox":
                    subprocess.run(
                        [*cmd, "check"], check=True, timeout=30, stdout=subprocess.DEVNULL
                    )
                    print("Openbox verified by EWMH")
                    break
                time.sleep(0.5)
            else:
                raise ValueError("Openbox timeout")
        finally:
            if proc.poll() is None:
                subprocess.run([*cmd, "stop"], check=True, timeout=20)
                require(proc.wait(25) == 0, "Session did not exit cleanly")


if __name__ == "__main__":
    run()
