"""Bound build parallelism without changing Android scheduler or CPU governors."""

import os

from core.runtime import atomic, require

MODES = ("balanced", "lightweight", "performance", "battery-saver")


def mode(state):
    p = state / "performance"
    name = p.read_text().strip() if p.is_file() else "balanced"
    require(name in MODES, "Unknown performance profile")
    return name


def env(state):
    selected = mode(state)
    jobs = {"lightweight": 1, "battery-saver": 1, "balanced": 2, "performance": 4}[selected]
    n = str(min(os.cpu_count() or 1, jobs))
    vals = {
        "MAKEFLAGS": "-j" + n,
        "CARGO_BUILD_JOBS": n,
        "CMAKE_BUILD_PARALLEL_LEVEL": n,
        "MILK_PERFORMANCE": selected,
    }
    if jobs == 1:
        vals.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", LP_NUM_THREADS="1")
    if selected == "battery-saver":
        vals.update(GTK_OVERLAY_SCROLLING="0", vblank_mode="3")
    return vals


def set_mode(state, selected):
    if selected:
        require(selected in MODES, "Unknown profile")
        atomic(state / "performance", selected)
    print(mode(state), env(state))
