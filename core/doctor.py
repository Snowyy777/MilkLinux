import os
import platform
import shutil
import subprocess

from core import config
from core.runtime import BASE, account, inside, launch, proot, require


def doctor(network=False, *, root, config_path):
    failures = []

    def probe(label, test, fix, optional=False):
        try:
            require(test(), "unavailable")
        except (OSError, ValueError, subprocess.SubprocessError) as e:
            print("WARN" if optional else "FAIL", label, "-", e, "→", fix)
            if not optional:
                failures.append(label)
        else:
            print("OK  ", label)

    probe(
        "config", lambda: config.read(config_path), "review the selected installation config.json"
    )
    probe("profiles", config.profiles, "review profiles/index.json")
    probe("ARM64", lambda: platform.machine() in ("aarch64", "arm64"), "use native ARM64")
    probe("Termux", lambda: os.environ.get("PREFIX"), "run in Termux", True)
    for tool in ("curl", "gpgv", "tar"):
        probe(tool, lambda tool=tool: shutil.which(tool), "install dependency in Termux")
    probe("PRoot", proot, "pkg install proot")
    probe(
        "free space ≥512 MiB",
        lambda: shutil.disk_usage(BASE).free >= 512 * 1024**2,
        "review milk clean",
    )
    probe(
        "account",
        lambda: account(root, config.read(config_path)["user"]),
        "check passwd, group and home",
    )
    for path in ("bin/bash", "lib/ld-linux-aarch64.so.1", "usr/bin/pacman", "usr/bin/useradd"):
        probe(
            path,
            lambda path=path: os.access(inside(root, path), os.X_OK),
            "check package and owner execute bit",
        )
    probe(
        "password support",
        lambda: all(
            inside(root, p).is_file()
            for p in [
                "usr/bin/passwd",
                "etc/shadow",
                "etc/pam.d/passwd",
                "usr/lib/security/pam_unix.so",
            ]
        ),
        "check shadow, PAM modules and policy. Preserve incomplete legacy trees",
    )
    probe(
        "pending update",
        lambda: not inside(root, "var/lib/milk/pending.json").exists(),
        "inspect pacman.log before milk upgrade --resume",
    )
    probe(
        "overlay migration",
        lambda: not inside(root, "var/lib/milk/overlay-pending.json").exists(),
        "review the original revision, then milk upgrade --overlay --resume",
    )
    probe(
        "DNS",
        lambda: "nameserver " in inside(root, "etc/resolv.conf").read_text(),
        "milk config set dns termux",
    )
    probe(
        "Pacman lock",
        lambda: not (root / "var/lib/pacman/db.lck").exists(),
        "check running transactions and pacman.log",
    )
    from core.packages import policy

    def keyring():
        policy(root)
        return inside(root, "etc/pacman.d/gnupg/trustdb.gpg").is_file()

    probe("signatures", keyring, "verify policy and installed Pacman before milk keys")
    probe(
        "Termux:X11",
        lambda: shutil.which("termux-x11") and (root / "usr/bin/xdpyinfo").exists(),
        "install Termux:X11 and desktop profile",
        True,
    )
    probe(
        "startup",
        lambda: launch(root, config.read(config_path), ["/bin/bash", "-c", ":"], timeout=20) == 0,
        "check loader and Bash",
    )
    if network:
        probe(
            "guest DNS/TCP",
            lambda: (
                launch(
                    root,
                    config.read(config_path),
                    ["bash", "-c", "exec 3<>/dev/tcp/archlinuxarm.org/443"],
                    timeout=20,
                )
                == 0
            ),
            "check DNS and connectivity",
        )
        for line in (BASE / "configs/mirrorlist").read_text().splitlines():
            url = line.split()[-1].replace("$arch", "aarch64").replace("$repo", "core") + "/core.db"
            probe(
                url,
                lambda url=url: (
                    subprocess.run(
                        ["curl", "-q", "-fsSI", "--max-time", "15", url],
                        check=False,
                        stdout=subprocess.DEVNULL,
                    ).returncode
                    == 0
                ),
                "check TLS and mirror",
            )
    return int(bool(failures))
