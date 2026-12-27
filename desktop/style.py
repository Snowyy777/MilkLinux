import json

from core.runtime import atomic, require

DEFAULT = {"theme": "MilkDark", "layout": "us", "pointer": "right", "screen": "balanced"}
VALUES = {
    "theme": ("MilkLight", "MilkDark"),
    "layout": ("us", "br", "pt", "es", "de", "fr"),
    "pointer": ("left", "right"),
    "screen": ("phone", "balanced", "tv"),
}


def read(state):
    f = state / "appearance.json"
    require(not f.is_symlink(), "Unexpected theme link")
    spec = json.loads(f.read_text()) if f.exists() else DEFAULT.copy()
    require(
        isinstance(spec, dict)
        and set(spec) == set(VALUES)
        and all(v in VALUES[k] for k, v in spec.items()),
        "Invalid appearance settings",
    )
    return spec


def set_style(target, a):
    spec = read(target.state)
    for key in spec:
        if getattr(a, key):
            spec[key] = getattr(a, key)
    if any(getattr(a, k) for k in spec):
        atomic(target.state / "appearance.json", json.dumps(spec))
    print(json.dumps(spec))
