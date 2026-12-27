"""Create an independent makepkg work directory with local sources."""

import hashlib
import shutil
from pathlib import Path

base = Path(__file__).resolve().parents[1]
out = base / "dist/pkg"
out.mkdir(exist_ok=True, parents=True)
recipe = (base / "packages/milklinux-branding/PKGBUILD").read_text()
hashes = []
for name in ["logo.txt", "motd", "milk.sh", "fastfetch.jsonc", "LICENSE"]:
    path = (base if name == "LICENSE" else base / "branding") / name
    shutil.copyfile(path, out / name)
    hashes.append(hashlib.sha256(path.read_bytes()).hexdigest())
(out / "PKGBUILD").write_text(recipe + "sha256sums=(" + " ".join(hashes) + ")\n")
