"""Validate local metadata and compare two independent source archive invocations."""

import hashlib
import json
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from builder.build import DIST, IMAGE
from builder.sources import LOCK
from core.runtime import BASE, VERSION, require
from installer.archive import digest


def verify_files(directory, names):
    """Reject unsafe and incomplete checksum lists before reading any listed paths."""
    manifest = directory / "SHA256SUMS"
    require(not directory.is_symlink() and not manifest.is_symlink(), "Unexpected link")
    expected = set()
    for name in names:
        p = directory / name
        require(not p.is_symlink() and p.is_file(), "Expected regular artifact")
        expected.add(f"{digest(p)}  {name}")
    lines = manifest.read_text().splitlines()
    require(len(lines) == len(names) and set(lines) == expected, "Invalid checksum inventory")


def check_sources(source):
    # Call only after byte comparison with git archive HEAD.
    prefix = f"milklinux-{VERSION}"
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=BASE).decode().split("\0")[:-1]
    with TemporaryDirectory() as tmp, tarfile.open(source) as archive:
        entries = [m for m in archive if not m.isdir()]
        require(
            all(m.isfile() for m in entries)
            and sorted(m.name for m in entries) == sorted(f"{prefix}/{p}" for p in tracked),
            "Unexpected or omitted source files",
        )
        archive.extractall(tmp, filter="data")
        project = f"{tmp}/{prefix}"
        subprocess.run(
            [sys.executable, "-E", "-m", "unittest", "discover", "-s", "tests", "-q"],
            cwd=project,
            check=True,
        )
        require(
            subprocess.check_output(["./milk", "version"], cwd=project, text=True).strip()
            == VERSION,
            "Source version mismatch",
        )
    print("Source archive passed checkout-independent tests")


def main():
    packages = json.loads(LOCK.read_text())
    inventory = json.loads((DIST / "review/bom.cdx.json").read_text())
    require(
        inventory.get("bomFormat") == "CycloneDX" and inventory.get("specVersion") == "1.5",
        "Unexpected SBOM format",
    )
    require(
        digest(DIST / "review/bom.cdx.json") == digest(DIST / "bom.cdx.json"), "Staged SBOM drift"
    )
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
            row["licenses"]
            and all(lic["license"]["name"] not in ("", "UNKNOWN") for lic in row["licenses"]),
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
    candidate = DIST / "candidates" / VERSION
    files = {
        source.name,
        "REVISION",
        "packages.tsv",
        "THIRD_PARTY.tsv",
        "bom.cdx.json",
        "RELEASE.md",
    }
    require(
        {p.name for p in candidate.iterdir()} == files | {"SHA256SUMS"},
        "Unexpected candidate entries",
    )
    for f in files:
        require(digest(DIST / f) == digest(candidate / f), "Candidate drift: " + f)
    require(not candidate.parent.is_symlink(), "Candidate parent link")
    verify_files(candidate, files)
    verify_files(DIST, files | {IMAGE, "build.json"})
    check_sources(source)
    print("SBOM, declared licenses and source archive validated. No redistribution grant.")


if __name__ == "__main__":
    main()
