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

    def test_orchestration_routes_match_available_roles(self):
        setup = (ROOT / "SETUP.md").read_text(encoding="utf-8")
        heading = "Автоматическая оркестрация"
        section = setup.split("## " + heading + "\n", 1)[1].split("\n## ", 1)[0]
        roles = {line.split("`")[1] for line in section.splitlines()
                 if line.startswith("| ") and "| `" in line}
        self.assertEqual(roles, {p.stem for p in (ROOT / "plugin/agents").glob("*.md")})
        for rel in ("rules/session.md", "plugin/skills/git-docs/SKILL.md"):
            instruction = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(heading, instruction)
            self.assertIn("SETUP.md", instruction)

    def test_codex_roles_and_dispatch(self):
        roles = read(ROOT / "adapters/codex/roles.json")
        self.assertEqual(set(roles), {p.stem for p in (ROOT / "plugin/agents").glob("*.md")})
        self.assertTrue(read(ROOT / "profile.json")["codex_roles"])
        self.assertIn("adapters/codex/dispatch.md", (ROOT / "SETUP.md").read_text(encoding="utf-8"))
        instructions = (ROOT / "adapters/codex/dispatch.md").read_text(encoding="utf-8")
        for marker in ("codex-role", "--complex", "researcher", "validator",
                       "model_reasoning_effort", "наследован", "ревью"):
            self.assertIn(marker, instructions)
        for role in ("code-reviewer", "req-reviewer"):
            self.assertEqual(roles[role], {"model": "gpt-6.3-astra", "effort": "high", "complex": "xhigh"})

    def test_skill_headers(self):
        for name in ("handoff", "bug-report", "meeting-notes", "regression-report", "git-docs"):
            path = ROOT / "plugin/skills" / name / "SKILL.md"
            header = yaml.safe_load(path.read_text(encoding="utf-8").split("---", 2)[1])
            self.assertEqual(header["name"], name)
            self.assertTrue(header["description"].strip())
