"""Only for a disposable test account created by the image smoke test."""

import os
import pty
import secrets
import select
import time

from core.runtime import ROOT, manage, require


def probe(root, cfg):
    require(root.resolve() != ROOT.resolve(), "Never probe the live installation")
    test = "milktest"
    secret = secrets.token_urlsafe(24).encode() + b"\n"
    pid, fd = pty.fork()
    if pid == 0:
        try:
            os._exit(manage(root, cfg, "passwd", test))
        except (OSError, ValueError):
            os._exit(1)
    deadline = time.monotonic() + 60
    received = b""
    sent = 0
    try:
        while time.monotonic() < deadline:
            if select.select([fd], [], [], 1)[0]:
                try:
                    chunk = os.read(fd, 2048)
                except OSError:
                    break
                if not chunk:
                    break
                received += chunk.lower()
                if b"password:" in received and sent < 2:
                    os.write(fd, secret)
                    received = b""
                    sent += 1
        else:
            os.kill(pid, 9)
    finally:
        os.close(fd)
        _, status = os.waitpid(pid, 0)
    require(sent == 2 and status == 0, "Interactive password test failed")
    row = next(
        line
        for line in (root / "etc/shadow").read_text().splitlines()
        if line.startswith(test + ":")
    )
    require(row.split(":")[1].startswith("$"), "No password hash recorded")
