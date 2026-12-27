"""Prepare local files only. No publishing API."""

import json
import subprocess

from builder.build import DIST, IMAGE
from builder.sources import LOCK
from core.runtime import BASE, VERSION, atomic, require
from installer.archive import digest
from scripts.licenses import main as inventory

name = f"milklinux-{VERSION}-source.tar.gz"
require(
    not subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"], cwd=BASE),
    "Commit tracked changes before staging release",
)
paths = subprocess.check_output(["git", "ls-files"], cwd=BASE, text=True).splitlines()
require(
    not any(p.startswith(("rootfs/", ".local/", "dist/")) for p in paths), "Private files tracked"
)
build = json.loads((DIST / "build.json").read_text())
require(build["lock"] == digest(LOCK), "Package lock mismatch")
require(build["image_sha256"] == digest(DIST / IMAGE), "Image hash drift")
require(
    all(digest(BASE / key) == value for key, value in build["overlay"].items()), "Overlay mismatch"
)
subprocess.run(
    [
        "git",
        "archive",
        "--format=tar.gz",
        f"--prefix=milklinux-{VERSION}/",
        "-o",
        str(DIST / name),
        "HEAD",
    ],
    cwd=BASE,
    check=True,
)
inventory()
atomic(DIST / "RELEASE.md", (BASE / "docs/RELEASE.md").read_bytes())
atomic(DIST / "REVISION", subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=BASE))
atomic(
    DIST / "SHA256SUMS",
    "".join(
        f"{digest(DIST / f)}  {f}\n"
        for f in (
            IMAGE,
            "packages.tsv",
            "build.json",
            "THIRD_PARTY.tsv",
            name,
            "REVISION",
            "RELEASE.md",
        )
    ),
)
subprocess.run(["sha256sum", "-c", "SHA256SUMS"], cwd=DIST, check=True)
