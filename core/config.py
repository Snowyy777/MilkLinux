import json
import re

from core.runtime import BASE, NAME, STATE, atomic, require, resolver

CONFIG = STATE / "config.json"
DEFAULT = json.loads((BASE / "configs/default.json").read_text())


def validate(cfg):
    require(
        isinstance(cfg, dict) and cfg.keys() == DEFAULT.keys() and cfg["schema"] == 2,
        "Invalid config schema",
    )
    for key in DEFAULT:
        require(type(cfg[key]) is type(DEFAULT[key]), f"Invalid type for {key}")
    require(re.fullmatch(NAME, cfg["user"]), "Invalid user")
    require(cfg["locale"] in ("auto", "C", "C.UTF-8"), "Invalid locale")
    require(
        re.fullmatch(r"UTC|[A-Za-z_]+(?:/[A-Za-z0-9_+-]+){1,2}", cfg["timezone"]),
        "Invalid timezone",
    )
    if cfg["dns"] != "termux":
        resolver(cfg["dns"])
    require(re.fullmatch(r":[0-9]{1,2}", cfg["display"]), "Use a local display")
    require(
        re.fullmatch(r"[1-9][0-9]{2,3}x[1-9][0-9]{2,3}", cfg["resolution"]), "Invalid resolution"
    )
    require(72 <= cfg["dpi"] <= 400 and cfg["audio"] in ("off", "pulse"), "Invalid DPI or audio")
    return cfg


def read(path=CONFIG):
    cfg = json.loads(path.read_text()) if path.exists() else DEFAULT.copy()
    if isinstance(cfg, dict) and cfg.get("schema") == 1:
        cfg["schema"] = 2
        cfg["timezone"] = cfg.pop("tz", "UTC")
        cfg = DEFAULT | cfg
    return validate(cfg)


def save(cfg, path=CONFIG):
    atomic(path, json.dumps(validate(cfg), indent=2) + "\n")


def profiles():
    data = json.loads((BASE / "profiles/index.json").read_text())
    require(isinstance(data, dict) and data, "Invalid profile index")
    for name, spec in data.items():
        require(
            re.fullmatch("[a-z0-9-]+", name)
            and isinstance(spec, dict)
            and set(spec) == {"packages", "env"}
            and isinstance(spec["packages"], list)
            and spec["packages"]
            and isinstance(spec["env"], dict),
            "Invalid profile",
        )
        for pkg in spec["packages"]:
            require(
                isinstance(pkg, str) and re.fullmatch(r"[a-z0-9][a-z0-9+._-]*", pkg),
                "Invalid package",
            )
        for key, value in spec["env"].items():
            require(
                re.fullmatch("[A-Z][A-Z0-9_]*", key)
                and isinstance(value, str)
                and re.fullmatch("[A-Za-z0-9_.-]+", value),
                "Invalid profile settings",
            )
    return data
