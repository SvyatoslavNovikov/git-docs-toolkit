"""Cross-check role overrides against the shared Markdown sources."""
import json
from pathlib import Path
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class RoleTests(unittest.TestCase):
    def test_metadata_by_client(self):
        names = {path.stem for path in (ROOT / "plugin/agents").glob("*.md")}
        for name in ("claude", "cursor"):
            roles = read(ROOT / "adapters" / name / "roles.json")
            self.assertEqual(set(roles), names)
            for role, settings in roles.items():
                with self.subTest(role=role, client=name):
                    if name == "claude":
                        self.assertIn(settings["model"], {"sonnet", "opus"})
                        if role.endswith("-reviewer"):
                            self.assertEqual(settings["model"], "opus")
                            self.assertFalse({"Edit", "Write"} & set(settings["tools"].split(", ")))
                    else:
                        self.assertTrue(settings["model"].startswith("grok-"))

    def test_edits_pin_exactly_one_phrase(self):
        for name in ("claude", "cursor"):
            for rel, changes in read(ROOT / "adapters" / name / "edits.json").items():
                body = (ROOT / "plugin" / rel).read_text(encoding="utf-8")
                for old, new in changes:
                    self.assertEqual(body.count(old), 1)
                    self.assertTrue(new)

    def test_skill_headers(self):
        for name in ("handoff", "bug-report", "meeting-notes", "regression-report", "git-docs"):
            path = ROOT / "plugin/skills" / name / "SKILL.md"
            header = yaml.safe_load(path.read_text(encoding="utf-8").split("---", 2)[1])
            self.assertEqual(header["name"], name)
            self.assertTrue(header["description"].strip())
