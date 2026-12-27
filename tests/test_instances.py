import contextlib
import io
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from cli.main import main
from core import config, instances
from core.runtime import VERSION, atomic, lock
from installer import lifecycle
from installer.archive import digest


class InstallationsTest(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        base = Path(work.name)
        self.legacy = base / "rootfs"
        self.state = base / ".local"
        self.legacy.mkdir()
        atomic(self.legacy / "sentinel", "keep")
        self.image = base / "dist" / f"milklinux-{VERSION}-aarch64.tar.gz"
        atomic(self.image, "fixture")
        self.manifest = self.image.parent / "SHA256SUMS"
        self.entry = f"{digest(self.image)}  {self.image.name}\n"
        atomic(self.manifest, "f" * 64 + "  other.tar.gz\n" + self.entry)
        self.enterContext(patch.multiple(instances, ROOT=self.legacy, STATE=self.state))
        self.enterContext(patch.multiple(lifecycle, BASE=base, STATE=self.state))
        self.enterContext(patch.object(lifecycle, "preflight"))
        self.enterContext(patch.object(lifecycle, "launch", return_value=0))
        self.enterContext(
            patch.object(lifecycle, "resolver", return_value="nameserver 127.0.0.1\n")
        )
        self.enterContext(patch("core.packages.keys"))
        self.extract = self.enterContext(
            patch.object(lifecycle, "extract", side_effect=self.unpack)
        )
        self.enterContext(patch.object(lifecycle, "manage", side_effect=self.create_user))

    @staticmethod
    def unpack(image, root):
        atomic(root / "etc/os-release", f"ID=milklinux\nVERSION_ID={VERSION}\n")
        atomic(root / "usr/bin/pacman", "fixture")

    @staticmethod
    def create_user(root, cfg, action, user):
        atomic(root / "etc/passwd", f"{user}:x:1000:1000::/home/{user}:/bin/bash\n")
        atomic(root / "etc/group", f"{user}:x:1000:\n")
        (root / "home" / user).mkdir(parents=True)
        return 0

    def cli(self, *argv):
        output = io.StringIO()
        with patch.object(sys, "argv", ["milk", *argv]), contextlib.redirect_stdout(output):
            main()
        return output.getvalue()

    def test_two_named_installs_login_and_original(self):
        self.cli("install")
        self.cli("install", "--name", "work", "--user", "dev")
        self.cli("install", "--name", "work")
        self.assertEqual(self.extract.call_count, 2)
        full = instances.select()
        work = instances.select("work")
        self.assertEqual(full.name, "full")
        self.assertNotEqual(full.root, work.root)
        self.assertEqual(config.read(work.config)["user"], "dev")
        self.assertEqual(config.read(full.config)["user"], "milk")
        self.assertEqual((self.legacy / "sentinel").read_text(), "keep")
        self.assertFalse((self.state / "config.json").exists())
        listing = self.cli("list")
        for name in ("* full", "work", "original"):
            self.assertIn(name, listing)
        with patch("cli.main.launch", return_value=0) as call:
            self.cli("login", "--name", "work")
            self.assertEqual(call.call_args.args[:2], (work.root, config.read(work.config)))
            self.cli("run", "-u", "root", "id")
            self.assertEqual(call.call_args.args[0], full.root)
            self.cli("login", "--name", "original")
            self.assertEqual(call.call_args.args[0], self.legacy)
        with lock(False, state=full.state):
            self.cli("config", "--name", "work", "set", "dpi", "150")
            with self.assertRaisesRegex(ValueError, "Busy"):
                self.cli("config", "--name", "full", "set", "dpi", "150")
        self.assertEqual(config.read(work.config)["dpi"], 150)
        self.assertNotEqual(config.read(full.config)["dpi"], 150)

    def test_dns_is_scoped(self):
        self.cli("install")
        self.cli("install", "--name", "lab")
        self.cli("config", "--name", "lab", "set", "dns", "192.0.2.1")
        self.assertEqual(config.read(instances.select("lab").config)["dns"], "192.0.2.1")
        self.assertEqual(config.read(instances.select().config)["dns"], "termux")
        self.assertEqual(
            (instances.select().root / "etc/resolv.conf").read_text(), "nameserver 127.0.0.1\n"
        )

    def test_invalid_manifest_or_changed_image_never_extracted(self):
        for data in (
            "",
            self.entry * 2,
            "0" * 64 + "  " + self.image.name + "\n",
            "bad  " + self.image.name,
        ):
            atomic(self.manifest, data)
            with self.assertRaises(ValueError):
                self.cli("install")
        self.manifest.unlink()
        with self.assertRaises(ValueError):
            self.cli("install")
        self.extract.assert_not_called()
        self.assertFalse(instances.select("full").root.exists())

    def test_repeat_detects_corruption_and_preserves_installation(self):
        self.cli("install")
        atomic(self.image, "changed")
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.cli("install")
        self.assertEqual(self.extract.call_count, 1)
        self.assertTrue((instances.select("full").root / "home/milk").exists())

    def test_names_and_symlinks(self):
        for name in ("original", "..", "a/b", "a" * 33, "", "bad name"):
            with self.assertRaises(ValueError):
                self.cli("install", "--name", name)
        with self.assertRaisesRegex(ValueError, "Unknown installation"):
            self.cli("login", "--name", "missing")
        store = self.state / "instances"
        store.mkdir(parents=True)
        (store / "link").symlink_to(self.legacy)
        with self.assertRaisesRegex(ValueError, "symlink"):
            self.cli("install", "--name", "link")
        self.extract.assert_not_called()

    def test_failure_not_listed(self):
        self.extract.side_effect = ValueError("interrupted")
        with self.assertRaisesRegex(ValueError, "interrupted"):
            self.cli("install", "--name", "broken")
        self.assertNotIn("broken", self.cli("list"))
        self.assertFalse(instances.select("broken").config.exists())

    def test_first_install_builds_and_offline_never_builds(self):
        self.image.unlink()
        with patch("installer.catalog.subprocess.run") as run:
            with self.assertRaisesRegex(ValueError, "Missing local"):
                self.cli("install", "--offline")
            run.assert_not_called()

            def build(argv, **kwargs):
                if argv[-1] == "builder.build":
                    atomic(self.image, "fixture")

            run.side_effect = build
            self.cli("install")
            self.assertEqual(
                [call.args[0][-1] for call in run.call_args_list],
                ["builder.build", "scripts.check_image"],
            )

    def test_controller_upgrade_is_not_an_implicit_migration(self):
        self.cli("install")
        full = instances.select()
        atomic(full.root / "etc/os-release", "ID=milklinux\nVERSION_ID=0.1.0-alpha\n")
        atomic(self.image, "new image")
        atomic(self.manifest, f"{digest(self.image)}  {self.image.name}\n")
        self.assertIn("0.1.0-alpha", self.cli("install"))
        with self.assertRaisesRegex(ValueError, "different contents"):
            self.cli("install", str(self.image))
        self.image.unlink()
        self.assertIn("./milk login --name full", self.cli("install", "--offline"))
        atomic(full.root / ".milk-image", "invalid")
        with self.assertRaisesRegex(ValueError, "marker"):
            self.cli("install")
        self.assertEqual(self.extract.call_count, 1)
