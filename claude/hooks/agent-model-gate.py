#!/usr/bin/env python3
"""Refuse Agent spawns that would run on the session model or on the wrong model for the agent.

Subagents never run on the session model; they burn the usage budget.
An agent whose definition pins a `model:` may omit `model` (the pin applies) or repeat it.
Opus is allowed by explicit override only for the agents in MODEL_CONFIG["opus_override"]. Forks always inherit and pass.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from hook_config import load

MODEL_CONFIG = {
    "cheap": {"sonnet", "haiku"},
    "opus_override": set(load().get("opus_override", [])),
    "builtin_default_sonnet": {"explore": "haiku", "plan": "sonnet", "claude": "sonnet"},
}
CHEAP = MODEL_CONFIG["cheap"]
OPUS_OVERRIDE = MODEL_CONFIG["opus_override"]
BUILTIN_DEFAULT_SONNET = MODEL_CONFIG["builtin_default_sonnet"]
AGENT_DIRS = (Path.home() / ".claude" / "agents", Path.home() / ".claude" / "plugins")
MODEL_LINE = re.compile(r"^model:\s*([\w.-]+)\s*$", re.MULTILINE)


def pinned_model(agent: str) -> str | None:
    name = agent.split(":")[-1]
    for root in AGENT_DIRS:
        for path in root.rglob(f"{name}.md"):
            if path.parent.name != "agents":
                continue
            head = path.read_text(errors="ignore").split("---", 2)
            match = MODEL_LINE.search(head[1] if len(head) > 2 else "")
            if match:
                return match.group(1)
    return None


def is_bare_builtin(agent: str) -> bool:
    return (
        ":" not in agent
        and agent.lower() in BUILTIN_DEFAULT_SONNET
        and not (AGENT_DIRS[0] / f"{agent}.md").exists()
    )


def block(message: str) -> None:
    print(f"Agent spawn blocked: {message}", file=sys.stderr)
    sys.exit(2)


def full_id_alias(model: str | None) -> str | None:
    if not model or not model.startswith("claude-"):
        return None
    match = re.search(r"opus|sonnet|haiku", model)
    return match.group(0) if match else None


def allow(tool_input: dict, rewritten: bool) -> None:
    if rewritten:
        allow_with_default(tool_input, tool_input["model"])
    sys.exit(0)


def allow_with_default(tool_input: dict, model: str) -> None:
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "allow",
                    "updatedInput": {**tool_input, "model": model},
                }
            }
        )
    )
    sys.exit(0)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)
    if payload.get("tool_name") != "Agent":
        sys.exit(0)
    tool_input = payload.get("tool_input") or {}
    agent = tool_input.get("subagent_type") or "general-purpose"
    if agent == "fork":
        sys.exit(0)
    alias = full_id_alias(tool_input.get("model"))
    if alias:
        tool_input = {**tool_input, "model": alias}
    model = tool_input.get("model")
    pin = pinned_model(agent)
    name = agent.split(":")[-1]

    if model is None and is_bare_builtin(agent):
        allow_with_default(tool_input, BUILTIN_DEFAULT_SONNET[agent.lower()])
    if pin and model in (None, pin):
        allow(tool_input, alias is not None)
    if model is None:
        allow_with_default(tool_input, "sonnet")
    if model == "opus" and name in OPUS_OVERRIDE:
        allow(tool_input, alias is not None)
    if model in CHEAP:
        allow(tool_input, alias is not None)
    if pin:
        block(
            f"{agent} is pinned to {pin}; omit model or pass {pin!r} (opus only for {sorted(OPUS_OVERRIDE) or 'none'})."
        )
    block(
        f'model={model!r} for {agent}. Unpinned subagents must name model: "sonnet" (edits, reviews) '
        'or "haiku" (search, bulk reads), never the session model.'
    )


if __name__ == "__main__":
    main()
