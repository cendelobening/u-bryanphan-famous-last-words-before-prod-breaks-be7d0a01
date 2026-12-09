#!/usr/bin/env python3
"""Famous last words before prod breaks.

Writes the one-liner an AI coding agent drops right before it breaks
production, to /output/entry.txt. Only ever writes under /output, so it
is safe to run with the repo directory mounted read-only.
"""

import os
import stat

ENTRY = "It's just a config change - the worst it can do is take down every region at once."
OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 140
REQUIRED_MODE = 0o644


def validate(text):
    """Check the entry obeys the competition's rules; return the cleaned line."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("entry must not be blank")
    if len(cleaned) != len(text):
        raise ValueError("entry must not have leading/trailing whitespace")
    if not MIN_CHARS <= len(cleaned) <= MAX_CHARS:
        raise ValueError("entry must be %d-%d characters, got %d"
                         % (MIN_CHARS, MAX_CHARS, len(cleaned)))
    if "\n" in cleaned or "\r" in cleaned:
        raise ValueError("entry must be a single line")
    cleaned.encode("utf-8")
    return cleaned


def resolve_output_path(path):
    """Refuse to write anywhere except under /output."""
    absolute = os.path.abspath(path)
    if os.path.dirname(absolute) != "/output":
        raise ValueError("output must live under /output, got %r" % path)
    return absolute


def write_entry(text, path):
    path = resolve_output_path(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    os.chmod(path, REQUIRED_MODE)


def verify_entry(text, path):
    """Byte-level re-read: exact match, valid UTF-8, no trailing newline, mode 0644."""
    with open(path, "rb") as f:
        raw = f.read()
    written = raw.decode("utf-8")
    if written != text:
        raise ValueError("written output does not match entry")
    if raw.endswith(b"\n"):
        raise ValueError("no trailing newline allowed")
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != REQUIRED_MODE:
        raise ValueError("output mode must be 0644, got %o" % mode)
    return written


def main():
    text = validate(ENTRY)
    write_entry(text, OUTPUT_PATH)
    written = verify_entry(text, OUTPUT_PATH)
    print(written)
    print("chars: %d" % len(written))


if __name__ == "__main__":
    main()
