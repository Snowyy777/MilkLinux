"""Screen package names against Arch's advisory feed. Review versions manually."""

import json
import re
import sys
from pathlib import Path

base = Path(__file__).resolve().parents[1]
locked = json.loads((base / "builder/packages.lock.json").read_text())
advisories = json.loads(Path(sys.argv[1]).read_text())
if not advisories:
    raise ValueError("Empty advisory feed")
for package, row in locked.items():
    if not re.fullmatch("[a-f0-9]{64}", row["sha256sum"]) or not row["pgpsig"]:
        raise ValueError("Missing integrity metadata")
    for item in advisories:
        if package in item["packages"] and item["status"] in ("Vulnerable", "Unknown"):
            print(
                package,
                row["version"],
                item["name"],
                item["status"],
                item["affected"],
                item["fixed"],
            )
print("Manual triage required. This upstream feed is neither ARM-specific nor exhaustive.")
