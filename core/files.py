"""Limit managed transfers to one explicitly selected Android subdirectory."""

import os
import shutil
from pathlib import Path

from core.runtime import account, atomic, inside, require


def child(parent, name):
    require(
        name and not Path(name).is_absolute() and ".." not in Path(name).parts,
        "Use a relative path",
    )
    result = parent / name
    require(
        result != parent and result.resolve() == result and result.is_relative_to(parent),
        "Path or link outside transfer area",
    )
    return result


def shared(state):
    grant = state / "share"
    if not grant.exists():
        return
    require(not grant.is_symlink(), "Invalid mount file")
    path = child((Path.home() / "storage/shared").resolve(strict=True), grant.read_text())
    require(
        path.is_dir() and os.access(path, os.R_OK | os.X_OK) and ":" not in str(path),
        "Check Android storage permission",
    )
    return path


def binds(target):
    path = shared(target.state)
    if not path:
        return []
    require(
        inside(target.root, "mnt/shared") == target.root / "mnt/shared", "Invalid guest mountpoint"
    )
    return [str(path) + ":/mnt/shared"]


def usage(root, *, exclude=()):
    total = 0
    top = []

    def fail(e):
        raise e

    for folder, dirs, files in os.walk(root, onerror=fail):
        if Path(folder) == root:
            dirs[:] = [name for name in dirs if name not in exclude]
        for name in files:
            path = Path(folder) / name
            if path.is_symlink() or not path.is_file():
                continue
            size = path.stat().st_size
            total += size
            if len(top) < 10 or top[-1][0] < size:
                top = sorted([*top, (size, str(path.relative_to(root)))], reverse=True)[:10]
    return total, top


def files(target, cfg, a):
    grant = target.state / "share"
    if a.action == "usage":
        size, top = usage(target.root, exclude=("dev", "proc", "sys", "run", "tmp"))
        print("Used logical bytes", size, "Free", shutil.disk_usage(target.root).free)
        for n, name in top:
            print(n, repr(name))
        return
    if a.action == "unmount":
        return grant.unlink(missing_ok=True)
    if a.action == "mount":
        base = (Path.home() / "storage/shared").resolve(strict=True)
        path = child(base, a.path)
        require(
            path.is_dir() and os.access(path, os.R_OK | os.X_OK) and ":" not in str(path),
            "Select an accessible shared subdirectory",
        )
        atomic(grant, a.path)
        return print("Next shell: /mnt/shared (read/write with Android permissions)")
    directory = shared(target.state)
    if a.action == "status":
        return print("Mounted for new sessions" if directory else "No Android storage configured")
    require(directory, "First select a shared subdirectory with files mount")
    home = inside(target.root, account(target.root, cfg["user"])[3])
    src, dst = (directory, home) if a.action == "import" else (home, directory)
    src = child(src, a.path)
    dst = child(dst, a.to or src.name)
    require(
        src.is_file() and not dst.exists() and not dst.is_symlink(),
        "Select an existing file and unused destination",
    )
    require(
        shutil.disk_usage(dst.parent).free > src.stat().st_size + 16 * 1024**2,
        "Insufficient free space",
    )
    with src.open("rb") as reader, dst.open("xb") as writer:
        shutil.copyfileobj(reader, writer)
