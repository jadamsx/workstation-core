#!/usr/bin/env python3
"""Block destructive commands: recursive `rm` outside throwaway locations, `rm -rf` in any form,
force pushes and `git reset --hard`.

`rm -rf` in any form in an `rm` command is denied; quoted text and heredoc bodies are not commands.
`git push` with `--force-with-lease` or `--force-if-includes` is allowed.

Allowed roots: $TMPDIR, the drafts dir (DRAFTS_DIR, default ~/drafts), ~/.cache, a repo's
.claude/worktrees/*, and any path through node_modules, .venv, dist, build or __pycache__.

Exit 0 = allow, exit 2 = block (stderr goes back to Claude).
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys
SAFE_DIR_NAMES = {"node_modules", ".venv", "dist", "build", "__pycache__"}
RM_PREFIXES = {"sudo", "command", "xargs", "exec", "env"}
UNSAFE_EXPANSION = re.compile(r"\$\(|`|\$(?!\{?(TMPDIR|HOME)\}?(/|$))")
SEGMENT_SPLIT = re.compile(r"&&|\|\||[;|\n]")
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?.*?\n\1\b", re.DOTALL)
SAFE_FORCE_FLAGS = ("--force-with-lease", "--force-if-includes")
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
GIT_DENIED = "git {} is blocked; do it by hand if it is really meant."
RM_RF_MESSAGE = "Never write rm -rf; move it to ~/.Trash instead."
FAILED_MESSAGE = "rm-guard failed unexpectedly ({}); the call is denied until the hook is fixed."


def tokens(segment: str) -> list[str]:
    try:
        return shlex.split(segment)
    except ValueError:
        return segment.split()


def split_command(command: str) -> list[str]:
    command = command.replace("\\\n", "")
    parts, buf, quote, i = [], "", "", 0
    while i < len(command):
        ch = command[i]
        if quote == "'":
            quote = "" if ch == "'" else quote
        elif ch == "\\":
            buf += command[i : i + 2]
            i += 2
            continue
        elif quote:
            quote = "" if ch == quote else quote
        elif ch in "'\"":
            quote = ch
        elif ch in ";&|()\n<>":
            parts.append(buf)
            buf = ""
            i += 1
            continue
        buf += ch
        i += 1
    return [*parts, buf]


def rm_flags_forbidden(flags: list[str]) -> bool:
    short = set("".join(f[1:] for f in flags if not f.startswith("--")))
    recursive = "--recursive" in flags or short & {"r", "R"}
    force = "--force" in flags or "f" in short
    return bool(recursive and force)


def has_rm_rf(command: str) -> bool:
    for part in split_command(HEREDOC.sub("", command)):
        words = tokens(part)
        if os.path.basename(words[0] if words else "") in ("bash", "sh") and "-c" in words[:-1]:
            if has_rm_rf(words[words.index("-c") + 1]):
                return True
        for i, word in enumerate(words):
            if os.path.basename(word) != "rm":
                continue
            args = words[i + 1 :]
            args = args[: args.index("--")] if "--" in args else args
            if rm_flags_forbidden([a for a in args if a.startswith("-") and a != "-"]):
                return True
    return False


def deny(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(2)


def drafts_dir() -> str:
    return os.path.expanduser(os.environ.get("DRAFTS_DIR") or "~/drafts")


def rm_target_is_safe(target: str, cwd: str) -> bool:
    if UNSAFE_EXPANSION.search(target):
        return False
    home = os.path.expanduser("~")
    tmpdir = os.environ.get("TMPDIR", "")
    path = re.sub(
        r"^\$\{?TMPDIR\}?", tmpdir if tmpdir else "/nonexistent-tmpdir", target
    )
    path = re.sub(r"^\$\{?HOME\}?", home, path)
    path = os.path.normpath(
        os.path.join(cwd, os.path.expanduser(path)) if cwd else os.path.expanduser(path)
    )
    roots = [os.path.normpath(drafts_dir()), os.path.join(home, ".cache")]
    if tmpdir:
        roots.append(os.path.normpath(tmpdir))
    if any(path.startswith(root.rstrip("/") + "/") for root in roots):
        return True
    parts = path.split("/")
    for i, part in enumerate(parts[:-2]):
        if part == ".claude" and parts[i + 1] == "worktrees":
            return True
    return any(part in SAFE_DIR_NAMES for part in parts)


def check_rm(command: str, cwd: str) -> None:
    for segment in SEGMENT_SPLIT.split(command):
        parts = tokens(segment)
        while parts and (re.match(r"\w+=", parts[0]) or parts[0] in RM_PREFIXES):
            parts = parts[1:]
        if not parts or os.path.basename(parts[0]) != "rm":
            continue
        args = parts[1:]
        end_of_flags = args.index("--") if "--" in args else len(args)
        flags = [a for a in args[:end_of_flags] if a.startswith("-")]
        recursive = any(
            f == "--recursive" or (not f.startswith("--") and set(f) & {"r", "R"})
            for f in flags
        )
        if not recursive:
            continue
        targets = [a for a in args[:end_of_flags] if not a.startswith("-")] + args[
            end_of_flags + 1 :
        ]
        bad = [t for t in targets if not rm_target_is_safe(t, cwd)]
        if bad:
            print(
                f"Recursive rm of {', '.join(bad)} is blocked: rm -r only runs under $TMPDIR, "
                f"{drafts_dir()}, ~/.cache, a repo's .claude/worktrees/*, or on node_modules, .venv, "
                "dist, build and __pycache__. Delete anything else by hand.",
                file=sys.stderr,
            )
            sys.exit(2)


def git_destructive(parts: list[str]) -> str:
    if not parts or os.path.basename(parts[0]) != "git":
        return ""
    i = 1
    while i < len(parts) and parts[i].startswith("-"):
        i += 2 if parts[i] in GIT_OPTIONS_WITH_VALUE else 1
    sub, args = (parts[i] if i < len(parts) else ""), parts[i + 1 :]
    if sub == "reset" and "--hard" in args:
        return "reset --hard"
    if sub == "push" and any(
        (a.startswith(("--force", "+")) and not a.startswith(SAFE_FORCE_FLAGS))
        or re.fullmatch(r"-\w*f\w*", a)
        for a in args
    ):
        return "push --force"
    return ""


def check_git(command: str) -> None:
    for segment in split_command(HEREDOC.sub("", command)):
        parts = tokens(segment)
        while parts and (re.match(r"\w+=", parts[0]) or parts[0] in RM_PREFIXES):
            parts = parts[1:]
        if parts and os.path.basename(parts[0]) in ("bash", "sh") and "-c" in parts[:-1]:
            check_git(parts[parts.index("-c") + 1])
            continue
        denied = git_destructive(parts)
        if denied:
            deny(GIT_DENIED.format(denied))


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)
    if not isinstance(payload, dict) or payload.get("tool_name") != "Bash":
        sys.exit(0)
    tool_input = payload.get("tool_input") or {}
    command = tool_input.get("command", "")
    try:
        rm_rf = has_rm_rf(command)
    except Exception as exc:
        deny(FAILED_MESSAGE.format(type(exc).__name__))
    if rm_rf:
        deny(RM_RF_MESSAGE)
    check_rm(HEREDOC.sub("", command), payload.get("cwd") or "")
    check_git(command)
    sys.exit(0)


if __name__ == "__main__":
    main()
