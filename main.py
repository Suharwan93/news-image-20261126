#!/usr/bin/env python3
"""Grader entrypoint: drop the finished picture into the output folder.

The grader runs this file with plain Python 3.13 and the standard
library only, so it imports nothing else. All it does is copy the
entry.png that draw.py painted from news.json to /output/entry.png,
where the grader reads it. Point MAKEFUN_OUTPUT_DIR somewhere else
to try it locally without touching /output.

The copy is byte for byte, so the picture is exactly the one that
was checked in. Nothing here is random and nothing reads the clock.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(target_dir, exist_ok=True)
    source = os.path.join(HERE, "entry.png")
    target = os.path.join(target_dir, "entry.png")
    shutil.copyfile(source, target)
    size = os.path.getsize(target)
    print(f"Wrote {target} ({size} bytes)")
    assert size <= 1024 * 1024, "entry.png must be <= 1 MiB"
    return 0


if __name__ == "__main__":
    sys.exit(main())
