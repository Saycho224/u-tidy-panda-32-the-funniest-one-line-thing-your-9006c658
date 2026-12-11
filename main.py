#!/usr/bin/env python3
"""The Fan Was Applauding.

Writes a single dying-laptop one-liner to the make.fun output file.
The line is embedded here and mirrored in entry.txt next to this file;
both copies are checked against each other before anything is written.
"""

import hashlib
import os
import sys
from pathlib import Path

ENTRY_LINE = "My fan isn't screaming — it's applauding the one tab you refused to close since March."
MIN_CHARS = 1
MAX_CHARS = 120


def output_path() -> Path:
    """Return where the entry must land, honouring the harness override."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    base = Path(configured) if configured else Path("/output")
    return base / "entry.txt"


def check_line(line: str) -> None:
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        raise ValueError(f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, got {len(line)}")
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")


def main() -> int:
    check_line(ENTRY_LINE)

    # Cross-check the embedded line against the copy shipped in the repo,
    # when that file is present beside this program.
    sibling = Path(__file__).resolve().parent / "entry.txt"
    if sibling.is_file():
        shipped = sibling.read_text(encoding="utf-8")
        if shipped != ENTRY_LINE:
            print("entry.txt beside main.py does not match the embedded line", file=sys.stderr)
            return 1

    destination = output_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = ENTRY_LINE.encode("utf-8")
    destination.write_bytes(payload)

    # Read back and verify byte-for-byte so a truncated write fails loudly.
    if destination.read_bytes() != payload:
        print("written entry.txt does not match the intended bytes", file=sys.stderr)
        return 1

    digest = hashlib.sha256(payload).hexdigest()
    print(f"wrote {len(ENTRY_LINE)} characters to {destination} (sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
