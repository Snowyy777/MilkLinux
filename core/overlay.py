from core.runtime import BASE, VERSION, atomic, inside, require

FILES = {
    "LICENSE": "usr/share/licenses/milklinux/LICENSE",
    "desktop/milk.svg": "usr/share/milk/wallpaper.svg",
    "desktop/session.sh": "usr/share/milk/session.sh",
    "branding/milk.svg": "usr/share/milk/logo.svg",
    "desktop/light.svg": "usr/share/milk/light.svg",
    "branding/issue": "etc/issue",
    "branding/motd": "etc/motd",
    "branding/milk.sh": "etc/profile.d/milk.sh",
    "branding/logo.txt": "usr/share/milk/logo.txt",
    "branding/fastfetch.jsonc": "etc/xdg/fastfetch/config.jsonc",
    "branding/os-release": "etc/os-release",
}


def apply(root):
    for src, dest in FILES.items():
        content = (BASE / src).read_bytes()
        if src.endswith("os-release"):
            require(f"VERSION_ID={VERSION}\n".encode() in content, "Version mismatch")
            # Preserve the upstream /usr/lib/os-release on Arch.
            if (root / dest).is_symlink():
                require(
                    (root / dest).readlink().as_posix()
                    in ("../usr/lib/os-release", "/usr/lib/os-release"),
                    "Unexpected os-release link",
                )
                (root / dest).unlink()
        atomic(inside(root, dest), content, 0o644)
