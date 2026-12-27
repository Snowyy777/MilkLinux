import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from core.files import binds, child, files
from core.instances import Instance
from core.runtime import atomic


class Data(unittest.TestCase):
    def setUp(self):
        self.tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.home = Path(self.tmp).resolve()
        self.root = self.home / "guest"
        self.t = Instance("temp", self.root, self.home / "state")
        self.enterContext(patch("pathlib.Path.home", return_value=self.home))
        atomic(self.root / "etc/passwd", "dev:x:1000:1000::/home/dev:/bin/bash\n")
        atomic(self.root / "etc/group", "dev:x:1000:\n")
        (self.root / "home/dev").mkdir(parents=True)
        self.shared = self.home / "storage/shared/test"
        atomic(self.shared / "input", "alpha")
        self.cfg = {"user": "dev"}

    def test_transfer(self):
        def run(action, path, to=None):
            files(self.t, self.cfg, SimpleNamespace(action=action, path=path, to=to))

        run("mount", "test")
        self.assertTrue(binds(self.t)[0].endswith(":/mnt/shared"))
        run("import", "input")
        with self.assertRaises(ValueError):
            run("import", "input")
        run("export", "input", "out")
        self.assertEqual((self.shared / "out").read_text(), "alpha")
        run("unmount", None)
        self.assertEqual(binds(self.t), [])

    def test_escape(self):
        (self.shared / "link").symlink_to(self.home)
        for path in ("/etc/passwd", "../abc", "link/path", "."):
            with self.assertRaises(ValueError):
                child(self.shared, path)

    def test_snapshots(self):
        from core import config
        from core.snapshots import snapshot

        cfg = dict(config.DEFAULT, user="dev", dns="1.1.1.1")
        config.save(cfg, self.t.config)
        atomic(self.root / "etc/resolv.conf", "old")
        snapshot(self.t, "create")
        original = next((self.t.state / "snapshots").glob("*.json"))
        config.save(dict(cfg, dpi=200), self.t.config)
        snapshot(self.t, "rollback", original.stem)
        self.assertEqual(config.read(self.t.config), cfg)
        atomic(original, "{}")
        with self.assertRaises(ValueError):
            snapshot(self.t, "verify", original.stem)

    def test_home_backup(self):
        import tarfile

        from installer.lifecycle import backup

        self.t.state.mkdir()
        atomic(self.root / "home/dev/keep", "save")
        backup(self.root, state=self.t.state, scope="home")
        archive = next(self.t.state.glob("*.tar.gz"))
        backup(self.root, state=self.t.state, verify_file=archive)
        with tarfile.open(archive) as f:
            self.assertIn("./home/dev/keep", f.getnames())
            self.assertNotIn("./etc/passwd", f.getnames())
        atomic(archive, "corrupt")
        with self.assertRaises(ValueError):
            backup(self.root, state=self.t.state, verify_file=archive)
