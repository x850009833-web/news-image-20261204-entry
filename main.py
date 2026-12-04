#!/usr/bin/env python3
"""Entry point for the news-image-20261204 make.fun entry.

THE WORLD — Friday 4 December 2026: 46 audited world stories across
10 regions and 20 fields, every story sourced and dated 4 Dec 2026.

Usage: python3 main.py
Produces /output/entry.png (or ./output/entry.png if /output is not
writable). Python standard library only.
"""
import os
import shutil
import stat
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY_PNG = os.path.join(HERE, "entry.png")
DRAW_PY = os.path.join(HERE, "draw.py")

N_STORIES = 46
N_REGIONS = 10
N_FIELDS = 20


def ensure_image():
    """Regenerate entry.png from draw.py if it is missing."""
    if os.path.exists(ENTRY_PNG):
        return
    result = subprocess.run(
        [sys.executable, DRAW_PY],
        cwd=HERE,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        sys.stderr.write(result.stderr)
        raise SystemExit(f"draw.py failed with exit code {result.returncode}")
    if not os.path.exists(ENTRY_PNG):
        raise SystemExit("draw.py ran but entry.png was not created")


def pick_output_dir():
    """Prefer /output; fall back to ./output when it is not writable."""
    for candidate in ("/output", os.path.join(HERE, "output")):
        try:
            os.makedirs(candidate, exist_ok=True)
            probe = os.path.join(candidate, ".write-test")
            with open(probe, "w") as fh:
                fh.write("ok")
            os.remove(probe)
            return candidate
        except OSError:
            continue
    raise SystemExit("no writable output directory found")


def main():
    ensure_image()
    out_dir = pick_output_dir()
    out_path = os.path.join(out_dir, "entry.png")
    shutil.copyfile(ENTRY_PNG, out_path)
    os.chmod(out_path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP
              | stat.S_IROTH)
    size = os.path.getsize(out_path)
    assert size == os.path.getsize(ENTRY_PNG), "copied file size mismatch"
    print(f"THE WORLD — Friday 4 December 2026: {N_STORIES} stories, "
          f"{N_REGIONS} regions, {N_FIELDS} fields -> {out_path} "
          f"({size} bytes)")


if __name__ == "__main__":
    main()
