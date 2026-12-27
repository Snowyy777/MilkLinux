"""Resolve official, individually signed ARM packages into a reviewable lockfile."""

import base64
import json
import re
import tarfile
from concurrent.futures import ThreadPoolExecutor

from core.runtime import BASE, STATE, atomic, require
from installer.archive import download, verify

CACHE = STATE / "build"
MIRROR = "https://fl.us.mirror.archlinuxarm.org/aarch64/core/"
KEY = "https://raw.githubusercontent.com/archlinuxarm/PKGBUILDs/master/core/archlinuxarm-keyring/archlinuxarm.gpg"
KEYSHA = "6ce771e853f04a38a5b533cb33e61f877b9b06b58b6db051eb8a15d737a2332f"
SIGNER = "68B3537F39A313B3E574D06777193F152BDBE6A6"
LOCK = BASE / "builder/packages.lock.json"


def index(db):
    records = {}
    with tarfile.open(db) as t:
        for m in t:
            if m.isfile() and m.name.endswith(("/desc", "/depends")):
                require(m.size < 1024 * 1024, "Oversized metadata")
                fields = records.setdefault(m.name.split("/")[0], {})
                for section in t.extractfile(m).read().decode().strip().split("\n\n"):
                    if section:
                        k, *v = section.splitlines()
                        fields[k.strip("%")] = v
    return {r["NAME"][0]: r for r in records.values()}


def resolve(db):
    core = index(db)
    extra = index(db.with_name("extra.db"))
    pkgs = extra | core

    def plain(name):
        return re.split("[<>=]", name)[0]

    provides = {plain(p): name for name, d in pkgs.items() for p in d.get("PROVIDES", [])}
    provides["dbus-units"] = "dbus-broker-units"
    todo = [
        "filesystem",
        "bash",
        "pacman",
        "archlinuxarm-keyring",
        "ca-certificates",
        "ca-certificates-utils",
        "tzdata",
        "shadow",
        "util-linux",
        "sed",
        "findutils",
        "tar",
        "gzip",
        "diffutils",
        "which",
        "procps-ng",
        "dbus-broker-units",
    ]
    chosen = {}
    while todo:
        name = plain(todo.pop())
        if name not in pkgs:
            name = provides.get(name, name)
        if name in chosen:
            continue
        require(name in pkgs, f"Missing dependency {name}")
        d = pkgs[name]
        chosen[name] = {
            k.lower(): d[k][0]
            for k in ("FILENAME", "SHA256SUM", "PGPSIG", "VERSION", "ISIZE", "CSIZE")
        }
        chosen[name]["repo"] = "core" if name in core else "extra"
        todo.extend(d.get("DEPENDS", []))
    return chosen


def fetch(packages):
    CACHE.mkdir(exist_ok=True, parents=True)
    key = download(KEY, CACHE / "alarm.gpg", KEYSHA)
    armor = key.read_text().split("\n\n", 1)[1].split("\n=")[0]
    key = CACHE / "public.gpg"
    atomic(key, base64.b64decode(armor))

    def get(d):
        filename = d["filename"]
        require(
            re.fullmatch(r"[a-zA-Z0-9+._@:-]+\.pkg\.tar\.(xz|zst|gz)", filename), "Bad package path"
        )
        require(d["repo"] in ("core", "extra"), "Unknown repo")
        path = download(
            MIRROR.replace("/core/", "/" + d["repo"] + "/") + filename,
            CACHE / filename,
            d["sha256sum"],
        )
        sig = CACHE / (filename + ".sig")
        atomic(sig, base64.b64decode(d["pgpsig"], validate=True))
        verify(path, sig, key, SIGNER)
        return path

    with ThreadPoolExecutor(max_workers=3) as pool:
        paths = []
        for i, path in enumerate(pool.map(get, packages.values()), 1):
            paths.append(path)
            if i % 10 == 0 or i == len(packages):
                print(f"Verified packages {i}/{len(packages)}", flush=True)
        return paths


if __name__ == "__main__":
    import sys
    from pathlib import Path

    pkgs = resolve(Path(sys.argv[1]))
    print(
        len(pkgs),
        "packages",
        *(sum(int(d[k]) for d in pkgs.values()) // 1024**2 for k in ["csize", "isize"]),
        "MiB",
    )
    atomic(LOCK, json.dumps(pkgs, indent=2, sort_keys=True) + "\n")
