"""Offline fault injection. No device, permissions or server needed."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from core import config, editions, performance
from core.health import checks
from core.instances import Instance
from core.runtime import BASE, atomic, lock
from desktop import terminate
from installer.archive import digest, download
from installer.catalog import prepare
from installer.lifecycle import preflight


class Resilience(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.out = self.work / "asset"
        self.part = self.work / "asset.part"
        self.target = Instance("private", self.work / "guest", self.work / "state")

    def test_interrupted_transfer(self):
        atomic(self.part, b"prefix")
        with patch(
            "installer.archive.subprocess.run",
            side_effect=subprocess.CalledProcessError(28, "curl"),
        ) as curl:
            with self.assertRaises(subprocess.CalledProcessError):
                download("https://example.org/a", self.out, "0" * 64)
            args = curl.call_args.args[0]
            self.assertIn("-C", args)
            self.assertIn("--globoff", args)
            self.assertFalse(self.out.exists())
            self.assertEqual(self.part.read_bytes(), b"prefix")

    def test_completed_part(self):
        atomic(self.part, "complete")
        sha = digest(self.part)
        with patch("subprocess.run") as run:
            download("https://example.org/a", self.out, sha)
            run.assert_not_called()
            self.assertEqual(digest(self.out), sha)

    def test_corrupt_transfer(self):
        atomic(self.part, b"corrupt")
        with patch("subprocess.run"), self.assertRaises(ValueError):
            download("https://example.org/a", self.out, "0" * 64)
        self.assertFalse(self.out.exists())

    def test_offline_never_fetches(self):
        for image, profile in (("https://example.org/a", "minimal"), ("local", "desktop")):
            with self.assertRaises(ValueError), patch("subprocess.run", side_effect=AssertionError):
                prepare(
                    SimpleNamespace(image=image, offline=True, profile=profile, build=False),
                    self.out,
                )

    def test_low_space(self):
        with (
            patch("platform.machine", return_value="aarch64"),
            patch("installer.lifecycle.proot"),
            patch.object(shutil, "disk_usage", return_value=SimpleNamespace(free=1024)),
            self.assertRaisesRegex(ValueError, "GiB"),
        ):
            preflight(self.out)

    def test_lock_link(self):
        (self.work / "operation.lock").symlink_to(self.out)
        with self.assertRaises(ValueError), lock(state=self.work):
            pass
        self.assertFalse(self.out.exists())

    def test_private_report(self):
        atomic(self.target.config, "bad-private-config")
        report = checks(self.target, scope="base")
        self.assertTrue(any(x["status"] == "failed" for x in report))
        for needle in ("bad-private-config", str(self.work), "private"):
            self.assertNotIn(needle, json.dumps(report))

    def test_performance(self):
        for mode in performance.MODES:
            atomic(self.work / "performance", mode)
            self.assertIn(performance.env(self.work)["MAKEFLAGS"], ["-j1", "-j2", "-j3", "-j4"])

    def test_edition_manifests(self):
        data = editions.manifests()
        self.assertEqual(len(data), 7)
        for row in data.values():
            self.assertEqual(len(row["packages"]), len(set(row["packages"])))
            self.assertTrue(all(k in config.profiles() for k in row["profiles"]))

    def test_terminal_argv(self):
        for cmd in [
            ["--dry-run", "user", "remove", "root"],
            ["--json", "version"],
            ["completion", "fish"],
            ["help", "service"],
        ]:
            result = subprocess.run(
                [sys.executable, str(BASE / "milk"), *cmd],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertTrue(result.stdout)
            if cmd[0] == "--dry-run":
                self.assertFalse(json.loads(result.stdout)["executed"])

    def test_child_shutdown(self):
        with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)"]) as proc:
            terminate(proc)
            self.assertIsNotNone(proc.poll())

    def test_overlay_interruption_and_resume(self):
        from core import packages
        from core.runtime import VERSION, guest_version

        root = self.target.root
        state = root / "var/lib/milk"
        pending = state / "overlay-pending.json"
        old = "ID=milklinux\nVERSION_ID=0.1.0-alpha\n"
        atomic(root / "etc/os-release", old)
        atomic(root / "home/test/keep", b"private")

        def interrupt(stage):
            atomic(stage / "etc/issue", "partial")
            raise InterruptedError

        with (
            patch("core.packages.apply", side_effect=interrupt),
            self.assertRaises(InterruptedError),
        ):
            packages.refresh(root)
        stamp = state / json.loads(pending.read_text())["stamp"]
        self.assertEqual((stamp / "etc/os-release").read_text(), old)
        self.assertFalse((stamp / "completed.json").exists())
        with self.assertRaises(ValueError):
            packages.refresh(root)
        with patch("core.packages.VERSION", "0.2.0-other"), self.assertRaises(ValueError):
            packages.refresh(root, resume=True)
        self.assertTrue(pending.exists())
        packages.refresh(root, resume=True)
        self.assertEqual(guest_version(root), VERSION)
        self.assertEqual(next(stamp.glob("retry-*/etc/issue")).read_text(), "partial")
        self.assertTrue((stamp / "completed.json").is_file())
        self.assertFalse(pending.exists())
        self.assertEqual((root / "home/test/keep").read_bytes(), b"private")
        with self.assertRaises(ValueError):
            packages.refresh(root, resume=True)

    def test_overlay_rejects_redirected_writes_and_incomplete_updates(self):
        from core.packages import refresh

        root = self.target.root
        victim = root / "home/test/keep"
        atomic(victim, "private")
        dest = root / "etc/motd"
        dest.parent.mkdir()
        dest.symlink_to(victim)
        with self.assertRaisesRegex(ValueError, "destination"):
            refresh(root)
        dest.unlink()
        atomic(root / "var/lib/milk/pending.json", "{}")
        with self.assertRaisesRegex(ValueError, "pending"):
            refresh(root)
        self.assertEqual(victim.read_text(), "private")
        self.assertFalse((root / "etc/issue").exists())
