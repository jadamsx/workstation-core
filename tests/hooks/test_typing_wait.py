import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "lib"))
import herdr_reports  # noqa: E402

HOOK = REPO / "claude/hooks/typing-wait.py"
spec = importlib.util.spec_from_file_location("typing_wait", HOOK)
typing_wait = importlib.util.module_from_spec(spec)
spec.loader.exec_module(typing_wait)

DIM = "\x1b[2m"
RESET = "\x1b[0m"


class Clock:
    def __init__(self) -> None:
        self.t = 0.0

    def now(self) -> float:
        return self.t

    def pause(self, seconds: float) -> None:
        self.t += seconds


class WaitForInputTest(unittest.TestCase):
    def wait(self, read, clock: Clock) -> list[tuple[str, str]]:
        holds: list[tuple[str, str]] = []
        herdr_reports.wait_for_input(
            "w1:p1", read=lambda pane: read(clock.t), hold=lambda pane, text: holds.append((pane, text)),
            now=clock.now, pause=clock.pause,
        )
        return holds

    def test_empty_box_sends_after_three_seconds(self) -> None:
        clock = Clock()
        holds = self.wait(lambda t: "", clock)
        self.assertEqual(clock.t, 3)
        self.assertEqual(holds, [])

    def test_changing_text_is_held_until_five_minutes(self) -> None:
        clock = Clock()
        holds = self.wait(lambda t: f"draft {t}", clock)
        self.assertEqual(clock.t, 300)
        self.assertEqual(len(holds), 1)

    def test_text_that_stops_changing_is_held_sixty_seconds_after_last_change(self) -> None:
        clock = Clock()
        holds = self.wait(lambda t: f"draft {min(int(t), 100)}", clock)
        self.assertEqual(clock.t, 160)
        self.assertEqual(holds, [("w1:p1", "draft 100")])

    def test_unchanged_text_is_held_after_sixty_seconds(self) -> None:
        clock = Clock()
        holds = self.wait(lambda t: "half a message", clock)
        self.assertEqual(clock.t, 60)
        self.assertEqual(holds, [("w1:p1", "half a message")])


class InputTextTest(unittest.TestCase):
    def read(self, screen: str) -> str:
        done = subprocess.CompletedProcess([], 0, stdout=screen, stderr="")
        with mock.patch.object(herdr_reports.subprocess, "run", return_value=done):
            return herdr_reports.input_text("w1:p1")

    def test_typed_text_is_read(self) -> None:
        self.assertEqual(self.read("❯ fix the build\n──────\n"), "fix the build")

    def test_bare_prompt_is_empty(self) -> None:
        self.assertEqual(self.read("❯\n──────\n"), "")

    def test_dim_placeholder_is_empty(self) -> None:
        self.assertEqual(self.read(f"❯ {DIM}Try \"fix the tests\"{RESET}\n──────\n"), "")

    def test_text_after_placeholder_is_read(self) -> None:
        self.assertEqual(self.read(f"❯ {DIM}hint{RESET}typed\n──────\n"), "typed")

    def test_no_prompt_line_is_empty(self) -> None:
        self.assertEqual(self.read("plain shell output\n"), "")


class HoldDraftTest(unittest.TestCase):
    def test_hold_saves_clears_and_flags(self) -> None:
        calls: list[list[str]] = []
        with tempfile.TemporaryDirectory() as state, mock.patch.dict(os.environ, {"XDG_STATE_HOME": state}):
            path = herdr_reports.hold_draft(
                "w1:p1", "half a message", run=lambda argv, **kw: calls.append(argv)
            )
            self.assertIn(["herdr", "pane", "send-keys", "w1:p1", "ctrl+u"], calls)
            notice = [argv for argv in calls if argv[:3] == ["herdr", "notification", "show"]]
            self.assertEqual(len(notice), 1)
            self.assertIn(f"draft saved to {path}, message delivered", notice[0])
            self.assertEqual(path.read_text(), "half a message")
            self.assertEqual(path.parent, Path(state) / "workstation/drafts")


class HookTest(unittest.TestCase):
    def targets(self, command: str, env: dict[str, str] | None = None) -> list[str]:
        raw = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
        waited: list[str] = []
        with mock.patch.dict(os.environ, env or {}):
            typing_wait.handle(raw, wait=waited.append)
        return waited

    def test_plain_command_waits_for_nothing(self) -> None:
        self.assertEqual(self.targets("ls -la"), [])

    def test_prompt_target_is_waited_on(self) -> None:
        self.assertEqual(self.targets("herdr agent prompt w1:p2 'hello'"), ["w1:p2"])

    def test_variable_target_is_expanded(self) -> None:
        self.assertEqual(self.targets('herdr agent prompt "$WORK" hi', {"WORK": "w9:pA"}), ["w9:pA"])

    def test_error_exits_zero(self) -> None:
        raw = json.dumps({"tool_name": "Bash", "tool_input": {"command": "herdr agent prompt w1:p1 hi"}})
        with mock.patch.object(sys, "stdin", io.StringIO(raw)), \
                mock.patch.object(herdr_reports.subprocess, "run", side_effect=OSError("no herdr")):
            self.assertEqual(typing_wait.main(), 0)


if __name__ == "__main__":
    unittest.main()
