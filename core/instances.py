"""Map validated installation names to private roots and per-instance state."""

import re
from dataclasses import dataclass
from pathlib import Path

from core.i18n import tr
from core.runtime import ROOT, STATE, require

DEFAULT = "full"
ORIGINAL = "original"
PATTERN = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")


@dataclass(frozen=True)
class Instance:
    name: str
    root: Path
    state: Path

    @property
    def config(self):
        return self.state / "config.json"


def select(name=None, *, create=False):
    store = STATE / "instances"
    require(not STATE.is_symlink() and not store.is_symlink(), "Instance state symlink refused")
    if name is None:
        preferred = store / DEFAULT / "rootfs"
        name = DEFAULT if create or preferred.exists() or preferred.is_symlink() else ORIGINAL
    require(
        PATTERN.fullmatch(name),
        "Use 1–32 lowercase letters, digits, underscores or hyphens, starting with a letter or digit",
    )
    if name == ORIGINAL:
        require(not create, "original is reserved for the existing rootfs. Choose another --name.")
        instance = Instance(name, ROOT, STATE)
    else:
        state = store / name
        require(not state.is_symlink(), "Instance directory symlink refused")
        instance = Instance(name, state / "rootfs", state)
    require(
        not instance.root.is_symlink() and not instance.config.is_symlink(),
        "Instance symlink refused",
    )
    return instance


def names():
    store = STATE / "instances"
    names = [ORIGINAL]
    if store.is_dir():
        names += sorted(
            p.name
            for p in store.iterdir()
            if PATTERN.fullmatch(p.name)
            and p.name != ORIGINAL
            and p.is_dir()
            and not p.is_symlink()
        )
    return [n for n in names if select(n).root.is_dir()]


def list_instances():
    default = select().name
    rows = []
    for name in names():
        instance = select(name)
        if instance.root.is_dir():
            rows.append((name, (instance.root / "usr/bin/pacman").is_file()))
    if not rows:
        print(tr("No installations. Run ./milk install"))
        return
    print("  NAME                              PACMAN")
    for name, pacman in rows:
        print(f"{'*' if name == default else ' '} {name:<33} {'yes' if pacman else 'no'}")
    print("* default   ·   ./milk login --name NAME")
