#!/usr/bin/env python3
"""Build the public static surface and rasterize the social card."""
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "site", DIST)
    subprocess.run(["rsvg-convert", "-w", "1200", "-h", "630", "-o",
                    str(DIST / "assets/social-card-v2.png"),
                    str(ROOT / "design/social-card.svg")], check=True)
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    print("Built dist/ with 1200x630 social preview")

if __name__ == "__main__":
    main()
