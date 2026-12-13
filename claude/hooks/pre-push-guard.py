#!/usr/bin/env python3
"""Block `git push` until the project's pre-commit hooks pass on the diff against origin/HEAD."""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys

TIMEOUT_S = 25
PASS_FILE = "verify-self-pass"
PASS_REASON = "run /verify-self first; the first push of a branch needs its pass at HEAD"
MR_PASS_REASON = "run /verify-self first; an MR opens only with its pass at HEAD"
VERDICT_FILE = "verify-verdict"
VERDICT_REASON = "the first push or MR needs the claim-prover verdict at HEAD in the git dir's verify-verdict"
VERDICT_FIX = "Run claim-prover in whole-change mode (the verify-self skill does); it writes the file on PASS or NOENV."
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?.*?\n\1\b", re.DOTALL)
ENV_ASSIGN = re.compile(r"^[A-Za-z_]\w*=")
PREFIXES = {"sudo", "command", "xargs", "exec", "env"}
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}


def block(reason: str, fix: str) -> None:
    print(f"{reason}\n\n{fix}", file=sys.stderr)
    sys.exit(2)


def command_parts(command: str) -> list[list[str]]:
    """Token lists of each command in the text, heredoc bodies dropped and quoted text kept whole."""
    parts, buf, quote, i = [], "", "", 0
    text = HEREDOC.sub("", command)
    while i < len(text):
        ch = text[i]
        if ch == "\\" and quote != "'":
            buf += text[i : i + 2]
            i += 2
            continue
        if quote:
            quote = "" if ch == quote else quote
        elif ch in "'\"":
            quote = ch
        elif ch in ";&|()\n":
            parts.append(buf)
            buf = ""
            i += 1
            continue
        buf += ch
        i += 1
    parts.append(buf)
    result = []
    for part in parts:
        try:
            tokens = shlex.split(part)
        except ValueError:
            tokens = part.split()
        while tokens and (ENV_ASSIGN.match(tokens[0]) or tokens[0] in PREFIXES):
            tokens = tokens[1:]
        if tokens and os.path.basename(tokens[0]) in ("bash", "sh") and "-c" in tokens[:-1]:
            result.extend(command_parts(tokens[tokens.index("-c") + 1]))
        elif tokens:
            result.append(tokens)
    return result


def git_subcommand(tokens: list[str]) -> tuple[str, list[str]]:
    if os.path.basename(tokens[0]) != "git":
        return "", []
    i = 1
    while i < len(tokens):
        if tokens[i] in GIT_OPTIONS_WITH_VALUE:
            i += 2
        elif tokens[i].startswith("-"):
            i += 1
        else:
            return tokens[i], tokens[i + 1 :]
    return "", []


def push_args(command: str) -> list[str] | None:
    for tokens in command_parts(command):
        sub, args = git_subcommand(tokens)
        if sub == "push":
            return args
    return None


def push_dir(command: str, cwd: str) -> str:
    """The repo the push runs in: a leading `cd <dir>` or `git -C <dir>` wins over the session cwd."""
    try:
        parts = shlex.split(command)
    except ValueError:
        parts = command.split()
    target = cwd
    for i, part in enumerate(parts[:-1]):
        nxt = os.path.expanduser(parts[i + 1])
        if part == "cd":
            target = os.path.join(target, nxt)
        elif part == "-C" and i > 0 and parts[i - 1] == "git":
            target = os.path.join(target, nxt)
        elif part == "push":
            break
    return os.path.normpath(target)


def tool_args(command: str, *forms: tuple[str, str, str]) -> list[str] | None:
    """Arguments of the first command part that starts with one of `forms` (tool, word, word), global flags skipped."""
    for tokens in command_parts(command):
        i = 1
        while i < len(tokens) and tokens[i].startswith("-"):
            i += 2 if tokens[i] in ("-R", "--repo") else 1
        if (os.path.basename(tokens[0]), *tokens[i : i + 2]) in forms:
            return tokens[i + 2 :]
    return None


def on_remote(cwd: str) -> bool:
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd).stdout.strip()
    ref = f"refs/remotes/origin/{branch}"
    return bool(branch) and run(["git", "show-ref", "--verify", "--quiet", ref], cwd).returncode == 0


def git_dir_tokens(cwd: str, name: str) -> tuple[str, list[str]]:
    head = run(["git", "rev-parse", "HEAD"], cwd).stdout.strip()
    git_dir = run(["git", "rev-parse", "--git-dir"], cwd).stdout.strip()
    path = os.path.join(cwd, git_dir, name)
    if not head or not os.path.isfile(path):
        return head, []
    with open(path) as handle:
        return head, handle.read().split()


def pass_at_head(cwd: str) -> bool:
    head, tokens = git_dir_tokens(cwd, PASS_FILE)
    return tokens[:1] == [head]


def verdict_at_head(cwd: str) -> bool:
    head, tokens = git_dir_tokens(cwd, VERDICT_FILE)
    return len(tokens) == 3 and tokens[0] == head and tokens[1] in ("PASS", "NOENV") and tokens[2] == "claim-prover"


def check_work_role(command: str, cwd: str) -> None:
    if tool_args(command, ("gh", "pr", "ready")) is not None or any(
        arg in ("--ready", "--ready=true")
        for arg in tool_args(command, ("glab", "mr", "update")) or []
    ):
        block(
            "only the lead marks an MR ready",
            "Leave the MR draft. The lead reviews it and marks it ready.",
        )
    if push_args(command) is not None and not on_remote(cwd):
        if not pass_at_head(cwd):
            block(PASS_REASON, "Run /verify-self, then push again.")
        if not verdict_at_head(cwd):
            block(VERDICT_REASON, VERDICT_FIX)
    glab_args = tool_args(command, ("glab", "mr", "create"))
    gh_args = tool_args(command, ("gh", "pr", "create"))
    if glab_args is None and gh_args is None:
        return
    if not pass_at_head(cwd):
        block(MR_PASS_REASON, "Run /verify-self, then open the MR again.")
    if not verdict_at_head(cwd):
        block(VERDICT_REASON, VERDICT_FIX)
    if "--draft" not in (glab_args or []) + (gh_args or []) and "-d" not in (gh_args or []):
        block(
            "MRs from the work tab open as draft",
            "Add --draft to glab mr create or gh pr create.",
        )


def run(args: list[str], cwd: str) -> subprocess.CompletedProcess[str]:
    if not os.path.isdir(cwd):
        return subprocess.CompletedProcess(args, 1, "", "")
    return subprocess.run(
        args, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT_S
    )


def check_pre_commit(cwd: str) -> None:
    if not os.path.exists(os.path.join(cwd, ".pre-commit-config.yaml")):
        return
    try:
        proc = run(
            ["pre-commit", "run", "--from-ref", "origin/HEAD", "--to-ref", "HEAD"], cwd
        )
    except subprocess.TimeoutExpired:
        return  # fail open: a slow hook must not become a reason to bypass this one
    except FileNotFoundError:
        return
    if proc.returncode != 0:
        failed = [
            line.split("...")[0].strip()
            for line in proc.stdout.splitlines()
            if "Failed" in line
        ]
        block(
            "pre-commit fails on this diff: " + (", ".join(failed) or "see output"),
            "Fix it here rather than in CI. `pre-commit run --from-ref origin/HEAD --to-ref HEAD`",
        )


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)

    if payload.get("tool_name") != "Bash":
        sys.exit(0)

    command = payload.get("tool_input", {}).get("command", "")
    cwd = push_dir(command, payload.get("cwd") or os.getcwd())
    if os.environ.get("WORKSTATION_ROLE") == "work":
        check_work_role(command, cwd)
    if push_args(command) is None:
        sys.exit(0)

    check_pre_commit(cwd)

    sys.exit(0)


if __name__ == "__main__":
    main()
