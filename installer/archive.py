"""Unpack only into private, freshly-created workspaces."""

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import PurePosixPath

from core.runtime import require


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def download(url, path, sha, *, maximum=None, progress=False):
    require(
        re.fullmatch(r"https://[^\s]+", url) and re.fullmatch("[a-f0-9]{64}", sha),
        "Expected HTTPS and SHA256",
    )
    require(not path.is_symlink(), "Download symlink refused")
    if maximum is not None:
        require(type(maximum) is int and maximum > 0, "Invalid size limit")
    if path.exists() and digest(path) == sha:
        return path
    part = path.with_suffix(path.suffix + ".part")
    require(not part.is_symlink(), "Partial download symlink refused")
    if part.is_file() and digest(part) == sha:
        part.replace(path)
        return path
    subprocess.run(
        [
            "curl",
            "-q",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "-fSL",
            "--progress-bar" if progress and sys.stderr.isatty() else "--silent",
            *(["--max-filesize", str(maximum)] if maximum else []),
            "--globoff",
            "--retry",
            "3",
            "--connect-timeout",
            "20",
            "--max-time",
            "900",
            "-C",
            "-",
            "-o",
            str(part),
            "--",
            url,
        ],
        check=True,
    )
    if digest(part) != sha:
        part.unlink()
        raise ValueError("SHA256 mismatch")
    part.replace(path)
    return path


def verify(path, sig, keyring, signer=None):
    result = subprocess.run(
        [
            "gpgv",
            "--status-fd",
            "1",
            "--keyring",
            str(keyring.resolve()),
            str(sig.resolve()),
            str(path.resolve()),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    require(
        result.returncode == 0 and (not signer or "VALIDSIG " + signer + " " in result.stdout),
        f"Invalid signature: {path.name}",
    )


def extract(path, root, package=False, limit=None):
    """No writes through links. Convert guest absolute symlinks to relative ones."""
    root = root.resolve()
    remaining = limit if limit is not None else shutil.disk_usage(root).free - 256 * 1024**2
    dirs = set()
    links = []
    with tarfile.open(path, "r:*") as tar:
        for i, member in enumerate(tar):
            require(i < 400000 and len(member.name) < 4096, "Too many entries or long paths")
            name = PurePosixPath(member.name)
            require(not name.is_absolute() and ".." not in name.parts, "Unsafe archive path")
            if name == PurePosixPath("."):
                require(member.isdir(), "Invalid root")
                continue
            if package and name.parts[0].startswith("."):
                continue
            target = root / name
            parent = root
            for part in name.parts[:-1]:
                parent /= part
                if parent not in dirs:
                    require(not parent.is_symlink(), "Archive parent symlink")
                    parent.mkdir(exist_ok=True)
                    dirs.add(parent)
            require(not target.is_symlink(), "Duplicate archive link")
            if member.isdir():
                target.mkdir(exist_ok=True)
                if name.parts[0] == "usr":
                    target.chmod(0o755)
                dirs.add(target)
                continue
            require(not target.exists(), f"Duplicate file {name}")
            if member.issym():
                link = member.linkname
                if link.startswith("/"):
                    link = os.path.relpath(root / link.lstrip("/"), target.parent)
                require(
                    (target.parent / link).resolve().is_relative_to(root), f"Link escape {name}"
                )
                target.symlink_to(link)
                links.append(target)
                continue
            if member.islnk():
                src = PurePosixPath(member.linkname)
                require(
                    not src.is_absolute()
                    and ".." not in src.parts
                    and (root / src).resolve().is_relative_to(root)
                    and (root / src).is_file(),
                    "Bad hardlink",
                )
                stream = (root / src).open("rb")
                size = (root / src).stat().st_size
            else:
                require(member.isfile() and not member.sparse, f"Unsupported member {name}")
                stream = tar.extractfile(member)
                size = member.size
            remaining -= size
            with stream:
                require(size >= 0 and remaining >= 0, "Archive exceeds available space")
                with target.open("xb") as out:
                    shutil.copyfileobj(stream, out)
                target.chmod(0o700 if member.mode & 0o111 else 0o600)
    for link in links:
        require(link.resolve().is_relative_to(root), "Indirect symlink escape")
