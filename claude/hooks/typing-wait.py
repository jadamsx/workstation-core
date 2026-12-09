#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import shlex
import sys
import time
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from herdr_reports import wait_for_input  # noqa: E402

OPERATORS = set(";&|\n")
BUDGET_S = 300


def targets(command: str) -> list[str]:
    lex = shlex.shlex(command, posix=True, punctuation_chars=";&|\n")
    lex.whitespace, lex.whitespace_split = " \t\r", True
    parts, part = [], []
    for token in lex:
        if set(token) <= OPERATORS:
            parts.append(part)
            part = []
        else:
            part.append(token)
    parts.append(part)
    found = (os.path.expandvars(p[3]) for p in parts if p[:3] == ["herdr", "agent", "prompt"] and len(p) > 3)
    return [t for t in found if "$" not in t and not t.startswith("-")]


def handle(raw: str, wait: Callable[[str, float], object] = wait_for_input,
           now: Callable[[], float] = time.monotonic) -> None:
    command = (json.loads(raw).get("tool_input") or {}).get("command", "")
    start = now()
    for pane in targets(command):
        left = BUDGET_S - (now() - start)
        if left <= 0:
            return
        wait(pane, limit=left)


def main() -> int:
    try:
        handle(sys.stdin.read())
    except Exception as exc:
        # A broken wait must not hold the message back; the send still happens.
        print(f"typing-wait failed, sending anyway: {exc!r}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
