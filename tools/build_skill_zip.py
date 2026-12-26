#!/usr/bin/env python3
"""Build dist/skill.zip with SKILL.md at the archive root, ready to upload to Microsoft Copilot."""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "skill", "3h-7dof")
DIST = os.path.join(ROOT, "dist")


def main() -> None:
    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, "skill.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in os.walk(SRC):
            dirs[:] = sorted(d for d in dirs if d != "__pycache__")
            for name in sorted(files):
                path = os.path.join(base, name)
                z.write(path, os.path.relpath(path, SRC))
    print(out)


if __name__ == "__main__":
    main()
