"""Paths and herdr calls shared by herdr-manager and shell-reap."""
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable, NamedTuple

LEAD_TAB = "◆ lead"
WORK_TAB = "▸ work"
TRUST_DIALOG = "Is this a project you created or one you trust?"
NO_STDIN_ENV = ("GIT_TERMINAL_PROMPT=0", "PAGER=cat", "GIT_PAGER=cat", "GIT_EDITOR=true")
INPUT_BOX = re.compile(r"\? for shortcuts|^[│ ]*[>❯]\s", re.M)


class ReportsError(Exception):
    pass


def reports_root() -> Path:
    return Path(os.environ.get("WORKSTATION_REPORTS_ROOT") or Path.home() / ".local/state/workstation/reports")


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "space"


def herdr(*args: str) -> dict:
    out = subprocess.run(["herdr", *args], check=True, capture_output=True, text=True).stdout
    return json.loads(out)["result"] if out.strip() else {}


ESCAPE = re.compile(r"\x1b\[([0-9;?]*)([A-Za-z])")
PROMPT_LINE = re.compile(r"\s*\u276f(.*)$")
SELECTOR = re.compile(r"\s*\d+\.")
BORDER = re.compile(r"\s*[\u2500\u2501]{3,}|.*\? for shortcuts")
SETTLE_S = 3
IDLE_S = 60
MAX_WAIT_S = 300


def _dim_after(params: str, dim: bool) -> bool:
    """Dim state after an SGR sequence; 38/48 take their colour parameters, which can read as `2`."""
    codes = params.split(";") if params else ["0"]
    i = 0
    while i < len(codes):
        code = codes[i]
        if code in ("38", "48"):
            i += 2 if codes[i + 1 : i + 2] == ["5"] else 4
        elif code == "0":
            dim = False
        elif code == "2":
            dim = True
        elif code == "22":
            dim = False
        i += 1
    return dim


def _visible(line: str) -> str:
    """The line without escape codes or dim runs, so a dim placeholder hint reads as no text."""
    out, pos, dim = [], 0, False
    for m in ESCAPE.finditer(line):
        if not dim:
            out.append(line[pos : m.start()])
        pos = m.end()
        if m.group(2) == "m":
            dim = _dim_after(m.group(1), dim)
    if not dim:
        out.append(line[pos:])
    return "".join(out)


def input_text(pane: str) -> str:
    rows: list[str] = []
    in_box = False
    for line in pane_text(pane, ansi=True).splitlines():
        seen = _visible(line)
        match = PROMPT_LINE.match(seen)
        if match and SELECTOR.match(match.group(1)):
            in_box = False
        elif match:
            rows, in_box = [match.group(1)], True
        elif in_box and BORDER.match(seen):
            in_box = False
        elif in_box:
            rows.append(seen)
    return "\n".join(r.strip() for r in rows).strip()


def hold_draft(pane: str, text: str, run: Callable[..., object] = subprocess.run) -> Path:
    state = Path(os.environ.get("XDG_STATE_HOME", ""))
    if not state.is_absolute():
        state = Path.home() / ".local/state"
    path = state / "workstation/drafts" / f"{slug(pane)}-{int(time.time())}.txt"
    write_atomic(path, text)
    run(["herdr", "pane", "send-keys", pane, "ctrl+u"], check=True, capture_output=True)
    notice = f"draft saved to {path}, message delivered"
    run(["herdr", "notification", "show", "Draft held", "--body", notice], capture_output=True)
    print(notice, file=sys.stderr)
    return path


def wait_for_input(pane: str, *, read: Callable[[str], str] = input_text, hold: Callable[[str, str], object] = hold_draft,
                   now: Callable[[], float] = time.monotonic, pause: Callable[[float], object] = time.sleep,
                   limit: float = MAX_WAIT_S) -> None:
    start = now()
    seen, changed, empty_since = None, start, None
    while True:
        t = now()
        text = read(pane)
        if not text:
            empty_since = t if empty_since is None else empty_since
            if t - empty_since >= SETTLE_S:
                return
        else:
            empty_since = None
            if text != seen:
                seen, changed = text, t
            if t - changed >= IDLE_S or t - start >= limit:
                hold(pane, text)
                return
        pause(1)


def pane_text(pane: str, ansi: bool = False) -> str:
    args = ["herdr", "pane", "read", pane, "--source", "visible", *(["--ansi"] if ansi else [])]
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def shell_only(pane: str) -> bool:
    """True when the pane's foreground processes are just the user's shell, so `herdr agent start` will not find it busy."""
    info = herdr("pane", "process-info", "--pane", pane).get("process_info", {})
    procs = info.get("foreground_processes", [])
    shell = Path(os.environ.get("SHELL", "")).name
    return len(procs) == 1 and (not shell or process_name(procs[0]) == shell)


def process_name(proc: dict) -> str:
    """herdr names a process by ``argv0`` on macOS but only by ``argv`` and ``name`` on Linux."""
    first = proc.get("argv0") or next(iter(proc.get("argv") or []), "") or proc.get("name", "")
    return Path(first.lstrip("-")).name


def wait_for_shell(pane: str, timeout: float, interval: float = 0.2) -> bool:
    deadline = time.monotonic() + timeout
    while True:
        if shell_only(pane):
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(interval)


def space_dir() -> Path:
    wid = os.environ.get("HERDR_WORKSPACE_ID")
    if not wid:
        raise ReportsError("not inside herdr: HERDR_WORKSPACE_ID is unset")
    return reports_root() / slug(herdr("workspace", "get", wid)["workspace"]["label"])


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    tmp = path.with_name(f".{path.name}.tmp")
    with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
        f.write(text)
    os.replace(tmp, path)


class Proc(NamedTuple):
    pid: int
    ppid: int
    age: float
    cpu: float
    command: str


def clock_seconds(text: str) -> float:
    """Seconds in a ps `[[dd-]hh:]mm:ss[.ff]` field."""
    days, _, clock = text.rpartition("-")
    total = 0.0
    for part in clock.split(":"):
        total = total * 60 + float(part)
    return total + (int(days) * 86400 if days else 0)


def read_procs() -> list[Proc]:
    out = subprocess.run(["ps", "-axo", "pid,ppid,etime,time,command"], check=True, capture_output=True, text=True).stdout
    rows = (line.split(None, 4) for line in out.splitlines()[1:])
    return [Proc(int(r[0]), int(r[1]), clock_seconds(r[2]), clock_seconds(r[3]), r[4]) for r in rows if len(r) == 5]


def argv0(proc: Proc) -> str:
    return Path(proc.command.split(None, 1)[0]).name.lstrip("-")


SHELLS = {"bash", "zsh", "sh"}
BASH_TOOL_SHELL = re.compile(r"^\S*(?:bash|zsh|sh) -c (?:-l )?source \S*shell-snapshots/")
KILL_GRACE_SECONDS = 5


def stop_shell(pid: int, procs: Callable[[], list[Proc]] = read_procs, kill: Callable[[int, int], None] = os.kill,
               caller: int | None = None, wait: bool = False) -> None:
    """SIGTERM a shell that has a claude process above it; with `wait`, SIGKILL it if it outlives the grace period.

    Refuses anything else, and the caller's own process chain, with ReportsError.
    """
    by_pid = {p.pid: p for p in procs()}

    def chain(start: int) -> list[Proc]:
        found: list[Proc] = []
        while start in by_pid and by_pid[start] not in found:
            found.append(by_pid[start])
            start = by_pid[start].ppid
        return found

    target = by_pid.get(pid)
    if pid <= 1 or target is None:
        raise ReportsError(f"{pid} is not a running process")
    if argv0(target) not in SHELLS:
        raise ReportsError(f"{pid} is not a shell")
    above = chain(target.ppid)
    if not any(argv0(p) == "claude" for p in above):
        raise ReportsError(f"{pid} has no claude process above it")
    if pid in {p.pid for p in chain(os.getpid() if caller is None else caller)}:
        raise ReportsError(f"{pid} is the caller's own shell")
    kids: dict[int, list[int]] = {}
    for p in by_pid.values():
        kids.setdefault(p.ppid, []).append(p.pid)
    order, queue = [], [pid]
    while queue:
        order.append(queue.pop(0))
        queue += kids.get(order[-1], [])
    for victim in reversed(order):
        kill(victim, signal.SIGTERM)
    if not wait:
        return
    deadline = time.monotonic() + KILL_GRACE_SECONDS
    while time.monotonic() < deadline:
        try:
            kill(pid, 0)
        except OSError:
            return
        time.sleep(0.1)
    if same_process(target, procs):
        kill(pid, signal.SIGKILL)


def same_process(was: Proc, procs: Callable[[], list[Proc]]) -> bool:
    """True when the pid still runs the same command and is no younger, so a reused pid is not mistaken for it."""
    now = next((p for p in procs() if p.pid == was.pid), None)
    return now is not None and now.command == was.command and now.age >= was.age
