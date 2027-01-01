#!/usr/bin/env python3
"""Regenerate the renderer notices from the locally cached, locked Cargo graph."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parent
NOTICES = ROOT / "NOTICES.txt"
FILES = ("LICENSE", "LICENCE", "COPYING", "NOTICE", "COPYRIGHT", "AUTHORS", "UNLICENSE")


def render():
    metadata = json.loads(subprocess.check_output(
        ["cargo", "metadata", "--locked", "--offline", "--format-version", "1"],
        cwd=ROOT,
    ))
    dependencies = sorted(
        (p for p in metadata["packages"] if p["id"] != metadata["resolve"]["root"]),
        key=lambda p: (p["name"], p["version"]),
    )
    texts = {}
    lines = [
        "RookCAD SVG renderer",
        "Third-party notices",
        "",
        f"This index covers {len(dependencies)} third-party packages in the locked Cargo graph,",
        "including build dependencies and packages for other target platforms.",
        "License expressions come from the package manifests. Bracketed numbers",
        "refer to the corresponding license and attribution texts below. Identical",
        "texts appear once. Line endings and trailing whitespace are normalized.",
        "",
        "Cargo.lock SHA-256  " + hashlib.sha256((ROOT / "Cargo.lock").read_bytes()).hexdigest(),
        "Source registry     https://crates.io",
        "",
    ]
    for package in dependencies:
        name = f'{package["name"]} {package["version"]}'
        folder = Path(package["manifest_path"]).parent
        files = {f for f in folder.iterdir() if f.is_file() and f.name.upper().startswith(FILES)}
        if package["license_file"]:
            files.add(folder / package["license_file"])
        if not files or not package["source"].startswith("registry+"):
            raise ValueError(f"Review the license and origin of {name} before distributing.")
        lines.append(f'{name}   {package["license"] or "See license file"}')
        for path in sorted(files):
            text = "\n".join(line.rstrip() for line in path.read_text(encoding="utf-8").splitlines()).strip("\n")
            if not text:
                raise ValueError(f"Empty notice in {name} {path.name}")
            index = texts.setdefault(text, len(texts) + 1)
            lines.append(f"    [{index:03}]  {path.relative_to(folder)}")
        lines.append("")
    for text, index in texts.items():
        lines.extend([f"[{index:03}] " + "=" * 66, "", text, ""])
    return "\n".join(lines).encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the published file without editing it.")
    args = parser.parse_args()
    generated = render()
    if args.check:
        if not NOTICES.is_file() or NOTICES.read_bytes() != generated:
            raise SystemExit("Regenerate the SVG notices with python3 tools/svg-renderer/notices.py")
    else:
        NOTICES.write_bytes(generated)
    print(f"Verified the locked Cargo licenses in {NOTICES.name}.")
