import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core.packages import valid_name
from core.runtime import atomic
from core.services import definitions, order, rotate
from core.session import record, sessions
from desktop.control import arguments
from desktop.style import read


class Controls(unittest.TestCase):
    def test_graph(self):
        data = {"one": {"needs": ["two", "three"]}, "two": {"needs": ["three"]}, "three": {}}
        self.assertEqual(order(data, "one"), ["three", "two", "one"])
        data["three"]["needs"] = ["one"]
        with self.assertRaises(ValueError):
            order(data, "one")
        for key, row in definitions().items():
            self.assertIn(key, order(definitions(), key))
            self.assertGreater(row["port"], 1023)

    def test_rotation(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "test.log"
            atomic(f, b"x" * 524288)
            rotate(f)
            self.assertFalse(f.exists())
            self.assertEqual(f.with_suffix(".old").stat().st_size, 524288)

    def test_sessions(self):
        with tempfile.TemporaryDirectory() as tmp, patch("builtins.print") as show:
            with record(Path(tmp)):
                sessions(Path(tmp))
            sessions(Path(tmp))
            show.assert_called_once()

    def test_store(self):
        for name in ("--config", "invalid/name", "bad name", ";echo", "", None):
            self.assertFalse(valid_name(name))
        self.assertTrue(valid_name("gcc-libs"))
        self.assertEqual(arguments("store search ?", "ab c", "full")[-1], "ab c")
        with self.assertRaises(ValueError):
            arguments("store install ?", "--help", "full")

    def test_appearance(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(read(Path(tmp))["theme"], "MilkDark")
            atomic(Path(tmp) / "appearance.json", json.dumps({"theme": "../../bad"}))
            with self.assertRaises(ValueError):
                read(Path(tmp))


class Repository(unittest.TestCase):
    def test_signed_channel(self):
        from core.repository import current, render
        from core.runtime import BASE

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = (BASE / "configs/pacman.conf").read_text()
            section = render("nightly", "https://example.org/repo")
            atomic(root / "etc/pacman.conf", base + section)
            self.assertEqual(current(root), section)
            atomic(root / "etc/pacman.conf", base + section.replace("Required", "Never"))
            with self.assertRaises(ValueError):
                current(root)
        for url in (
            "http://example.org",
            "https://example.org/..",
            "https://example.org\nServer = x",
        ):
            with self.assertRaises(ValueError):
                render("beta", url)
