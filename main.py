#!/usr/bin/env python3
"""Hand the finished picture to the grader.

This is the file the grader executes. It only uses the standard
library, and its whole job is to place entry.png where the grader
looks for it: /output/entry.png. When MAKEFUN_OUTPUT_DIR is set,
the picture goes there instead, which is how you try it out on
your own machine.

The picture itself is painted ahead of time by draw.py; this file
never draws anything, it only copies bytes, so the result is
always identical to the checked-in image.
"""

import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def place_picture():
    destination = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination.mkdir(parents=True, exist_ok=True)
    picture = ROOT / "entry.png"
    target = destination / "entry.png"
    shutil.copyfile(picture, target)
    size = target.stat().st_size
    print(f"Wrote {target} ({size} bytes)")
    assert size <= 1024 * 1024, "entry.png must be <= 1 MiB"


def main():
    place_picture()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
