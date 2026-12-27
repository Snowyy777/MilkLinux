"""Release gate. Scan the archive in place without creating a second rootfs."""

import hashlib
import json
import tarfile
from pathlib import PurePosixPath

from builder.build import DIST, IMAGE
from builder.sources import LOCK
from core.overlay import FILES
from core.runtime import BASE, require
from installer.archive import digest


def main():
    image = DIST / IMAGE
    build = json.loads((DIST / "build.json").read_text())
    packages = json.loads(LOCK.read_text())
    require(
        digest(image) == build["image_sha256"] and digest(LOCK) == build["lock"],
        "Build metadata mismatch",
    )
    expected = {f"{k}-{v['version']}": k for k, v in packages.items()}
    want = {target: digest(BASE / src) for src, target in FILES.items()}
    manifest = "".join(
        f"{k}\t{v['version']}\t{v['repo']}\t{v['sha256sum']}\n" for k, v in packages.items()
    )
    require((DIST / "packages.tsv").read_text() == manifest, "Wrong manifest")
    prohibited = (
        "root/",
        "home/",
        "run/",
        "tmp/",
        "var/tmp/",
        "etc/pacman.d/gnupg/",
        "var/cache/pacman/pkg/",
    )
    checked = set()
    accounts = set()
    with tarfile.open(image, "r|gz") as archive:
        for member in archive:
            path = PurePosixPath(member.name)
            name = str(path)
            require(not path.is_absolute() and ".." not in path.parts, "Unexpected path")
            require(
                not name.startswith(prohibited)
                and not name.startswith("etc/ssh/ssh_host_")
                and name not in ("etc/machine-id", "var/lib/dbus/machine-id")
                and not any(p in path.parts for p in (".git", ".aws", ".ssh", ".gnupg", ".netrc")),
                f"Review sensitive path {name}",
            )
            require(
                member.uid == 0 and member.gid == 0 and member.mtime == 0, "Unnormalized metadata"
            )
            if name in want:
                require(
                    member.isfile()
                    and hashlib.sha256(archive.extractfile(member).read()).hexdigest()
                    == want[name],
                    f"Wrong overlay {name}",
                )
                checked.add(name)
            if name in ("etc/shadow", "etc/passwd", "etc/resolv.conf"):
                content = archive.extractfile(member).read().decode()
                if name == "etc/resolv.conf":
                    require(not content.strip(), "DNS must be local to installation")
                else:
                    rows = [s.split(":") for s in content.splitlines()]
                    require(len(rows) == 1 and rows[0][0] == "root", "Unexpected accounts")
                    require(
                        rows[0][1]
                        in (("!", "!!", "*") if name == "etc/shadow" else ("x", "!", "*")),
                        "Unexpected credential",
                    )
                    accounts.add(name)
            if path.parent.parent == PurePosixPath("var/lib/pacman/local") and path.name == "desc":
                require(path.parent.name in expected, "Unexpected package " + path.parent.name)
                del expected[path.parent.name]
    require(
        not expected and len(checked) == len(want) and len(accounts) == 2,
        "Missing files or packages",
    )
    print(f"Archive checks passed for {len(checked)} overlays and {len(packages)} package records")


if __name__ == "__main__":
    main()
