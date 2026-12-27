"""Conservative Mesa selection. No implicit hardware driver or device binding."""

import json
import shutil
import subprocess

from core.runtime import atomic, inside, launch, require
from desktop import xserver

BACKENDS = {
    "auto": {},
    "software": {"LIBGL_ALWAYS_SOFTWARE": "1"},
    "llvmpipe": {"LIBGL_ALWAYS_SOFTWARE": "1", "GALLIUM_DRIVER": "llvmpipe", "LP_NUM_THREADS": "2"},
    "zink": {"MESA_LOADER_DRIVER_OVERRIDE": "zink"},
    "virgl": {"GALLIUM_DRIVER": "virpipe"},
}


def hardware():
    if not shutil.which("getprop"):
        return "unknown"
    soc = subprocess.check_output(["getprop", "ro.soc.model"], text=True).strip()
    return "Exynos 850 · Mali-G52 (expected)" if soc == "Exynos 850" else (soc or "unknown")


def setting(state):
    f = state / "renderer"
    backend = f.read_text().strip() if f.exists() else "auto"
    require(backend in BACKENDS, "Unknown graphics backend")
    return backend


def probe(root, cfg, folder, backend):
    display = cfg["display"]
    result = []
    import tempfile

    with tempfile.TemporaryFile() as f:
        code = launch(
            root,
            cfg,
            ["glxinfo", "-B"],
            extra=dict(BACKENDS[backend], DISPLAY=display),
            binds=[str(folder) + ":/tmp/.X11-unix"],
            stdout=f,
            stderr=f,
            timeout=30,
        )
        f.seek(0)
        result = f.read().decode(errors="replace").splitlines()
    renderer = next(
        (s.split(": ", 1)[1] for s in result if s.startswith("OpenGL renderer string: ")), ""
    )
    if code or not renderer:
        print("\n".join(result[-6:]))
    return renderer if not code else ""


def gpu(target, cfg, a):
    root = target.root
    backend = a.backend or setting(target.state)
    print("SoC:", hardware(), "Mesa:", backend, flush=True)
    if a.action == "info":
        return print(
            json.dumps(
                {
                    p: inside(root, p).exists()
                    for p in (
                        "usr/bin/glxinfo",
                        "usr/bin/vulkaninfo",
                        "dev/dri",
                        "dev/kgsl-3d0",
                        "dev/mali0",
                    )
                }
            )
        )
    if a.action == "vulkan":
        return launch(root, cfg, ["vulkaninfo", "--summary"], timeout=40)
    require(inside(root, "usr/bin/glxinfo").exists(), "Install profile graphics")
    with xserver(cfg["display"], cfg["dpi"], True) as folder:
        renderer = probe(root, cfg, folder, backend)
        require(renderer, "No working GLX context")
        if backend in ("llvmpipe", "zink", "virgl"):
            require(backend in renderer.lower(), "Driver fallback detected. Setting unchanged")
        print("Renderer:", renderer, flush=True)
        if a.action == "set":
            atomic(target.state / "renderer", backend)
        if a.action == "bench":
            import tempfile

            with tempfile.TemporaryFile() as f:
                rc = launch(
                    root,
                    cfg,
                    ["timeout", "13", "stdbuf", "-oL", "glxgears"],
                    binds=[str(folder) + ":/tmp/.X11-unix"],
                    extra=dict(BACKENDS[backend], DISPLAY=cfg["display"]),
                    stdout=f,
                    timeout=25,
                )
                f.seek(0)
                output = f.read().decode(errors="replace")
                print(output)
                require(rc in (0, 124) and "FPS" in output, "No complete frames sample")
