import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[2] / "claude/hooks/pane-stage.py"
spec = importlib.util.spec_from_file_location("pane_stage", HOOK)
pane_stage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pane_stage)

PANE = "w19:pQ"
REPORT = ["pane", "report-metadata", PANE, "--source", "workstation", "--token"]


def prompt(text: str) -> str:
    return json.dumps({"hook_event_name": "UserPromptSubmit", "prompt": text})


def skill(name: str, args: str = "") -> str:
    return json.dumps({"tool_name": "Skill", "tool_input": {"skill": name, "args": args}})


class PaneStageTest(unittest.TestCase):
    def herdr_calls(self, raw: str, pane: str | None = PANE) -> list[list[str]]:
        calls: list[list[str]] = []
        pane_stage.handle(raw, pane, lambda argv, **kw: calls.append(argv))
        return [argv[1:] for argv in calls]

    def test_plan_skill_reports_plan_stage(self) -> None:
        self.assertEqual(self.herdr_calls(skill("plan-task")), [REPORT + ["stage=\u270e plan"]])

    def test_loop_reports_first_arg_word(self) -> None:
        self.assertEqual(self.herdr_calls(skill("loop", "/build x")), [REPORT + ["stage=\u2692 build"]])

    def test_plugin_prefix_is_stripped(self) -> None:
        self.assertEqual(self.herdr_calls(skill("workstation:verify-self")), [REPORT + ["stage=\u2315 verify"]])

    def test_plan_fix_maps_to_threads(self) -> None:
        self.assertEqual(self.herdr_calls(skill("plan-fix")), [REPORT + ["stage=\u2709 threads"]])

    def test_unknown_skill_reports_its_name(self) -> None:
        self.assertEqual(self.herdr_calls(skill("tidy")), [REPORT + ["stage=\u2022 tidy"]])

    def test_no_pane_makes_no_call(self) -> None:
        self.assertEqual(self.herdr_calls(skill("build"), pane=None), [])

    def test_other_tools_make_no_call(self) -> None:
        raw = json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls"}})
        self.assertEqual(self.herdr_calls(raw), [])

    def test_hook_exits_zero_without_herdr(self) -> None:
        env = {**os.environ, "HERDR_PANE_ID": PANE, "HERDR_BIN_PATH": "/nonexistent/herdr"}
        result = subprocess.run(
            [sys.executable, str(HOOK)], input=skill("build"), text=True,
            capture_output=True, env=env, timeout=10,
        )
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_hook_passes_argv_to_herdr(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            record = Path(tmp) / "argv.txt"
            fake = Path(tmp) / "herdr"
            fake.write_text(f"#!/bin/sh\nprintf '%s\\n' \"$@\" > {record}\n")
            fake.chmod(0o755)
            env = {**os.environ, "HERDR_PANE_ID": PANE, "HERDR_BIN_PATH": str(fake)}
            subprocess.run(
                [sys.executable, str(HOOK)], input=skill("loop", "/build x"), text=True,
                capture_output=True, env=env, timeout=10,
            )
            self.assertEqual(record.read_text().splitlines(), REPORT + ["stage=\u2692 build"])

    def test_typed_plan_command_reports_plan_stage(self) -> None:
        self.assertEqual(self.herdr_calls(prompt("/plan-task x")), [REPORT + ["stage=\u270e plan"]])

    def test_typed_loop_reports_wake_stage(self) -> None:
        self.assertEqual(self.herdr_calls(prompt("/loop build p")), [REPORT + ["stage=\u2692 build"]])

    def test_typed_clear_and_path_prompts_make_no_call(self) -> None:
        for text in ("/clear", "/Users/me/file.py please read", "/tidy"):
            with self.subTest(text=text):
                self.assertEqual(self.herdr_calls(prompt(text)), [])

    def test_prompt_without_slash_makes_no_call(self) -> None:
        self.assertEqual(self.herdr_calls(prompt("build the thing")), [])



if __name__ == "__main__":
    unittest.main()
