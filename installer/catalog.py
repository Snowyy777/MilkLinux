"""Authenticate signed channel indexes with a separately provisioned OpenSSH trust file."""

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from core.runtime import BASE, VERSION, require

CHANNELS = ("stable", "beta", "nightly")


def authenticate(path, trust):
    require(path.is_file() and path.stat().st_size <= 1024 * 1024, "Oversized catalog")
    data = path.read_bytes()
    require(0 < len(data) <= 1024 * 1024, "Invalid signed manifest length")
    subprocess.run(
        [
            "ssh-keygen",
            "-Y",
            "verify",
            "-f",
            str(trust.resolve(strict=True)),
            "-I",
            "milklinux",
            "-n",
            "milklinux",
            "-s",
            str(path) + ".sig",
        ],
        input=data,
        check=True,
    )
    return data


def select(data, channel, version, now):
    doc = json.loads(data)
    require(channel in CHANNELS and isinstance(doc, dict), "Invalid channel")
    require(doc["schema"] == 1 and now < doc["expires"], "Expired or incompatible catalog")
    rows = doc["channels"].get(channel)
    require(channel in CHANNELS and isinstance(rows, list), "Invalid channel")
    matches = [r for r in rows if r["version"] == version] if version else rows[:1]
    require(len(matches) == 1, "Version unavailable or ambiguous")
    row = matches[0]
    require(
        row["arch"] == "aarch64" and re.fullmatch(r"0\.1\.\d+(-[a-z]+[0-9]*)?", row["version"]),
        "Incompatible base image",
    )
    require(
        re.fullmatch(r"[0-9a-f]{64}", row["sha256"])
        and re.fullmatch(r"https://[^\s]+", row["url"]),
        "Bad image metadata",
    )
    return row


def prepare(a, root):
    if a.offline:
        require(
            not (a.image or "").startswith("https://") and a.profile == "minimal" and not a.build,
            "Offline mode needs a local image and minimal profile",
        )
    if a.catalog or a.channel or a.trust:
        require(a.catalog and a.trust and not a.build, "Specify signed --catalog and --trust")
        try:
            row = select(
                authenticate(a.catalog, a.trust), a.channel or "stable", a.version, time.time()
            )
        except (KeyError, TypeError, IndexError) as e:
            raise ValueError("Malformed channel catalog") from e
        require(not a.sha256 or a.sha256 == row["sha256"], "Conflicting checksum")
        require(not a.image or not a.image.startswith("https://"), "Use catalog URL or local file")
        require(not a.offline or a.image, "Provide the offline file")
        a.image = a.image or row["url"]
        a.sha256 = row["sha256"]
        a.version = row["version"]
    else:
        require(not a.version or a.version == VERSION, "Other versions require a signed catalog")
    if a.build:
        require(
            not a.image and not root.exists(), "Build only for a new instance from local sources"
        )
        for mod in ("builder.build", "scripts.check_image"):
            subprocess.run([sys.executable, "-m", mod], cwd=BASE, check=True)


def link(directory=None):
    if directory is None:
        require("PREFIX" in os.environ, "Run inside Termux or provide --bin")
        directory = Path(os.environ["PREFIX"]) / "bin"
    dest = directory.resolve(strict=True) / "milk"
    if dest.is_symlink() and dest.resolve() == BASE / "milk":
        return print(dest)
    require(not dest.exists() and not dest.is_symlink(), "Existing command protected")
    dest.symlink_to(BASE / "milk")
    print(dest)
