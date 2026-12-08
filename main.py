#!/usr/bin/env python3
"""One sentence to grow AgentQuest.

AgentQuest grows on two loops: the badge loop (people mint badges) and
the check-in loop (people come back every day). Most growth pitches
reward showing up; this one flips the pressure around. Every daily
check-in mints that day's dated badge, so the month becomes a set with
one slot per day -- and a day you skip leaves a hole in that set that
never closes. The badge is not the prize for checking in; the finished
set is, and the hole is what pulls you back tomorrow. One check-in is
one mint by construction, and the only way to complete the month is to
check in every day of it.

The program writes exactly that one sentence to ``entry.txt``. It is
pure Python standard library, deterministic, and touches nothing
outside the file it writes: no network, no randomness, no clock, so
two runs on the same machine produce identical bytes.

Usage::

    python3 main.py                 # write entry.txt
    python3 main.py --check         # validate the sentence, write nothing
    python3 main.py --out-dir DIR   # choose where entry.txt lands
"""
import os
import sys
from pathlib import Path

SENTENCE = (
    "Every daily check-in mints that day's dated badge, so a missed day "
    "leaves a permanent hole in your month's set and finishing the set is "
    "why you come back tomorrow."
)

LIMIT = 240

HELP = "usage: main.py [--check] [--out-dir DIR]"


def _encodable(line):
    """True when *line* is text that encodes as UTF-8."""
    if not isinstance(line, str):
        return False
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def problems(line):
    """Every way *line* breaks the competition gate; [] means it passes."""
    found = []
    if not _encodable(line):
        return ["entry is not valid UTF-8 text"]
    if len(line) > LIMIT:
        found.append("entry is %d characters, over the %d limit"
                     % (len(line), LIMIT))
    if not line.strip():
        found.append("entry is empty or only whitespace")
    if line.strip() != line:
        found.append("entry has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        found.append("entry spans more than one line")
    return found


def measure(line):
    """Size of *line*: characters, UTF-8 bytes, words."""
    return len(line), len(line.encode("utf-8")), len(line.split())


def resolve_outdir(explicit):
    """Where entry.txt goes: the flag, then the env var, then /output, else ./output."""
    options = [explicit, os.environ.get("MAKEFUN_OUTPUT_DIR"), "/output"]
    for option in options:
        if option and Path(option).is_dir():
            return Path(option)
        if option and option != "/output":
            return Path(option)
    return Path.cwd() / "output"


def emit(directory):
    """Write the sentence to ``entry.txt`` inside *directory*; return the path."""
    directory = Path(directory)
    if directory.is_file():
        raise ValueError("output path %s is a file, not a directory" % directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "entry.txt"
    path.write_text(SENTENCE + "\n", encoding="utf-8", newline="\n")
    return path


def read_back(path):
    """Read *path* and confirm it holds exactly the validated sentence."""
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != SENTENCE + "\n":
        return ["entry.txt on disk does not match the entry sentence"]
    return problems(written.rstrip("\n"))


def parse_cli(argv):
    """Pull --check / --out-dir out of *argv*; anything else is an error."""
    check = False
    out_dir = None
    rest = iter(argv)
    for arg in rest:
        if arg == "--check":
            check = True
        elif arg == "--out-dir":
            try:
                out_dir = next(rest)
            except StopIteration:
                raise SystemExit("error: --out-dir needs a directory")
        elif arg.startswith("--out-dir="):
            out_dir = arg.split("=", 1)[1]
        elif arg in ("-h", "--help"):
            print(HELP)
            raise SystemExit(0)
        else:
            raise SystemExit("error: unknown argument %r" % arg)
    return check, out_dir


def fail(items):
    """Report each problem on stderr; the caller returns 1 after this."""
    for item in items:
        print("NOT VALID: " + item, file=sys.stderr)


def run(argv):
    """Validate the sentence, then check it or write it out."""
    check, out_dir = parse_cli(argv)
    bad = problems(SENTENCE)
    if bad:
        fail(bad)
        return 1
    if check:
        chars, nbytes, words = measure(SENTENCE)
        print("CHECK OK: %d characters, %d bytes, %d words, 1 line"
              % (chars, nbytes, words))
        print("LINE: " + SENTENCE)
        return 0
    path = emit(resolve_outdir(out_dir))
    bad = read_back(path)
    if bad:
        fail(bad)
        return 1
    print("entry.txt ready at %s (%d characters; read-back matches)"
          % (path, len(SENTENCE)))
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
