"""Verify skill packages and their local log tools."""

from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
CAPTURE_SCRIPT = SKILLS / "lk-debug" / "scripts" / "capture_command.py"
COMPARE_SCRIPT = SKILLS / "lk-scheck" / "scripts" / "compare_runs.py"
LOCAL_LINK = re.compile(r"\]\(([^)\n]+)\)")


class SkillPackageTests(unittest.TestCase):
    def test_skill_names_and_descriptions(self):
        manifests = sorted(SKILLS.glob("*/SKILL.md"))
        self.assertTrue(manifests, "Expected at least one skill directory")
        for manifest in manifests:
            skill = manifest.parent
            with self.subTest(skill=skill.name):
                source = manifest.read_text(encoding="utf-8")
                sections = source.split("---\n", 2)
                self.assertEqual(len(sections), 3, "Expected YAML frontmatter")
                self.assertEqual(sections[0], "", "Frontmatter must start the file")
                fields = {}
                for line in sections[1].splitlines():
                    key, separator, value = line.partition(":")
                    if separator and key in {"name", "description"}:
                        self.assertNotIn(key, fields, f"Duplicate field: {key}")
                        fields[key] = value.strip().strip("\"'")
                self.assertRegex(skill.name, r"^lk-[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assertEqual(fields.get("name"), skill.name)
                self.assertTrue(fields.get("description"), "Missing description")

    def test_readme_install_examples_match_skills(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        commands = [line for line in readme.splitlines() if line.startswith("$skill-installer ")]
        discovered = {path.parent.name for path in SKILLS.glob("*/SKILL.md")}
        scopes = []
        for command in commands:
            with self.subTest(command=command):
                install_names = re.findall(r"\bskills/([a-z0-9-]+)", command)
                scope = set(install_names)
                self.assertTrue(scope)
                self.assertEqual(len(install_names), len(scope))
                self.assertLessEqual(scope, discovered)
                scopes.append(scope)
        self.assertIn(discovered, scopes, "Expected an example that installs the full package")

    def test_local_document_links_resolve(self):
        documents = [ROOT / "AGENTS.md", ROOT / "README.md", *(ROOT / "docs").rglob("*.md"), *SKILLS.rglob("*.md")]
        for document in documents:
            source = document.read_text(encoding="utf-8")
            for link in LOCAL_LINK.findall(source):
                target = unquote(link.strip().strip("<>").partition("#")[0])
                if not target or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                    continue
                with self.subTest(document=document.relative_to(ROOT), link=link):
                    self.assertTrue((document.parent / target).exists())

    def test_scheck_is_explicit_only(self):
        config = (SKILLS / "lk-scheck" / "agents" / "openai.yaml").read_text(encoding="utf-8")
        policy = re.search(r"(?m)^policy:[ \t]*\n((?:[ \t]+[^\n]*\n?)*)", config)
        self.assertIsNotNone(policy, "Expected a top-level policy block")
        self.assertRegex(policy[1], r"(?m)^[ \t]+allow_implicit_invocation:[ \t]+false[ \t]*$")

    def test_skill_icons_resolve_to_distinct_packaged_assets(self):
        small_icons = set()
        for manifest in sorted(SKILLS.glob("*/SKILL.md")):
            skill = manifest.parent
            config = (skill / "agents" / "openai.yaml").read_text(encoding="utf-8")
            interface = re.search(r"(?m)^interface:[ \t]*\n((?:[ \t]+[^\n]*\n?)*)", config)
            self.assertIsNotNone(interface, skill.name)
            for field in ("icon_small", "icon_large"):
                with self.subTest(skill=skill.name, field=field):
                    icon = re.search(rf'(?m)^  {field}:[ \t]+"([^"\n]+)"$', interface[1])
                    self.assertIsNotNone(icon)
                    relative = Path(icon[1])
                    self.assertFalse(relative.is_absolute())
                    asset = (skill / relative).resolve()
                    self.assertIn((skill / "assets").resolve(), asset.parents)
                    self.assertTrue(asset.is_file())
                    if field == "icon_small":
                        content = asset.read_bytes()
                        self.assertNotIn(content, small_icons)
                        small_icons.add(content)


class CaptureCommandTests(unittest.TestCase):
    def capture(self, child_code, expected_exit):
        with tempfile.TemporaryDirectory() as log_directory:
            # Confine raw logs to this test's temporary directory.
            launch = (
                "import runpy, sys, tempfile; tempfile.tempdir = sys.argv.pop(1); "
                "runpy.run_path(sys.argv.pop(1), run_name='__main__')"
            )
            result = subprocess.run(
                [
                    sys.executable, "-B", "-X", "utf8", "-c", launch, log_directory,
                    str(CAPTURE_SCRIPT), "--", sys.executable, "-u", "-c", child_code,
                ],
                capture_output=True,
                encoding="utf-8",
                timeout=20,
            )
            self.assertEqual(result.returncode, expected_exit, result.stderr)
            summary = result.stdout.splitlines()
            self.assertGreaterEqual(len(summary), 2, result.stdout)
            self.assertTrue(summary[0].startswith("log="), result.stdout)
            self.assertEqual(summary[1], f"exit={expected_exit}")
            log = Path(summary[0][len("log="):]).resolve()
            self.assertEqual(log.parent, Path(log_directory).resolve())
            return summary[2:], log.read_bytes()

    def test_success_keeps_full_output_in_log(self):
        excerpts, raw = self.capture(
            "import sys; print('build line\\n' * 2000); print('warning', file=sys.stderr)", 0
        )
        self.assertEqual(excerpts, [])
        self.assertEqual(raw.count(b"build line"), 2000)
        self.assertIn(b"warning", raw)

    def test_failure_keeps_exit_code_first_error_and_tail(self):
        excerpts, raw = self.capture(
            "import sys\n"
            "for n in range(12): print(f'build phase {n}')\n"
            "print('error TS2322: bad field', file=sys.stderr)\n"
            "for n in range(100): print(f'diagnostic noise {n}')\n"
            "print('Build stopped.')\n"
            "raise SystemExit(23)\n",
            23,
        )
        self.assertIn("13: error TS2322: bad field", excerpts)
        self.assertIn("114: Build stopped.", excerpts)
        self.assertLessEqual(len(excerpts), 7)
        self.assertEqual(raw.count(b"diagnostic noise"), 100)

    def test_failure_clips_long_lines_and_keeps_raw_bytes(self):
        excerpts, raw = self.capture(
            "import sys; sys.stdout.buffer.write(b'\\x1b[31mRuntimeError: failed ' "
            "+ b'x' * 20000 + b'\\xff\\nnext line\\n'); raise SystemExit(7)",
            7,
        )
        self.assertIn("RuntimeError: failed", excerpts[0])
        self.assertIn("2: next line", excerpts)
        self.assertLess(sum(map(len, excerpts)), 400)
        self.assertNotIn("\x1b", "\n".join(excerpts))
        self.assertTrue(raw.startswith(b"\x1b[31m"))
        self.assertIn(b"\xff", raw)


class CompareRunsTests(unittest.TestCase):
    def compare(self, baseline, candidate, *options):
        with tempfile.TemporaryDirectory() as directory:
            logs = []
            for name, record in (("baseline", baseline), ("candidate", candidate)):
                if isinstance(record, dict):
                    path = Path(directory) / f"{name}.json"
                    text = json.dumps(record)
                else:
                    path = Path(directory) / f"{name}.jsonl"
                    text = "\n".join(json.dumps(event) for event in record)
                path.write_text(text, encoding="utf-8-sig")
                logs.append(path)
            return subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(COMPARE_SCRIPT), *map(str, logs), *options],
                capture_output=True,
                encoding="utf-8",
            )

    def test_compares_usage_without_reprinting_log(self):
        baseline = [
            {"type": "item.completed", "item": {"text": "private transcript marker"}},
            {"type": "turn.completed", "usage": {"input_tokens": 160, "output_tokens": 40, "cached_input_tokens": 80}},
        ]
        candidate = [{"type": "turn.completed", "usage": {"input_tokens": 120, "output_tokens": 30}}]
        result = self.compare(baseline, candidate, "--baseline-seconds", "12.5", "--candidate-seconds", "10")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("private transcript marker", result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual(report["baseline"]["total_tokens"], 200)
        self.assertEqual(report["candidate"]["total_tokens"], 150)
        self.assertIsNone(report["delta"]["cached_input_tokens"])
        self.assertEqual(report["delta"]["total_tokens"], -50)
        self.assertEqual(report["delta"]["elapsed_seconds"], -2.5)

    def test_compares_portable_usage_summaries(self):
        baseline = {"input_tokens": 160, "output_tokens": 40, "cached_input_tokens": 80}
        candidate = {"input_tokens": 120, "output_tokens": 30, "cached_input_tokens": None}
        result = self.compare(baseline, candidate)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["baseline"]["cached_input_tokens"], 80)
        self.assertIsNone(report["candidate"]["cached_input_tokens"])
        self.assertEqual(report["delta"]["total_tokens"], -50)
        self.assertIsNone(report["delta"]["elapsed_seconds"])

    def test_rejects_runs_without_one_usable_completion(self):
        good = {"type": "turn.completed", "usage": {"input_tokens": 70, "output_tokens": 18}}
        for events in ([], [{"type": "turn.failed"}], [good, good], [{"type": "turn.completed", "usage": {}}]):
            with self.subTest(events=events):
                result = self.compare([good], events)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
