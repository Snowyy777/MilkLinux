"""A local, explicit invocation API. No imports or background discovery."""

import hashlib
import json
import re
from types import SimpleNamespace

from core.packages import update, valid_name
from core.runtime import VERSION, account, atomic, inside, launch, require
from desktop.style import VALUES, set_style


def decode(path, expected=None, version=VERSION):
    require(
        not path.is_symlink() and path.is_file() and path.stat().st_size <= 65536,
        "Select a local JSON manifest up to 64 KiB",
    )
    data = path.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    require(expected is None or expected == sha, "Unreviewed manifest digest")
    spec = json.loads(data)
    require(
        isinstance(spec, dict)
        and set(spec) == {"api", "kind", "id", "version", "requires", "data"},
        "Invalid extension schema",
    )
    require(
        type(spec["api"]) is int
        and spec["api"] == 1
        and spec["requires"] == ".".join(version.split(".")[:2]),
        "Incompatible extension API or MilkLinux version",
    )
    require(
        isinstance(spec["id"], str)
        and re.fullmatch("[a-z][a-z0-9-]{0,39}", spec["id"])
        and isinstance(spec["version"], str)
        and re.fullmatch(r"\d+\.\d+\.\d+", spec["version"]),
        "Bad id or version",
    )
    kind, item = spec["kind"], spec["data"]
    require(isinstance(item, dict), "Invalid data")
    if kind == "command":
        args = item.get("argv")
        require(
            set(item) == {"argv"}
            and isinstance(args, list)
            and 1 <= len(args) <= 64
            and all(isinstance(a, str) and 0 < len(a) <= 512 and "\0" not in a for a in args)
            and valid_name(args[0]),
            "Invalid guest argv",
        )
    elif kind == "profile":
        pkgs = item.get("packages")
        require(
            set(item) == {"packages"}
            and isinstance(pkgs, list)
            and 1 <= len(pkgs) <= 64
            and all(valid_name(p) for p in pkgs),
            "Invalid packages",
        )
    elif kind == "diagnostic":
        require(set(item) == {"tool"} and valid_name(item["tool"]), "Invalid tool")
    elif kind == "integration":
        require(
            set(item) == {"action"}
            and item["action"] in ("status", "device", "battery", "sensors"),
            "Unsupported bridge operation",
        )
    elif kind == "service":
        require(
            set(item) == {"port"} and type(item["port"]) is int and 1024 <= item["port"] <= 65535,
            "Invalid local HTTP port",
        )
    elif kind == "template":
        require(
            set(item) == {"file", "content"}
            and valid_name(item["file"])
            and isinstance(item["content"], str),
            "Invalid template",
        )
    elif kind == "theme":
        require(
            set(item) == set(VALUES) and all(item[k] in v for k, v in VALUES.items()),
            "Invalid theme preset",
        )
    else:
        raise ValueError("Unknown extension type")
    return spec, sha


def invoke(target, cfg, a):
    require(
        a.action == "check" or a.sha256, "Review the manifest and supply --sha256 before execution"
    )
    spec, sha = decode(a.manifest, a.sha256)
    kind, item = spec["kind"], spec["data"]
    if a.action == "check":
        return print(spec["id"], spec["version"], kind, sha)
    root = target.root
    if kind == "command":
        return launch(root, cfg, item["argv"], session_state=target.state)
    if kind == "profile":
        return update(root, cfg, item["packages"])
    if kind == "diagnostic":
        installed = inside(root, "usr/bin/" + item["tool"]).is_file()
        print("installed" if installed else "missing", item["tool"])
        return int(not installed)
    if kind == "integration":
        from core.android import bridge

        return bridge(target, cfg, SimpleNamespace(action=item["action"], pipe=None, value=None))
    if kind == "service":
        folder = inside(root, "srv/milk/public")
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)
        return launch(
            root,
            cfg,
            [
                "python",
                "-m",
                "http.server",
                str(item["port"]),
                "--bind",
                "127.0.0.1",
                "--directory",
                "/srv/milk/public",
            ],
            session_state=target.state,
        )
    if kind == "theme":
        return set_style(target, SimpleNamespace(**item))
    if kind == "template":
        folder = inside(root, account(root, cfg["user"])[3]) / spec["id"]
        folder.mkdir(mode=0o700)
        atomic(folder / item["file"], item["content"])
