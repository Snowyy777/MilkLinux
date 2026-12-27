import json
import tempfile
import unittest
from pathlib import Path

from core.extensions import decode
from core.runtime import BASE


class Extensions(unittest.TestCase):
    def setUp(self):
        self.path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "example.json"
        self.data = json.loads((BASE / "extensions/example.json").read_text())

    def save(self):
        self.path.write_text(json.dumps(self.data))

    def test_reviewed_hash(self):
        self.save()
        _, sha = decode(self.path, version="0.2.0-alpha.1")
        self.data["data"]["argv"].append("x")
        self.save()
        with self.assertRaises(ValueError):
            decode(self.path, sha, version="0.2.0-alpha.1")

    def test_incompatibility(self):
        self.save()
        with self.assertRaises(ValueError):
            decode(self.path, version="1.2.3")

    def test_invalid_fields(self):
        for kind, data in (
            ("command", {"argv": ["../bad"]}),
            ("service", {"port": 80}),
            ("profile", {"packages": ["--config"]}),
            ("template", {"file": "../escape", "content": "fail"}),
            ("integration", {"action": "paste"}),
        ):
            self.data.update(kind=kind, data=data)
            self.save()
            with self.assertRaises(ValueError):
                decode(self.path, version="0.2.0")
