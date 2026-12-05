"""Tests for export_workbench.py (stdlib unittest, no network)."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import export_workbench as ew  # noqa: E402


def make_source(root: Path) -> None:
    agent = root / "agents" / "0122d42a-3f9c-40a7-8dbd-d54d7b49f7a6"
    agent.mkdir(parents=True)
    (agent / "profile.json").write_text(
        json.dumps(
            {
                "name": "front-door",
                "description": "talk to alice@example.com about /Users/alice/work",
                "harness": "temporal",
            }
        ),
        encoding="utf-8",
    )
    skill = root / "managed-skills" / "booking" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("---\nname: Booking\ndescription: book things\n---\nsecret body\n")

    flow = root / "workflows" / "dispatch" / "SKILL.md"
    flow.parent.mkdir(parents=True)
    flow.write_text(
        "---\nname: Dispatch\ndescription: >-\n  route work to jev on nas-mini\n---\nbody\n",
        encoding="utf-8",
    )
    (root / "configs").mkdir()
    (root / "configs" / "settings.json").write_text(
        json.dumps({"api_key": "sk-abcdefghijklmnopqrst", "theme": "dark"}),
        encoding="utf-8",
    )


class ExportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        make_source(self.source)
        self.out = self.root / "out"

    def tearDown(self):
        self.tmp.cleanup()

    def test_redacts_and_omits_private_material(self):
        code = ew.main(
            [
                str(self.source),
                "--out",
                str(self.out),
                "--redact-term",
                "jev",
            ]
        )
        self.assertEqual(code, 0)

        workbench = json.loads((self.out / "workbench.json").read_text())
        agent = workbench["agents"][0]
        self.assertNotIn("alice@example.com", agent["description"])
        self.assertNotIn("/Users/alice", agent["description"])
        self.assertNotEqual(agent["id"], "0122d42a-3f9c-40a7-8dbd-d54d7b49f7a6")
        self.assertTrue(agent["id"].startswith("id-"))

        # installed skills are opt-in; user workflows are always exported
        self.assertEqual(workbench["skill_count"], 1)
        self.assertEqual(workbench["skills"], [])
        self.assertFalse((self.out / "skills").exists())
        self.assertEqual(workbench["workflows"][0]["name"], "Dispatch")
        self.assertNotIn("jev", workbench["workflows"][0]["description"])

        # conversations/configs are never copied
        self.assertFalse((self.out / "conversations").exists())
        self.assertFalse((self.out / "configs").exists())

    def test_front_matter_folding(self):
        meta = ew.read_front_matter(self.source / "workflows" / "dispatch" / "SKILL.md")
        self.assertEqual(meta["name"], "Dispatch")
        self.assertEqual(meta["description"], "route work to jev on nas-mini")

    def test_check_fails_on_leak(self):
        out = self.root / "leaky"
        out.mkdir()
        (out / "note.md").write_text("mail bob@example.com", encoding="utf-8")
        self.assertEqual(ew.main(["--check", "--out", str(out)]), 1)

        clean = self.root / "clean"
        clean.mkdir()
        (clean / "note.md").write_text("nothing here", encoding="utf-8")
        self.assertEqual(ew.main(["--check", "--out", str(clean)]), 0)

    def test_config_drops_secret_keys(self):
        redactor = ew.Redactor()
        cleaned = redactor.config({"api_key": "x", "token": "y", "theme": "dark"})
        self.assertEqual(cleaned, {"theme": "dark"})


if __name__ == "__main__":
    unittest.main()
