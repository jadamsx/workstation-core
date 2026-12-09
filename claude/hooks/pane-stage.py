#!/usr/bin/env python3
"""PreToolUse and UserPromptSubmit hook: name the running skill in this pane's herdr sidebar.

For a Skill call, or a typed slash command in a prompt (only a known stage or `plan-*`), reports
a stage label for the pane in HERDR_PANE_ID. Outside herdr it does nothing. It never blocks:
any failure is ignored and it exits 0 with no output.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Callable

TIMEOUT_S = 2
Runner = Callable[..., object]

# Single-width symbols keep the sidebar rows aligned.
LABELS = {
    "build": "\u2692 build",
    "verify-self": "\u2315 verify",
    "verify-change": "\u2315 verify",
    "verify-mr": "\u2315 verify",
    "verify-plan": "\u2315 verify",
    "verify-comments": "\u2709 threads",
    "plan-fix": "\u2709 threads",
    "babysit": "\u26f5 babysit",
    "babysit-mr": "\u26f5 babysit",
    "babysit-to-merge": "\u26f5 babysit",
    "standup": "\u2615 standup",
}


def skill_name(tool_input: dict) -> str:
    skill = str(tool_input.get("skill", "")).rpartition(":")[2]
    if skill != "loop":
        return skill
    words = str(tool_input.get("args", "")).split()
    return words[0].lstrip("/") if words else skill


def typed_command(prompt: str) -> dict:
    words = prompt[1:].split(maxsplit=1)
    if not prompt.startswith("/") or not words:
        return {}
    return {"skill": words[0], "args": words[1] if len(words) > 1 else ""}


def label(name: str) -> str:
    if name in LABELS:
        return LABELS[name]
    if name.startswith("plan-"):
        return "\u270e plan"
    return f"\u2022 {name}"


def handle(raw: str, pane: str | None, run: Runner = subprocess.run) -> None:
    if not pane:
        return
    payload = json.loads(raw)
    if payload.get("hook_event_name") == "UserPromptSubmit":
        tool_input = typed_command(str(payload.get("prompt", "")))
    elif payload.get("tool_name") == "Skill":
        tool_input = payload.get("tool_input") or {}
    else:
        return
    name = skill_name(tool_input)
    if not name:
        return
    if payload.get("hook_event_name") == "UserPromptSubmit" and not (
        name in LABELS or name.startswith("plan-")
    ):
        return
    herdr = os.environ.get("HERDR_BIN_PATH") or "herdr"
    run(
        [herdr, "pane", "report-metadata", pane, "--source", "workstation",
         "--token", f"stage={label(name)}"],
        timeout=TIMEOUT_S, capture_output=True, check=False,
    )


def main() -> int:
    try:
        handle(sys.stdin.read(), os.environ.get("HERDR_PANE_ID"))
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
