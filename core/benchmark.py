"""Short bounded probes, with host and guest timings explicitly separated."""

import json
import os
import platform
import resource
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from core.performance import mode
from core.runtime import BASE, VERSION, inside, launch, require


def elapsed(fn):
    start = time.perf_counter()
    fn()
    return round(1000 * (time.perf_counter() - start), 2)


def report(target, cfg, a):
    require(1 <= a.samples <= 10, "Use 1–10 samples")
    free = shutil.disk_usage(BASE).free
    require(free > 128 * 1024**2, "Low disk space")
    result = {
        "version": VERSION,
        "arch": platform.machine(),
        "python": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "mode": mode(target.state),
        "free_bytes": free,
        "samples": a.samples,
    }

    def startup():
        subprocess.run(
            [sys.executable, str(BASE / "milk"), "run", "--name", target.name, "bash", "-c", ":"],
            check=True,
            timeout=30,
            stdout=subprocess.DEVNULL,
        )

    times = [elapsed(startup) for _ in range(a.samples)]
    result.update(
        startup_ms=times,
        median_ms=statistics.median(times),
        child_max_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
    )
    with tempfile.TemporaryDirectory(dir=target.state) as tmp:
        folder = Path(tmp)
        block = bytearray(4 * 1024**2)
        result["host_sum_squares_ms"] = elapsed(lambda: sum(n * n for n in range(250000)))
        result["host_copy_4mib_ms"] = elapsed(block.copy)

        def io():
            with (folder / "data").open("xb") as f:
                f.write(block)
                f.flush()
                os.fsync(f.fileno())

        result["host_write_sync_4mib_ms"] = elapsed(io)
        result["host_create_100_ms"] = elapsed(
            lambda: [(folder / str(n)).touch() for n in range(100)]
        )
        for tool, cmd in {
            "python": ["python", "-c", "sum(x*x for x in range(250000))"],
            "cc": ["cc", "/mnt/main.c", "-o", "/mnt/main"],
            "c++": ["c++", "/mnt/main.c", "-o", "/mnt/main2"],
        }.items():
            (folder / "main.c").write_text("int main(void){return 0;}\n")
            value = None
            if inside(target.root, "usr/bin/" + tool).exists():

                def run(args=cmd):
                    launch(target.root, cfg, args, binds=[tmp + ":/mnt"], check=True, timeout=60)

                value = elapsed(run)
            result["guest_" + tool + "_ms"] = value
    if a.machine:
        print(json.dumps(result, sort_keys=True))
    else:
        for k, v in result.items():
            print(f"{k:28} {v if v is not None else 'not installed'}")
