import json

from core import config
from core.packages import update
from core.runtime import BASE, atomic, inside, require
from desktop.style import read


def manifests():
    profiles = config.profiles()
    data = json.loads((BASE / "configs/editions.json").read_text())
    for name, item in data.items():
        require(
            name.isalpha() and item["profiles"] and all(k in profiles for k in item["profiles"]),
            "Unknown edition profile",
        )
        require(
            item["performance"] in ("balanced", "performance", "lightweight", "battery-saver")
            and item["screen"] in ("phone", "tv", "balanced"),
            "Invalid edition",
        )
        item["packages"] = list(
            dict.fromkeys(pkg for k in item["profiles"] for pkg in profiles[k]["packages"])
        )
        item["env"] = {k: v for p in item["profiles"] for k, v in profiles[p]["env"].items()}
    return data


def apply(root, cfg, name):
    item = manifests()[name]
    if name != "minimal":
        update(root, cfg, item["packages"])
    atomic(
        inside(root, "etc/profile.d/milk-edition.sh"),
        "".join(f"export {k}={v}\n" for k, v in item["env"].items()),
        0o644,
    )


def defaults(state, name):
    item = manifests()[name]
    atomic(state / "appearance.json", json.dumps(dict(read(state), screen=item["screen"])))
    atomic(state / "performance", item["performance"])
    atomic(state / "edition", name)


def edition(target, cfg, a):
    data = manifests()
    if a.action == "list":
        for key, row in data.items():
            print(key, row["goal"])
        return
    require(a.edition in data, "Unknown edition")
    if a.action == "show":
        return print(json.dumps(data[a.edition], indent=2))
    apply(target.root, cfg, a.edition)
    defaults(target.state, a.edition)
