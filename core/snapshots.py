"""Logical host configuration snapshots. No account databases or credentials."""

import json
import re
import time

from core import config
from core.runtime import VERSION, account, atomic, inside, require, resolver
from installer.archive import digest


def snapshot(target, action, key=None):
    folder = target.state / "snapshots"
    require(not folder.is_symlink(), "Unexpected snapshot link")
    folder.mkdir(mode=0o700, exist_ok=True)
    if action == "list":
        for p in sorted(folder.glob("*.json")):
            if p.stem.isdigit() and not p.is_symlink():
                print(p.stem)
        return
    if action == "create":
        path = folder / f"{time.time_ns()}.json"
        atomic(
            path,
            json.dumps({"milk": VERSION, "settings": config.read(target.config)}, sort_keys=True),
        )
        atomic(path.with_suffix(".sha256"), digest(path))
        return print("Configuration snapshot", path.stem)
    require(key and re.fullmatch("[0-9]{16,22}", key), "Supply a snapshot id")
    path = folder / (key + ".json")
    sig = path.with_suffix(".sha256")
    require(
        not path.is_symlink() and not sig.is_symlink() and sig.read_text() == digest(path),
        "Snapshot checksum failed",
    )
    cfg = config.validate(json.loads(path.read_text())["settings"])
    if action == "verify":
        return print("OK")
    require(action == "rollback", "Unsupported action")
    account(target.root, cfg["user"])
    dns = target.root / "etc/resolv.conf"
    require(
        dns == inside(target.root, "etc/resolv.conf") and dns.is_file(), "Invalid resolver file"
    )
    data = resolver(cfg["dns"])
    old = dns.read_bytes()
    snapshot(target, "create")
    atomic(dns, data)
    try:
        config.save(cfg, target.config)
    except BaseException:
        atomic(dns, old)
        raise
