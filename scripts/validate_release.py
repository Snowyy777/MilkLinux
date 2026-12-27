"""Validate local metadata and compare two independent source archive invocations."""

import hashlib
import json
import subprocess

from builder.build import DIST
from builder.sources import LOCK
from core.runtime import BASE, VERSION, require
from installer.archive import digest


def main():
    packages = json.loads(LOCK.read_text())
    inventory = json.loads((DIST / "review/bom.cdx.json").read_text())
    rows = inventory["components"]
    require(
        len(rows) == len(packages) and {x["name"] for x in rows} == set(packages), "Incomplete SBOM"
    )
    for row in rows:
        item = packages[row["name"]]
        require(
            row["version"] == item["version"] and row["hashes"][0]["content"] == item["sha256sum"],
            "Incorrect package metadata",
        )
        require(
            all(lic["license"]["name"] not in ("", "UNKNOWN") for lic in row["licenses"]),
            "Undeclared license",
        )
    expected = subprocess.check_output(
        ["git", "archive", "--format=tar.gz", f"--prefix=milklinux-{VERSION}/", "HEAD"], cwd=BASE
    )
    source = DIST / f"milklinux-{VERSION}-source.tar.gz"
    require(digest(source) == hashlib.sha256(expected).hexdigest(), "Source archive drift")
    require(
        (DIST / "REVISION").read_text().strip()
        == subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, cwd=BASE).strip(),
        "Stale source",
    )
    print("SBOM, declared licenses and source archive validated. No redistribution grant.")


if __name__ == "__main__":
    main()
