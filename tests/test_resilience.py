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
