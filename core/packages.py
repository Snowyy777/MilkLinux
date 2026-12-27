import hashlib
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
    require(
        not (state / "overlay-pending.json").exists(),
        "Inspect milk upgrade --overlay --resume first",
    )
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


def refresh(root, *, resume=False):
    """Save the pre-migration files before writes and pin the exact overlay on retry."""
    state = inside(root, "var/lib/milk")
    pending = state / "overlay-pending.json"
    require(
        not pending.is_symlink() and not (state / "pending.json").exists(),
        "Review pending package operations and state links",
    )
    require(state == root.resolve() / "var/lib/milk", "Unexpected state link")
    require(resume == pending.exists(), "Check Doctor before using milk upgrade --overlay --resume")
    sources = {}
    for src, dest in FILES.items():
        original = inside(root, dest)
        require(
            original == root.resolve() / dest
            and not (root / dest).is_symlink()
            and (
                not original.exists() or (original.is_file() and original.stat().st_size <= 2**20)
            ),
            "Unexpected overlay destination: " + dest,
        )
        sources[src] = hashlib.sha256((BASE / src).read_bytes()).hexdigest()
    record = {"version": VERSION, "component": "overlay", "sources": sources}
    if resume:
        require(pending.is_file() and pending.stat().st_size < 16384, "Bad migration record")
        saved = json.loads(pending.read_text())
        require(
            isinstance(saved, dict)
            and saved.get("overlay") == record
            and isinstance(saved.get("stamp"), str)
            and re.fullmatch(r"[0-9]{1,20}", saved["stamp"]),
            "Resume with the original reviewed source revision",
        )
        stamp = state / saved["stamp"]
        require(stamp.is_dir() and not stamp.is_symlink(), "Missing migration snapshot")
        # Preserve any edits made between attempts, including interrupted writes.
        snapshot = stamp / ("retry-" + str(time.time_ns()))
    else:
        stamp = snapshot = state / str(time.time_ns())
    snapshot.mkdir(mode=0o700, parents=True)
    for path in FILES.values():
        original = root / path
        if original.is_file():
            atomic(snapshot / path, original.read_bytes())
    if not resume:
        atomic(pending, json.dumps({"stamp": stamp.name, "overlay": record}))
    apply(root)
    for src, path in FILES.items():
        require(
            hashlib.sha256(inside(root, path).read_bytes()).hexdigest() == sources[src],
            "Overlay changed during migration",
        )
    atomic(stamp / "completed.json", json.dumps(record) + "\n")
    pending.unlink()
