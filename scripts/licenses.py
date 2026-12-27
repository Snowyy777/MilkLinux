"""List declared licenses from the exact package inputs. Does not grant rights."""

import json
import tarfile

from builder.build import DIST
from builder.sources import CACHE, LOCK
from core.runtime import atomic, require
from installer.archive import digest


def main():
    rows = ["package\tversion\tlicenses\tupstream"]
    for name, item in json.loads(LOCK.read_text()).items():
        path = CACHE / item["filename"]
        require(path.parent == CACHE and digest(path) == item["sha256sum"], "Package changed")
        with tarfile.open(path, "r|*") as archive:
            for m in archive:
                if m.name == ".PKGINFO":
                    require(m.isfile() and m.size < 2**20, "Invalid package metadata")
                    lines = archive.extractfile(m).read().decode().splitlines()
                    break
            else:
                raise ValueError("Missing metadata in " + name)
        fields = {}
        for line in lines:
            key, sep, value = line.partition(" = ")
            if sep and key in ("pkgname", "pkgver", "license", "url"):
                require(
                    "\t" not in value and not value.startswith(("=", "+", "-", "@")), "Unsafe field"
                )
                fields.setdefault(key, []).append(value)
        require(
            fields["pkgname"] == [name] and fields["pkgver"] == [item["version"]], "Wrong package"
        )
        rows.append(
            "\t".join(
                [
                    name,
                    item["version"],
                    " | ".join(fields.get("license", ["UNKNOWN"])),
                    " ".join(fields.get("url", [])),
                ]
            )
        )
    atomic(DIST / "THIRD_PARTY.tsv", "\n".join(rows) + "\n")
    print("Inventoried", len(rows) - 1, "packages")


if __name__ == "__main__":
    main()
