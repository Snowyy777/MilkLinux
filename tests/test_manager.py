"""Keep Android's fixed intents in sync with the actual Python CLI."""

import re
import unittest
from xml.etree import ElementTree

from cli.main import parser
from core.runtime import BASE

MAIN = BASE / "android/app/src/main"


class ManagerContract(unittest.TestCase):
    def test_real_commands_parse(self):
        source = (MAIN / "java/org/milklinux/manager/Commands.kt").read_text()
        commands = re.findall(r"\b[A-Z_]+\((?:true|false), ([^)]*)\)", source)
        self.assertGreaterEqual(len(commands), 11)
        cli = parser()
        for command in commands:
            args = re.findall(r'"([^"]+)"', command)
            if args != ["list"]:
                args[1:1] = ["--name", "lab"]
            self.assertEqual(cli.parse_args(args).cmd, args[0])

    def test_private_result_receiver_and_locales(self):
        tree = ElementTree.parse(MAIN / "AndroidManifest.xml")
        android = "{http://schemas.android.com/apk/res/android}"
        receiver = tree.find("application/receiver")
        self.assertEqual(receiver.get(android + "exported"), "false")
        self.assertEqual(receiver.get(android + "name"), ".CommandResult")
        self.assertEqual(
            [item.get(android + "name") for item in tree.findall("uses-permission")],
            ["com.termux.permission.RUN_COMMAND"],
        )
        labels = [
            {
                x.get("name")
                for x in ElementTree.parse(MAIN / "res" / loc / "strings.xml").findall("string")
                if x.text
            }
            for loc in ("values", "values-pt-rBR")
        ]
        self.assertEqual(*labels)
        self.assertIn("timeout", labels[0])
