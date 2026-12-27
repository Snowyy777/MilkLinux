"""One user-initiated operation. Never listen for commands from a guest."""

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from core.runtime import STATE, inside, launch, require

TOOLS = {
    "battery": "termux-battery-status",
    "network": "termux-wifi-connectioninfo",
    "notify": "termux-notification",
    "paste": "termux-clipboard-get",
    "copy": "termux-clipboard-set",
    "share": "termux-share",
    "pick": "termux-storage-get",
    "sensors": "termux-sensor",
    "vibrate": "termux-vibrate",
    "url": "termux-open-url",
    "device": "getprop",
}
READ = ("battery", "paste", "network", "sensors", "device")


def bridge(target, cfg, a):
    if a.action == "status":
        return print(json.dumps({k: bool(shutil.which(v)) for k, v in TOOLS.items()}))
    exe = TOOLS[a.action]
    require(
        shutil.which(exe),
        "Missing " + exe + ". Check the Termux:API add-on and Android permissions.",
    )
    require(
        not a.pipe or a.action in READ, "Only read operations can feed an explicit guest command"
    )
    value = a.value
    if a.action in ("copy", "notify", "url", "share", "pick"):
        require(
            value
            and len(value) <= 4096
            and not value.startswith("-")
            and not any(ord(c) < 32 for c in value),
            "Provide one explicit value",
        )
    args = []
    data = None
    if a.action == "device":
        data = (
            json.dumps(
                {
                    k: subprocess.check_output([exe, k], text=True, timeout=3).strip()
                    for k in ("ro.soc.model", "ro.product.cpu.abi", "ro.build.version.sdk")
                }
            )
            + "\n"
        ).encode()
    elif a.action == "url":
        url = urlsplit(value)
        require(
            url.scheme == "https" and url.hostname and not url.username and not url.password,
            "Expected HTTPS URL",
        )
        args = [value]
    elif a.action == "notify":
        args = ["--title", "MilkLinux", "--content", value]
    elif a.action == "sensors":
        args = ["-l"]
    elif a.action == "vibrate":
        args = ["-d", "120"]
    elif a.action == "copy":
        return subprocess.run([exe], input=value.encode(), timeout=10, check=True).returncode
    elif a.action in ("share", "pick"):
        require(
            value.startswith("/home/") and ".." not in Path(value).parts, "Select a guest home path"
        )
        path = inside(target.root, value)
        require(
            path.is_relative_to(target.root / "home") and path == target.root / value.lstrip("/"),
            "No file links",
        )
        if a.action == "share":
            require(path.is_file(), "Choose a regular file")
            args = [str(path)]
        else:
            require(path.parent.is_dir() and not path.exists(), "Choose an unused destination")
            with tempfile.TemporaryDirectory(dir=STATE) as tmp:
                tmpfile = Path(tmp) / "picked"
                subprocess.run([exe, str(tmpfile)], check=True, timeout=300)
                with tmpfile.open("rb") as src, path.open("xb") as dst:
                    shutil.copyfileobj(src, dst)
            return
    if data is None:
        data = subprocess.check_output([exe, *args], timeout=30)
    if a.pipe:
        return launch(target.root, cfg, a.pipe, input=data)
    print(data.decode(errors="replace"), end="")
