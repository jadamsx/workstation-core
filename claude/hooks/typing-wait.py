#!/usr/bin/env python3
"""PreToolUse hook: hold a `herdr agent prompt` until its target's input box is free.

The message would otherwise land in the middle of a draft. The wait ends when the box has been
empty for 3 s, or after a draft has stopped changing for 60 s (it is saved and cleared first), or
after 5 minutes. Every path exits 0, so the message is always delivered.
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from herdr_reports import wait_for_input  # noqa: E402

PROMPT = re.compile(r"herdr\s+agent\s+prompt\s+(\S+)")


def targets(command: str) -> list[str]:
    return [os.path.expandvars(t.strip("'\"")) for t in PROMPT.findall(command)]


def handle(raw: str, wait: Callable[[str], object] = wait_for_input) -> None:
    command = (json.loads(raw).get("tool_input") or {}).get("command", "")
    for pane in targets(command):
        wait(pane)


def main() -> int:
    try:
        handle(sys.stdin.read())
    except Exception:
        # A broken wait must not hold the message back; the send still happens.
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
