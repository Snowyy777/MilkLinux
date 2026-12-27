"""Measure actual host-to-guest startup without changing the distribution."""

import json
import platform
import resource
import statistics
import subprocess
import sys
import time
from pathlib import Path

base = Path(__file__).resolve().parents[1]
times = []
for _ in range(5):
    t = time.perf_counter()
    subprocess.run([sys.executable, str(base / "milk"), "run", "bash", "-c", ":"], check=True)
    times.append(round(1000 * (time.perf_counter() - t), 1))
print(
    json.dumps(
        {
            "arch": platform.machine(),
            "wall_ms": times,
            "median_ms": statistics.median(times),
            "max_child_rss_KiB": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            "rootfs_KiB": int(
                subprocess.check_output(["du", "-sk", str(base / "rootfs")]).split()[0]
            ),
        },
        indent=2,
    )
)
