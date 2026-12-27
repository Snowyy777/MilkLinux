import json
import re
import shutil
import time

from core.config import profiles
from core.overlay import FILES, apply
from core.runtime import BASE, VERSION, atomic, inside, launch, require


def policy(root):
    require(
        inside(root, "usr/bin/pacman").is_file(), "Pacman unavailable in this incomplete rootfs"
    )
    from core.repository import current

    current(root)
    for file, dest in [
        ("mirrorlist", "etc/pacman.d/mirrorlist"),
    ]:
        require(
            inside(root, dest).read_bytes() == (BASE / "configs" / file).read_bytes(),
            "Review Pacman policy drift: " + dest,
        )
    require(
        not (root / "var/lib/pacman/db.lck").exists(), "Pacman locked. Check processes and log."
    )


def keys(root, cfg):
    policy(root)
    for args in (["--init"], ["--populate", "archlinuxarm"]):
        launch(root, cfg, ["pacman-key", *args], user="root", check=True, timeout=300)


def valid_name(value):
    return isinstance(value, str) and bool(
        re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_+.-]{0,127}", value)
    )


def update(root, cfg, packages=(), resume=False):
    policy(root)
    require(all(valid_name(p) for p in packages), "Bad package name")
    require(inside(root, "etc/pacman.d/gnupg/trustdb.gpg").exists(), "Run milk keys first")
    require(shutil.disk_usage(root).free >= 512 * 1024**2, "Need 512 MiB free before update")
    state = inside(root, "var/lib/milk")
    pending = state / "pending.json"
    if resume:
        require(pending.is_file(), "No pending transaction to resume")
    if pending.exists():
        require(resume, "Unfinished update. Inspect /var/log/pacman.log then milk upgrade --resume")
        previous = json.loads(pending.read_text())
        require(
            isinstance(previous, dict) and "packages" in previous, "Invalid pending transaction"
        )
        packages = previous["packages"]
        require(
            isinstance(packages, list) and all(valid_name(p) for p in packages),
            "Unexpected pending transaction",
        )
    record = {"time": int(time.time()), "version": VERSION, "packages": list(packages)}
    atomic(pending, json.dumps(record))
    snapshot = state / str(time.time_ns())
    for name in ("etc/pacman.conf", "etc/pacman.d/mirrorlist", "etc/os-release"):
        atomic(snapshot / name, inside(root, name).read_bytes())
    with (snapshot / "packages.txt").open("wb") as f:
        launch(root, cfg, ["pacman", "-Q"], user="root", stdout=f, check=True)
    # Never leave a refreshed sync database without a full upgrade.
    launch(
        root, cfg, ["pacman", "-Syu", "--needed", "--noconfirm", *packages], user="root", check=True
    )
    launch(root, cfg, ["pacman", "-Dk"], user="root", check=True)
    atomic(snapshot / "completed.json", json.dumps(record) + "\n")
    pending.unlink()


def apply_profile(root, cfg, name):
    spec = profiles()[name]
    update(root, cfg, spec["packages"])
    env = "".join(f"export {key}={value}\n" for key, value in spec["env"].items())
    atomic(inside(root, "etc/profile.d/milk-" + name + ".sh"), env, 0o644)


def refresh(root):
    # Called from a separately authenticated source checkout.
    stamp = inside(root, "var/lib/milk") / str(time.time_ns())
    for path in FILES.values():
        original = inside(root, path)
        if original.is_file():
            atomic(stamp / path, original.read_bytes())
    apply(root)
    atomic(
        stamp / "completed.json", json.dumps({"version": VERSION, "component": "overlay"}) + "\n"
    )
