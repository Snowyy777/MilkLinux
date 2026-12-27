import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from installer.archive import download
from installer.catalog import authenticate, link, select


class Delivery(unittest.TestCase):
    def test_expiry_version_and_channel(self):
        entry = {
            "arch": "aarch64",
            "version": "0.1.0-alpha",
            "url": "https://example.org/base",
            "sha256": "0" * 64,
        }
        data = json.dumps({"schema": 1, "expires": 100, "channels": {"beta": [entry]}})
        self.assertEqual(select(data, "beta", None, 99), entry)
        for ver, now in [(None, 101), ("0.1.1", 99)]:
            with self.assertRaises(ValueError):
                select(data, "beta", ver, now)

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH unavailable")
    def test_detached_signatures(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp) / "fixture"
            file = Path(tmp) / "index"
            trust = Path(tmp) / "allowed"
            file.write_text("alpha")
            subprocess.run(
                ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True
            )
            trust.write_text("milklinux " + key.with_suffix(".pub").read_text())
            subprocess.run(
                ["ssh-keygen", "-Y", "sign", "-f", str(key), "-n", "milklinux", str(file)],
                check=True,
                capture_output=True,
            )
            self.assertEqual(authenticate(file, trust), b"alpha")
            file.write_text("altered")
            with self.assertRaises(subprocess.CalledProcessError):
                authenticate(file, trust)

    def test_protect_command_and_download(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "milk").write_text("keep")
            with self.assertRaises(ValueError):
                link(folder)
            (folder / "x.part").symlink_to(folder / "milk")
            with self.assertRaises(ValueError):
                download("https://example.org", folder / "x", "a" * 64)
            self.assertEqual((folder / "milk").read_text(), "keep")

    def test_controller_preserves_installed_version(self):
        from core.runtime import atomic, guest_version

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(guest_version(root), "unknown")
            atomic(root / "etc/os-release", "ID=milklinux\nVERSION_ID=0.1.0-alpha\n")
            self.assertEqual(guest_version(root), "0.1.0-alpha")
            atomic(root / "etc/os-release", "ID=milklinux\nVERSION_ID=$(anything)\n")
            self.assertEqual(guest_version(root), "unknown")

    def test_global_link_invokes_real_cli(self):
        from core.runtime import VERSION

        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            link(directory)
            link(directory)
            version = subprocess.check_output(
                [str(directory / "milk"), "version"], cwd=directory, text=True
            )
            self.assertEqual(version.strip(), VERSION)

    def test_exact_artifact_inventory(self):
        from installer.archive import digest
        from scripts.validate_release import verify_files

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            item = folder / "source"
            item.write_bytes(b"fixture")
            manifest = folder / "SHA256SUMS"
            row = f"{digest(item)}  source\n"
            manifest.write_text(row)
            verify_files(folder, {"source"})
            for bad in ("", row * 2, row.replace("source", "../source"), row + "extra\n"):
                manifest.write_text(bad)
                with self.assertRaises(ValueError):
                    verify_files(folder, {"source"})
            manifest.write_text(row)
            item.rename(folder / "payload")
            item.symlink_to("payload")
            with self.assertRaises(ValueError):
                verify_files(folder, {"source"})
