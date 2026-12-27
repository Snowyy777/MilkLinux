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

themes = base / "dist/pkg-themes"
themes.mkdir(exist_ok=True)
assets = {
    theme + ".css": base / "desktop/share/themes" / theme / "gtk-3.0/gtk.css"
    for theme in ("MilkLight", "MilkDark")
}
assets.update({name: base / "desktop" / name for name in ("light.svg", "milk.svg")})
assets["LICENSE"] = base / "LICENSE"
checks = []
for name, path in assets.items():
    shutil.copyfile(path, themes / name)
    checks.append(hashlib.sha256(path.read_bytes()).hexdigest())
recipe = (base / "packages/milklinux-themes/PKGBUILD").read_text()
(themes / "PKGBUILD").write_text(recipe + "sha256sums=(" + " ".join(checks) + ")\n")
shutil.copyfile(base / "scripts/repository.sh", base / "dist/repository.sh")
