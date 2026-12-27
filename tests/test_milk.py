import io
import subprocess
import sys
import tarfile
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from core import config, packages, runtime
from core.overlay import apply
from core.runtime import BASE, VERSION, account, atomic, launch, manage
from installer.archive import digest, download, extract
from installer.lifecycle import backup, install


class MilkTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.root = self.work / "guest"
        self.root.mkdir()
        self.cfg = config.DEFAULT.copy()
        atomic(
            self.root / "etc/passwd",
            "root:x:0:0::/root:/bin/bash\ndev:x:1000:1000::/home/dev:/bin/bash\n",
        )
        atomic(self.root / "etc/group", "root:x:0:\ndev:x:1000:\n")
        (self.root / "root").mkdir()
        (self.root / "home/dev").mkdir(parents=True)

    def test_cli(self):
        for command in (["profile", "list"], ["version"], ["help"], ["config", "show"]):
            p = subprocess.run(
                [sys.executable, str(BASE / "milk"), *command], capture_output=True, check=False
            )
            self.assertEqual(p.returncode, 0, p.stderr)

    def test_overlay(self):
        apply(self.root)
        apply(self.root)
        self.assertIn(VERSION, (self.root / "etc/os-release").read_text())
        self.assertTrue((self.root / "usr/share/milk/wallpaper.svg").exists())

    def test_migration_and_validation(self):
        path = self.work / "config"
        atomic(path, '{"schema":1,"tz":"America/Sao_Paulo"}')
        cfg = config.read(path)
        self.assertEqual(cfg["timezone"], "America/Sao_Paulo")
        config.save(cfg, path)
        self.assertEqual(config.read(path), cfg)
        for key, value in [
            ("dns", "-a"),
            ("audio", "tcp"),
            ("user", "-r"),
            ("schema", 9),
            ("dpi", False),
            ("display", "host:0"),
            ("timezone", "../../a"),
            ("locale", "../"),
            ("other", "bad"),
        ]:
            with self.assertRaises(ValueError):
                config.save(cfg | {key: value}, path)
        self.assertEqual(config.read(path), cfg)

    def test_profiles(self):
        self.assertTrue(
            {"developer", "desktop", "lowmem", "cpp", "python", "server", "web", "minimal"}
            <= config.profiles().keys()
        )

    def test_home_escape(self):
        (self.root / "home/dev").rmdir()
        (self.root / "home/dev").symlink_to(self.work)
        with self.assertRaises(ValueError):
            account(self.root)

    def test_session(self):
        with (
            patch("core.runtime.proot", return_value=("proot", {})),
            patch("subprocess.run") as run,
        ):
            run.return_value.returncode = 23
            argv = ["bash", "-c", 'echo "$1"', "_", "$(touch surprise)"]
            self.assertEqual(launch(self.root, self.cfg, argv), 23)
            args = run.call_args.args[0]
            self.assertIn("1000:1000", args)
            self.assertIn("--kill-on-exit", args)
            self.assertEqual(argv, args[-len(argv) :])
            self.assertNotIn("LD_PRELOAD", run.call_args.kwargs["env"])
            self.assertFalse(run.call_args.kwargs.get("shell"))

    def test_busy(self):
        with (
            patch.object(runtime, "STATE", self.work),
            runtime.lock(False),
            self.assertRaises(ValueError),
            runtime.lock(),
        ):
            self.fail("lock was ignored")

    def test_users(self):
        for cmd in ["useradd", "userdel", "passwd"]:
            atomic(self.root / "usr/bin" / cmd, "")
        with patch("core.runtime.launch", return_value=0) as call:
            manage(self.root, self.cfg, "add", "guest")
            self.assertIn("-m", call.call_args.args[2])
            manage(self.root, self.cfg | {"user": "root"}, "remove", "dev")
            self.assertEqual(call.call_args.args[2], ["userdel", "dev"])
            for name in ("root", "dev", "../", "-r"):
                with self.assertRaises(ValueError):
                    manage(self.root, self.cfg, "remove", name)

    def archive(self, entries):
        path = self.work / "image.tar"
        with tarfile.open(path, "w") as out:
            for name, kind, link in entries:
                m = tarfile.TarInfo(name)
                m.type = kind
                m.linkname = link
                m.size = 1 if m.isfile() else 0
                out.addfile(m, io.BytesIO(b"x"))
        return path

    def test_extraction(self):
        path = self.archive([("a/f", tarfile.REGTYPE, ""), ("b", tarfile.SYMTYPE, "/a/f")])
        extract(path, self.root)
        self.assertEqual((self.root / "b").read_bytes(), b"x")
        self.assertEqual((self.root / "a/f").stat().st_mode & 0o777, 0o600)

    def test_malicious_archives(self):
        for name, typ, target in [
            ("../escape", tarfile.REGTYPE, ""),
            ("/abs", tarfile.REGTYPE, ""),
            ("x", tarfile.SYMTYPE, "../../escape"),
            ("z", tarfile.LNKTYPE, "../escape"),
            ("fifo", tarfile.FIFOTYPE, ""),
            ("device", tarfile.CHRTYPE, ""),
        ]:
            with self.assertRaises(ValueError):
                extract(self.archive([(name, typ, target)]), self.root)
        with self.assertRaises(ValueError):
            extract(
                self.archive([("a", tarfile.SYMTYPE, "home"), ("a/write", tarfile.REGTYPE, "")]),
                self.root,
            )
        with self.assertRaises(ValueError):
            extract(self.archive([("b", tarfile.REGTYPE, "")]), self.root, limit=0)

    def test_checksum(self):
        image = self.work / "img"
        with patch("subprocess.run") as run:
            run.side_effect = lambda args, **kwargs: atomic(
                Path(args[args.index("-o") + 1]), "wrong"
            )
            with self.assertRaises(ValueError):
                download("https://example.invalid/a", image, "a" * 64)
            self.assertFalse(image.exists())

    def test_preexisting_tree(self):
        with self.assertRaises(ValueError):
            install(SimpleNamespace(sha256="0" * 64), self.cfg, self.root)
        self.assertEqual(account(self.root)[1], "1000")

    def test_backup_restore(self):
        apply(self.root)
        atomic(self.root / "home/dev/keep", "ok")
        with patch("installer.lifecycle.STATE", self.work):
            backup(self.root)
        path = next(self.work.glob("private-*.tar.gz"))
        a = SimpleNamespace(
            cmd="restore", image=str(path), sha256=digest(path), signature=None, keyring=None
        )
        dest = self.work / "new"
        with (
            patch("installer.lifecycle.preflight"),
            patch("installer.lifecycle.launch", return_value=0),
        ):
            install(a, self.cfg, dest)
        self.assertEqual((dest / "home/dev/keep").read_text(), "ok")

    def test_reject_impostor_root(self):
        atomic(self.root / "etc/passwd", "root:x:1000:1000::/root:/bin/bash\n")
        with self.assertRaises(ValueError):
            account(self.root, "root")

    def test_pacman_lock(self):
        atomic(self.root / "usr/bin/pacman", "")
        atomic(self.root / "etc/pacman.conf", (BASE / "configs/pacman.conf").read_bytes())
        atomic(self.root / "etc/pacman.d/mirrorlist", (BASE / "configs/mirrorlist").read_bytes())
        atomic(self.root / "var/lib/pacman/db.lck", "locked")
        with self.assertRaisesRegex(ValueError, "Pacman locked"):
            packages.policy(self.root)

    def test_deactivate_only(self):
        from installer import lifecycle

        with (
            patch.object(lifecycle, "STATE", self.work),
        ):
            a = SimpleNamespace(cmd="uninstall", deactivate=False)
            with self.assertRaises(ValueError):
                lifecycle.lifecycle(a, self.cfg, SimpleNamespace(root=self.root))
            a.deactivate = True
            lifecycle.lifecycle(a, self.cfg, SimpleNamespace(root=self.root))
        saved = next(self.work.glob("deactivated-*"))
        self.assertEqual(account(saved)[1], "1000")
        self.assertFalse(self.root.exists())

    def test_interrupted_update(self):
        for name in ["etc/pacman.d/gnupg/trustdb.gpg", "usr/bin/pacman", "etc/os-release"]:
            atomic(self.root / name, "")
        atomic(self.root / "etc/pacman.d/mirrorlist", (BASE / "configs/mirrorlist").read_bytes())
        atomic(self.root / "etc/pacman.conf", (BASE / "configs/pacman.conf").read_bytes())
        with (
            patch("core.packages.launch", side_effect=subprocess.CalledProcessError(1, "pacman")),
            self.assertRaises(subprocess.CalledProcessError),
        ):
            packages.update(self.root, self.cfg)
        with self.assertRaises(ValueError):
            packages.update(self.root, self.cfg)
        with patch("core.packages.launch") as launch_mock:
            packages.update(self.root, self.cfg, resume=True)
            self.assertIn("-Syu", launch_mock.call_args_list[1].args[2])
        self.assertFalse((self.root / "var/lib/milk/pending.json").exists())
        atomic(self.root / "etc/pacman.conf", "SigLevel = Never")
        with self.assertRaises(ValueError):
            packages.policy(self.root)


if __name__ == "__main__":
    unittest.main()
