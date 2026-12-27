import platform
import re
import shutil
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path

from core import config
from core.runtime import (
    ROOT,
    STATE,
    VERSION,
    account,
    atomic,
    inside,
    launch,
    manage,
    proot,
    require,
    resolver,
)
from installer.archive import digest, download, extract, verify


def register(sub):
    for name in ("install", "restore"):
        p = sub.add_parser(name)
        p.add_argument("image")
        p.add_argument("--sha256", required=True)
        p.add_argument("--signature", type=Path)
        p.add_argument("--keyring", type=Path)
        if name == "install":
            p.add_argument("--name", default="milk")
            p.add_argument("--profile", default="minimal")
    sub.add_parser("backup")
    sub.add_parser("uninstall").add_argument("--deactivate", action="store_true")
    sub.add_parser("clean").add_argument("--apply", action="store_true")


def preflight(root):
    require(platform.machine() == "aarch64", "Only native ARM64 supported")
    proot()
    require(shutil.disk_usage(root.parent).free >= 2 * 1024**3, "Need 2 GiB free")
    require(shutil.which("curl") and shutil.which("gpgv"), "Need curl and gpgv")


def install(a, cfg, root=ROOT):
    require(re.fullmatch("[a-f0-9]{64}", a.sha256), "Invalid SHA-256")
    if root.exists() or root.is_symlink():
        require(
            not root.is_symlink()
            and (root / ".milk-image").is_file()
            and (root / ".milk-image").read_text().strip() == a.sha256
            and a.cmd == "install",
            "Existing rootfs protected. Use a separate checkout.",
        )
        account(root, a.name)
        return print("Image already installed. Use milk profile apply to change profiles.")
    if a.cmd == "install":
        require(
            re.fullmatch("[a-z_][a-z0-9_-]{0,30}", a.name) and a.name not in ("root", "auto"),
            "Select a lowercase user name",
        )
        require(a.profile in config.profiles(), "Unknown profile")
    preflight(root)
    if a.image.startswith("https://"):
        image = download(a.image, STATE / (a.sha256 + ".tar.gz"), a.sha256)
    else:
        image = Path(a.image).resolve(strict=True)
    require(image.is_file() and digest(image) == a.sha256, "Invalid image checksum")
    sig = a.signature or Path(str(image) + ".sig")
    if sig.exists() or a.signature or a.keyring:
        require(a.keyring and sig.is_file(), "Provide both signature and trusted keyring")
        verify(image, sig, a.keyring)
    with tempfile.TemporaryDirectory(prefix=".milk-install-", dir=root.parent) as work:
        stage = Path(work) / "tree"
        stage.mkdir(mode=0o700)
        try:
            extract(image, stage)
        except tarfile.TarError as e:
            raise ValueError(f"Invalid archive: {e}") from e
        require(
            (stage / "etc/os-release").is_file()
            and "ID=milklinux" in inside(stage, "etc/os-release").read_text().splitlines(),
            "Not a MilkLinux image",
        )
        if a.cmd == "install":
            from core.packages import apply_profile, keys

            require(
                f"VERSION_ID={VERSION}" in (stage / "etc/os-release").read_text().splitlines(),
                "Incompatible image version",
            )
            atomic(inside(stage, "etc/resolv.conf"), resolver(cfg["dns"]))
            from core.overlay import apply

            apply(stage)
            launch(stage, cfg, ["systemd-sysusers"], user="root", check=True, timeout=180)
            skel = inside(stage, "etc/skel/.bashrc")
            if skel.exists():
                rc = skel.read_text()
                rc = "\n".join(line for line in rc.splitlines() if not line.startswith("PS1="))
                atomic(skel, rc + "\n")
            keys(stage, cfg)
            require(manage(stage, cfg, "add", a.name) == 0, "Could not create user")
            account(stage, a.name)
            if a.profile != "minimal":
                apply_profile(stage, cfg, a.profile)
            atomic(stage / ".milk-image", a.sha256 + "\n")
            cfg = dict(cfg, user=a.name)
        else:
            account(stage, cfg["user"])
        launch(stage, cfg, ["/bin/bash", "-c", ":"], check=True, timeout=20)
        require(not root.exists() and not root.is_symlink(), "Target appeared during installation")
        stage.rename(root)
        if a.cmd == "install":
            config.save(cfg)
    print("Ready. Use milk login.")


def backup(root=ROOT):
    require(root.is_dir() and not root.is_symlink(), "No rootfs")
    size = sum(p.lstat().st_size for p in root.rglob("*") if not p.is_symlink())
    require(shutil.disk_usage(STATE).free > size + 256 * 1024**2, "Insufficient backup space")
    target = STATE / f"private-{time.time_ns()}.tar.gz"
    with target.open("xb") as f:
        subprocess.run(
            [
                "tar",
                "-C",
                str(root),
                "--exclude=./tmp/*",
                "--exclude=./run/*",
                "--exclude=./dev/*",
                "--exclude=./proc/*",
                "-czf",
                "-",
                ".",
            ],
            stdout=f,
            check=True,
        )
    print("Private, unencrypted:", target, digest(target))


def lifecycle(a, cfg):
    if a.cmd in ("install", "restore"):
        return install(a, cfg)
    if a.cmd == "backup":
        return backup()
    if a.cmd == "uninstall":
        require(
            a.deactivate and ROOT.is_dir() and not ROOT.is_symlink(),
            "Use --deactivate to retain all data",
        )
        dest = STATE / f"deactivated-{time.time_ns()}"
        ROOT.rename(dest)
        return print("Data retained at", dest)
    cache = inside(ROOT, "var/cache/pacman/pkg")
    files = [p for p in cache.glob("*.pkg.tar.*") if p.is_file() and not p.is_symlink()]
    print(len(files), "cached package files", sum(p.stat().st_size for p in files), "bytes")
    if a.apply:
        require(not (ROOT / "var/lib/pacman/db.lck").exists(), "Pacman busy")
        for p in files:
            p.unlink()
