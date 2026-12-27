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
