"""Keep full command output on disk and print bounded failure context."""

import argparse
from collections import deque
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


SCAN_BYTES = 4096
EXCERPT_CHARS = 200
FAILURE_MARKER = re.compile(
    r"^\s*(?:\[error\]|error(?:\s|:|$)|fail(?:ed)?(?:\s|:|$)|npm\s+err!|"
    r"traceback \(most recent call last\):)|"
    r"\b(?:\w*(?:error|exception):|error\s+[A-Z]+\d+:|fatal:|panic:|failed to\b)",
    re.IGNORECASE,
)
TERMINAL_CONTROLS = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|[\x00-\x08\x0a-\x1f\x7f]")


def log_lines(path):
    with path.open("rb") as stream:
        number = 0
        while block := stream.readline(SCAN_BYTES):
            number += 1
            truncated = len(block) == SCAN_BYTES and not block.endswith(b"\n")
            if truncated:
                while remainder := stream.readline(SCAN_BYTES):
                    if remainder.endswith(b"\n"):
                        break
            text = TERMINAL_CONTROLS.sub("", block.decode("utf-8", errors="replace")).strip()
            if text:
                yield number, text, truncated


def clip(text, truncated=False, focus=0):
    start = max(0, focus - 55)
    end = start + EXCERPT_CHARS
    prefix = "..." if start else ""
    suffix = "..." if truncated or end < len(text) else ""
    return prefix + text[start:end] + suffix


def failure_excerpts(path):
    first_error = {}
    tail = deque(maxlen=4)
    previous = None
    include_next = False
    for number, text, truncated in log_lines(path):
        current = (number, clip(text, truncated))
        if include_next:
            first_error[number] = current[1]
            include_next = False
        elif not first_error and (match := FAILURE_MARKER.search(text)):
            if previous:
                first_error[previous[0]] = previous[1]
            first_error[number] = clip(text, truncated, focus=match.start())
            include_next = True
        previous = current
        tail.append(current)
    excerpts = dict(tail)
    excerpts.update(first_error)
    return sorted(excerpts.items())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs=argparse.REMAINDER, help="command and arguments, following --")
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("supply a command after --")

    executable = shutil.which(command[0])
    if executable is None:
        print(f"Command not found: {command[0]}", file=sys.stderr)
        return 127
    if os.name == "nt" and Path(executable).suffix.lower() in {".bat", ".cmd"}:
        print("Use shell output redirection for Windows batch commands.", file=sys.stderr)
        return 126

    with tempfile.NamedTemporaryFile(prefix="skill-command-", suffix=".log", delete=False) as log:
        log_path = Path(log.name)
        print(f"log={log_path}", flush=True)
        try:
            code = subprocess.run(
                [executable, *command[1:]], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT
            ).returncode
        except OSError as error:
            print(f"Could not start command: {error}", file=sys.stderr)
            code = 126
        except KeyboardInterrupt:
            code = 130

    if code < 0 and os.name != "nt":
        code = 128 - code
    print(f"exit={code}")
    if code:
        for number, text in failure_excerpts(log_path):
            print(f"{number}: {text}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
