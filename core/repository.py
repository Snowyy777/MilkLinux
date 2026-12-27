"""Append one strict signed channel without changing Arch repository policy."""

import re

from core.runtime import BASE, atomic, inside, require


def render(channel, url):
    require(channel in ("stable", "beta", "nightly"), "Invalid channel")
    require(
        isinstance(url, str)
        and re.fullmatch(r"https://[a-zA-Z0-9.-]+(?::[0-9]{1,5})?(?:/[A-Za-z0-9._-]+)*", url)
        and ".." not in url,
        "Provide an HTTPS repository base without trailing slash",
    )
    return f"\n[milk-{channel}]\nSigLevel = Required\nServer = {url}/{channel}\n"


def current(root):
    text = inside(root, "etc/pacman.conf").read_text()
    base = (BASE / "configs/pacman.conf").read_text()
    require(text.startswith(base), "Review Pacman policy drift: etc/pacman.conf")
    addition = text[len(base) :]
    if not addition:
        return ""
    match = re.fullmatch(
        r"\n\[milk-(stable|beta|nightly)\]\nSigLevel = Required\nServer = (https://[^\s]+)/\1\n",
        addition,
    )
    require(match and render(*match.groups()) == addition, "Unrecognized repository policy")
    return addition


def configure(root, a):
    from core.packages import policy

    policy(root)
    before = current(root)
    if a.action == "show":
        return print(before or "Arch Linux ARM only")
    if a.action == "enable":
        require(not before, "Disable current channel before switching")
        addition = render(a.channel, a.url)
    else:
        require(before, "No active channel")
        addition = ""
    atomic(
        inside(root, "etc/pacman.conf"),
        (BASE / "configs/pacman.conf").read_text() + addition,
        0o644,
    )
    print("Run milk update after reviewing the independently trusted Pacman keyring")
