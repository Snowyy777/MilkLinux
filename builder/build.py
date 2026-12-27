"""Construct a new private staging tree from signed packages only."""

import json
import os
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path

from builder.sources import CACHE, LOCK, SIGNER, fetch
from core.config import DEFAULT
from core.overlay import FILES, apply
from core.runtime import BASE, STATE, VERSION, atomic, launch, require
from installer.archive import digest, extract

DIST = BASE / "dist"
IMAGE = f"milklinux-{VERSION}-aarch64.tar.gz"


def unpack(root, packages):
    root.mkdir(mode=0o700)
    for path in packages:
        extract(path, root, package=True)
    for path in (
        "dev",
        "proc",
        "sys",
        "tmp",
        "run",
        "home",
        "root",
        "var/lib/pacman",
        "etc/pacman.d/gnupg",
    ):
        (root / path).mkdir(exist_ok=True, parents=True)
    for src, dst in [("pacman.conf", "etc/pacman.conf"), ("mirrorlist", "etc/pacman.d/mirrorlist")]:
        atomic(root / dst, (BASE / "configs" / src).read_bytes(), 0o644)


def bootstrap(root, packages):
    with tempfile.TemporaryDirectory(dir=STATE) as keys:
        empty = Path(keys) / "no-hooks"
        empty.mkdir()
        binds = [
            str(empty) + ":/usr/share/libalpm/hooks",
            keys + ":/etc/pacman.d/gnupg",
            str(CACHE) + ":/mnt",
        ]

        def run(*args):
            launch(root, DEFAULT, list(args), user="root", binds=binds, check=True, timeout=600)

        run("pacman-key", "--init")
        run("pacman-key", "--populate", "archlinuxarm")
        run(
            "pacman",
            "-U",
            "--noconfirm",
            "--dbonly",
            "--noscriptlet",
            *["/mnt/" + p.name for p in packages],
        )
        run("pacman", "-Dk")
        run("update-ca-trust")
        run("ldconfig")
    for desc in root.glob("var/lib/pacman/local/*/desc"):
        lines = desc.read_text().splitlines()
        lines[lines.index("%INSTALLDATE%") + 1] = "0"
        atomic(desc, "\n".join(lines) + "\n")
    (root / "var/log/pacman.log").unlink(missing_ok=True)
    apply(root)
    atomic(root / "etc/hostname", "milklinux\n")
    atomic(root / "etc/hosts", "127.0.0.1 localhost milklinux\n::1 localhost\n")
    atomic(root / "etc/locale.conf", "LANG=C.UTF-8\n")
    atomic(root / "etc/resolv.conf", "")
    require(
        not any((root / "home").iterdir()) and not any((root / "root").iterdir()),
        "Unexpected home data",
    )
    require(not any((root / "etc/pacman.d/gnupg").iterdir()), "Unexpected key data")
    for name in (
        "etc/machine-id",
        "var/lib/dbus/machine-id",
        "root/.bash_history",
        "etc/ssh/ssh_host_rsa_key",
    ):
        require(not (root / name).exists(), f"Unexpected machine-specific file {name}")
    for row in (root / "etc/shadow").read_text().splitlines():
        require(row.split(":")[1] in ("!", "!!", "*"), "Unexpected password")


def package(root, pkgs):
    DIST.mkdir(exist_ok=True)
    tmp = DIST / (IMAGE + ".part")
    env = dict(os.environ, LC_ALL="C", TZ="UTC")
    with (
        tmp.open("wb") as out,
        subprocess.Popen(
            [
                "tar",
                "--sort=name",
                "--mtime=@0",
                "--owner=0",
                "--group=0",
                "--numeric-owner",
                "--format=gnu",
                "-C",
                str(root),
                "-cf",
                "-",
                ".",
            ],
            stdout=subprocess.PIPE,
            env=env,
        ) as tar,
    ):
        subprocess.run(["gzip", "-n", "-1"], stdin=tar.stdout, stdout=out, check=True)
        require(tar.wait() == 0, "tar failed")
    tmp.replace(DIST / IMAGE)
    atomic(
        DIST / "packages.tsv",
        "".join(
            f"{name}\t{d['version']}\t{d['repo']}\t{d['sha256sum']}\n" for name, d in pkgs.items()
        ),
    )
    atomic(
        DIST / "build.json",
        json.dumps(
            {
                "version": VERSION,
                "target": "aarch64",
                "upstream": SIGNER,
                "lock": digest(LOCK),
                "overlay": {src: digest(BASE / src) for src in FILES},
                "image_sha256": digest(DIST / IMAGE),
                "python": platform.python_version(),
                "epoch": 0,
                "tools": [
                    subprocess.check_output([tool, "--version"], text=True).splitlines()[0]
                    for tool in ["tar", "gzip", "gpgv"]
                ],
            },
            indent=2,
        )
        + "\n",
    )
    atomic(
        DIST / "SHA256SUMS",
        "".join(f"{digest(DIST / p)}  {p}\n" for p in (IMAGE, "packages.tsv", "build.json")),
    )


def main():
    os.umask(0o077)
    require(platform.machine() == "aarch64", "Native ARM64 required")
    require(shutil.disk_usage(BASE).free > 2 * 1024**3, "Need 2 GiB free")
    pkgs = json.loads(LOCK.read_text())
    paths = fetch(pkgs)
    with tempfile.TemporaryDirectory(dir=STATE) as work:
        root = Path(work) / "stage"
        print(f"Extracting {len(paths)} verified packages", flush=True)
        unpack(root, paths)
        bootstrap(root, paths)
        package(root, pkgs)


if __name__ == "__main__":
    main()
