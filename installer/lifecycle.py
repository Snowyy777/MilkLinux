import platform
import re
import shutil
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path

from core import config
from core.i18n import tr
from core.runtime import (
    BASE,
    ROOT,
    STATE,
    VERSION,
    account,
    atomic,
    guest_version,
    inside,
    launch,
    manage,
    proot,
    require,
    resolver,
)
from installer.archive import digest, download, extract, verify


def register(command):
    for name in ("install", "restore"):
        p = command(name)
        if name == "install":
            p.add_argument("image", nargs="?", help="Default: matching ARM64 image in dist/")
        else:
            p.add_argument("image")
        p.add_argument("--sha256", required=name == "restore")
        p.add_argument("--signature", type=Path)
        p.add_argument("--keyring", type=Path)
        if name == "install":
            p.add_argument("--user", "-u", default="milk", help="Initial Linux account")
            p.add_argument("--profile", default="minimal")
            p.add_argument("--edition")
            for flag in ("offline", "build", "password"):
                p.add_argument("--" + flag, action="store_true")
            prompt = p.add_mutually_exclusive_group()
            prompt.add_argument("--interactive", action="store_true")
            prompt.add_argument("--non-interactive", action="store_true")
            p.add_argument("--catalog", type=Path)
            p.add_argument("--trust", type=Path)
            p.add_argument("--channel", choices=("stable", "beta", "nightly"))
            p.add_argument("--version")
    p = command("backup")
    p.add_argument("--scope", choices=["full", "home", "config"], default="full")
    p.add_argument("--estimate", action="store_true")
    p.add_argument("--exclude-cache", action="store_true")
    p.add_argument("--verify", type=Path)
    p = command("snapshot")
    p.add_argument("action", choices=["list", "create", "verify", "rollback"])
    p.add_argument("id", nargs="?")
    command("uninstall").add_argument("--deactivate", action="store_true")
    command("clean").add_argument("--apply", action="store_true")


def preflight(root):
    require(platform.machine() == "aarch64", "Only native ARM64 supported")
    proot()
    require(shutil.disk_usage(root.parent).free >= 2 * 1024**3, "Need 2 GiB free")
    require(shutil.which("gpgv"), "Need gpgv")


def resolve_image(a):
    dist = BASE / "dist"
    image = dist / f"milklinux-{VERSION}-aarch64.tar.gz"
    if a.image is None:
        require(
            not dist.is_symlink() and image.is_file() and not image.is_symlink(),
            f"Missing local release image: {image}",
        )
        a.image = str(image)
    if a.image.startswith("https://") or Path(a.image).resolve() != image:
        require(a.sha256, "Provide --sha256 for external images")
        return
    manifest = dist / "SHA256SUMS"
    require(manifest.is_file() and not manifest.is_symlink(), "Expected dist/SHA256SUMS")
    matches = []
    for line in manifest.read_text().splitlines():
        match = re.fullmatch(r"([a-fA-F0-9]{64}) [ *](.+)", line)
        if match and match[2] == image.name:
            matches.append(match[1].lower())
    require(len(matches) == 1, f"Expected one SHA-256 entry for {image.name} in dist/SHA256SUMS")
    require(a.sha256 is None or a.sha256 == matches[0], "Explicit SHA-256 disagrees with manifest")
    a.sha256 = matches[0]


def installed_digest(root):
    marker = root / ".milk-image"
    require(
        root.is_dir()
        and not root.is_symlink()
        and not marker.is_symlink()
        and marker.is_file()
        and marker.stat().st_size <= 65,
        "Unrecognized installation. Existing files protected.",
    )
    sha = marker.read_text().strip()
    require(re.fullmatch("[a-f0-9]{64}", sha), "Invalid installation marker")
    return sha


def install(a, cfg, root, *, config_path=None):
    require(re.fullmatch("[a-f0-9]{64}", a.sha256), "Invalid SHA-256")
    already_installed = root.exists() or root.is_symlink()
    if already_installed:
        require(
            installed_digest(root) == a.sha256 and getattr(a, "cmd", None) == "install",
            "Installation already exists with different contents. Choose a different --name.",
        )
    if a.cmd == "install":
        require(
            re.fullmatch("[a-z_][a-z0-9_-]{0,30}", a.user) and a.user not in ("root", "auto"),
            "Select a lowercase user name",
        )
        require(a.profile in config.profiles(), "Unknown profile")
    if not already_installed:
        preflight(root)
    if a.image.startswith("https://"):
        image = download(a.image, root.parent / (a.sha256 + ".tar.gz"), a.sha256, progress=True)
    else:
        image = Path(a.image).resolve(strict=True)
    print(tr("Checking SHA-256 for") + f" {image.name}...", flush=True)
    require(image.is_file() and digest(image) == a.sha256, "Invalid image checksum")
    sig = a.signature or Path(str(image) + ".sig")
    if sig.exists() or a.signature or a.keyring:
        require(a.keyring and sig.is_file(), "Provide both signature and trusted keyring")
        verify(image, sig, a.keyring)
    if already_installed:
        account(root, cfg["user"])
        return print(tr("Image already installed. Existing users and files preserved."))
    print(tr("Verified. Extracting rootfs..."), flush=True)
    with tempfile.TemporaryDirectory(
        prefix=".milk-install-", dir=STATE if config_path else root.parent
    ) as work:
        stage = Path(work) / "tree"
        stage.mkdir(mode=0o700)
        try:
            extract(image, stage)
        except tarfile.TarError as e:
            raise ValueError(f"Invalid archive: {e}") from e
        require(
            (stage / "etc/os-release").is_file()
            and "ID=milklinux" in inside(stage, "etc/os-release").read_text().splitlines(),
            "Not a MilkLinux image",
        )
        if a.cmd == "install":
            from core.packages import apply_profile, keys

            require(
                "VERSION_ID=" + (getattr(a, "version", None) or VERSION)
                in (stage / "etc/os-release").read_text().splitlines(),
                "Incompatible image version",
            )
            atomic(inside(stage, "etc/resolv.conf"), resolver(cfg["dns"]))
            from core.overlay import apply

            print(tr("Configuring system, keys and user..."), flush=True)
            if (getattr(a, "version", None) or VERSION) == VERSION:
                apply(stage)
            launch(stage, cfg, ["systemd-sysusers"], user="root", check=True, timeout=180)
            skel = inside(stage, "etc/skel/.bashrc")
            if skel.exists():
                rc = skel.read_text()
                rc = "\n".join(line for line in rc.splitlines() if not line.startswith("PS1="))
                atomic(skel, rc + "\n")
            keys(stage, cfg)
            require(manage(stage, cfg, "add", a.user) == 0, "Could not create user")
            account(stage, a.user)
            if getattr(a, "password", False):
                require(manage(stage, cfg, "passwd", a.user) == 0, "Password setup failed")
            if getattr(a, "edition", None):
                from core.editions import apply as apply_edition

                apply_edition(stage, cfg, a.edition)
            if a.profile != "minimal":
                apply_profile(stage, cfg, a.profile)
            atomic(stage / ".milk-image", a.sha256 + "\n")
            cfg = dict(cfg, user=a.user)
        else:
            account(stage, cfg["user"])
        launch(stage, cfg, ["/bin/bash", "-c", ":"], check=True, timeout=20)
        require(not root.exists() and not root.is_symlink(), "Target appeared during installation")
        stage.rename(root)
        if a.cmd == "install" and config_path is not None:
            config.save(cfg, config_path)
            if getattr(a, "edition", None):
                from core.editions import defaults

                defaults(config_path.parent, a.edition)


def backup(
    root=ROOT, *, state=None, scope="full", estimate=False, exclude_cache=False, verify_file=None
):
    state = STATE if state is None else state
    if verify_file:
        path = verify_file.resolve(strict=True)
        require(
            path.parent == state.resolve()
            and re.fullmatch(r"private-(?:home-|config-)?[0-9]+\.tar\.gz", path.name),
            "Select an archive in this instance",
        )
        require(
            digest(path) == path.with_suffix(".sha256").read_text().strip(),
            "Backup digest mismatch",
        )
        return print("OK")
    require(root.is_dir() and not root.is_symlink(), "No rootfs")
    from core.files import usage

    selected = {"home": "./home", "config": "./etc", "full": "."}[scope]
    require((root / selected).resolve() == root / selected, "Refusing backup directory link")
    size, _ = usage(
        inside(root, selected),
        exclude=("dev", "proc", "sys", "run", "tmp") if scope == "full" else (),
    )
    required = size + 256 * 1024**2
    if estimate:
        return print("Uncompressed data", size, "recommended free", required)
    require(shutil.disk_usage(state).free > required, "Insufficient backup space")
    prefix = "" if scope == "full" else scope + "-"
    target = state / f"private-{prefix}{time.time_ns()}.tar.gz"
    excludes = ["./tmp/*", "./run/*", "./dev/*", "./proc/*", "./sys/*"]
    if exclude_cache:
        excludes += ["./var/cache/*", "./home/*/.cache/*"]
    with tempfile.TemporaryDirectory(dir=state) as tmp:
        stage = Path(tmp) / "archive"
        with stage.open("xb") as f:
            subprocess.run(
                [
                    "tar",
                    "-C",
                    str(root),
                    *["--exclude=" + p for p in excludes],
                    "-czf",
                    "-",
                    selected,
                ],
                stdout=f,
                check=True,
            )
        sha = digest(stage)
        target.touch(mode=0o600, exist_ok=False)
        stage.replace(target)
        atomic(target.with_suffix(".sha256"), sha + "\n")
    print("Private, unencrypted:", target, sha)


def lifecycle(a, cfg, target):
    root = target.root
    if a.cmd in ("install", "restore"):
        if a.cmd == "install":
            from installer.catalog import prepare

            if a.edition:
                from core.editions import manifests

                require(
                    a.edition in manifests()
                    and a.profile == "minimal"
                    and (not a.offline or a.edition == "minimal"),
                    "Select one valid online edition or offline minimal",
                )
            expected = BASE / "dist" / f"milklinux-{VERSION}-aarch64.tar.gz"
            explicit_source = any(
                (
                    a.image is not None,
                    a.catalog,
                    a.channel,
                    a.trust,
                    a.sha256,
                    a.signature,
                    a.keyring,
                )
            )
            missing = not expected.exists() and not expected.is_symlink()
            # A controller upgrade must not reinterpret a bare retry as a migration.
            if (
                root.exists()
                and not explicit_source
                and not any(
                    (
                        a.version,
                        a.build,
                        a.interactive,
                        a.password,
                        a.edition,
                        a.profile != "minimal",
                        a.user != "milk",
                    )
                )
            ):
                installed_digest(root)
                version = guest_version(root)
                require(version != "unknown", "Unknown installed version")
                if version != VERSION or missing:
                    account(root, cfg["user"])
                    print(f"{target.name} · MilkLinux {version}")
                    print(tr("Existing installation preserved. No image installed or verified."))
                    return print(f"./milk login --name {target.name}")
            if missing and not (root.exists() or a.offline or explicit_source):
                a.build = True
            if a.build:
                from core.runtime import lock

                with lock(state=STATE / "builder"):
                    prepare(a, root)
            else:
                prepare(a, root)
            resolve_image(a)
        install(a, cfg, root, config_path=target.config)
        return print(tr("Ready. Run") + f" ./milk login --name {target.name}")
    if a.cmd == "backup":
        return backup(
            root,
            state=target.state,
            scope=a.scope,
            estimate=a.estimate,
            exclude_cache=a.exclude_cache,
            verify_file=a.verify,
        )
    if a.cmd == "uninstall":
        require(
            a.deactivate and root.is_dir() and not root.is_symlink(),
            "Use --deactivate to retain all data",
        )
        dest = STATE / f"deactivated-{time.time_ns()}"
        root.rename(dest)
        return print("Data retained at", dest)
    cache = inside(root, "var/cache/pacman/pkg")
    files = [p for p in cache.glob("*.pkg.tar.*") if p.is_file() and not p.is_symlink()]
    print(len(files), "cached package files", sum(p.stat().st_size for p in files), "bytes")
    if a.apply:
        require(not (root / "var/lib/pacman/db.lck").exists(), "Pacman busy")
        for p in files:
            p.unlink()
