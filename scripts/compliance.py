"""Inventory verified binary inputs. Never run downloaded packaging scripts."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

from builder.sources import CACHE, LOCK
from core.runtime import BASE, STATE, atomic, require
from installer.archive import digest, download
from scripts.licenses import main as licenses

OUT = BASE / "dist" / "review"
SOURCES = STATE / "sources"


def records():
    licenses()
    declared = {
        row[0]: row[2]
        for row in [
            line.split("\t")
            for line in (BASE / "dist/THIRD_PARTY.tsv").read_text().splitlines()[1:]
        ]
    }
    components = []
    recipes = {}
    for name, p in json.loads(LOCK.read_text()).items():
        with tarfile.open(CACHE / p["filename"], "r|*") as t:
            for m in t:
                if m.name == ".BUILDINFO":
                    require(m.isfile() and m.size < 2**20, "Bad build metadata")
                    data = dict(
                        line.split(" = ", 1)
                        for line in t.extractfile(m).read().decode().splitlines()
                        if " = " in line
                    )
                    break
            else:
                raise ValueError("Missing build record: " + name)
        base = data["pkgbase"]
        sha = data["pkgbuild_sha256sum"]
        require(
            re.fullmatch("[a-zA-Z0-9+._-]+", base)
            and base not in (".", "..")
            and re.fullmatch("[0-9a-f]{64}", sha),
            "Bad source record",
        )
        require(data["pkgname"] == name and data["pkgver"] == p["version"], "Package mismatch")
        recipes[sha] = {"base": base, "version": p["version"], "sha256": sha, "repo": p["repo"]}
        components.append(
            {
                "type": "library",
                "name": name,
                "version": p["version"],
                "bom-ref": name,
                "hashes": [{"alg": "SHA-256", "content": p["sha256sum"]}],
                "licenses": [{"license": {"name": lic}} for lic in declared[name].split(" | ")],
                "properties": [
                    {"name": "arch:pkgbuild-sha256", "value": sha},
                    {"name": "arch:repository", "value": p["repo"]},
                ],
            }
        )
    atomic(
        OUT / "bom.cdx.json",
        json.dumps(
            {
                "bomFormat": "CycloneDX",
                "specVersion": "1.5",
                "version": 1,
                "components": components,
            },
            indent=2,
        )
        + "\n",
    )
    return recipes


def recipe(entry):
    base, sha = entry["base"], entry["sha256"]
    version = quote(entry["version"].replace(":", "-"), safe="")
    urls = [
        f"https://gitlab.archlinux.org/archlinux/packaging/packages/{quote(base)}/-/raw/{version}/PKGBUILD",
        f"https://raw.githubusercontent.com/archlinuxarm/PKGBUILDs/master/{entry['repo']}/{base}/PKGBUILD",
    ]
    dest = SOURCES / sha / "PKGBUILD"
    if dest.is_file() and digest(dest) == sha:
        return "verified"
    mismatch = False
    for url in urls:
        out = subprocess.run(
            [
                "curl",
                "-q",
                "-fsSL",
                "--proto",
                "=https",
                "--max-time",
                "20",
                "--max-filesize",
                "1048576",
                "--",
                url,
            ],
            capture_output=True,
            check=False,
        )
        if out.returncode:
            continue
        if hashlib.sha256(out.stdout).hexdigest() == sha:
            atomic(dest, out.stdout)
            return "verified"
        mismatch = True
    return "mismatch" if mismatch else "unavailable"


def inputs(recipes, path):
    # A maintainer supplies reviewed upstream payload and patch hashes, including VCS exports.
    for sha, rows in json.loads(path.read_text()).items():
        require(
            sha in recipes
            and recipes[sha]["recipe"] == "verified"
            and isinstance(rows, list)
            and rows,
            "Review exact recipe first",
        )
        seen = set()
        for row in rows:
            name = row["name"]
            require(
                re.fullmatch("[A-Za-z0-9][A-Za-z0-9+_.-]{0,150}", name)
                and name not in seen
                and name != "PKGBUILD",
                "Unsafe source name",
            )
            seen.add(name)
            size = row["bytes"]
            require(
                type(size) is int and 0 < size < shutil.disk_usage(STATE).free - 1024**3,
                "Check source size",
            )
            p = download(row["url"], SOURCES / sha / name, row["sha256"], maximum=size)
            require(p.stat().st_size == size, "Wrong source size")
        recipes[sha]["payloads"] = sorted(seen)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--fetch-recipes", action="store_true")
    p.add_argument("--inputs", type=Path)
    args = p.parse_args()
    entries = records()
    if args.fetch_recipes or args.inputs:
        with ThreadPoolExecutor(2) as pool:
            for item, result in zip(entries.values(), pool.map(recipe, entries.values())):
                item["recipe"] = result
    if args.inputs:
        inputs(entries, args.inputs)
    atomic(
        OUT / "sources.json",
        json.dumps({"binary_release": False, "review_required": True, "recipes": entries}, indent=2)
        + "\n",
    )
    print(
        len(entries),
        "recipes,",
        sum(x.get("recipe") == "verified" for x in entries.values()),
        "matched. Manual rights and completeness review required.",
    )


if __name__ == "__main__":
    main()
