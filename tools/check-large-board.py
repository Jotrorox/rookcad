#!/usr/bin/env python3
"""Exercise RookCAD on a reproducible board derived from the routed four-layer example."""

import argparse
import contextlib
from decimal import Decimal
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import uuid
import zlib


ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples/layout/four-layer.rookpcb"
MAGIC = b"ROOKPCB 1"
POINT = re.compile(r'\((at|start|end|xy) (-?[\d.]+) (-?[\d.]+)\)')
IDENTITY = re.compile(r'\(uuid "([0-9a-f-]+)"\)')
NET = re.compile(r'\(net "([^"]+)"\)')
REFERENCE = re.compile(r'\(property "Reference" "([JR])([1-9][0-9]*)"')


def read_board(path):
    header, separator, checksum = path.read_bytes().rpartition(b"\n")
    if not separator or checksum != str(zlib.crc32(header)).encode():
        raise ValueError(f"{path} has a bad CRC")
    signature, lengths, body = header.split(b"\n", 2)
    a, b, c, d = map(int, lengths.split())
    if signature != MAGIC or min(a, b, c, d) < 0 or a + b + c + d != len(body):
        raise ValueError(f"{path} has a bad directory")
    return json.loads(body[:a]), body[a:a+b], body[a+b:a+b+c], body[a+b+c:].decode()


def write_board(path, project, custom, prefs, geometry):
    project["meta"]["filename"] = path.name
    sections = (json.dumps(project, indent=2).encode(), custom, prefs, geometry.encode())
    lengths = " ".join(str(len(s)) for s in sections).encode()
    data = b"\n".join((MAGIC, lengths, b"".join(sections)))
    with path.open("xb") as file:
        file.write(data + b"\n" + str(zlib.crc32(data)).encode())


def replicate(geometry, size):
    # This is intentionally specific to the supplied example. Absolute coordinates
    # occur in top-level routing items and the first (at ...) of each footprint.
    header, *items = re.split(r"(?m)^  (?=\((?:footprint|segment|via|gr_rect|zone) )",
                              geometry.rstrip()[:-1])
    if len(items) != 17 or "(start 100 71) (end 124 86)" not in geometry:
        raise ValueError("The four-layer example changed. Check its panel pitch and objects.")
    parts = [header]
    for i in range(size * size):
        row, col = divmod(i, size)

        def translate(m):
            x = Decimal(m[2]) + col * 24
            y = Decimal(m[3]) + row * 15
            return f"({m[1]} {x} {y})"

        def rename(m):
            return f'(property "Reference" "{m[1]}{2 * i + int(m[2])}"'

        def identify(m):
            uid = uuid.uuid5(uuid.UUID(m[1]), str(i))
            return f'(uuid "{uid}")'

        for item in items:
            if item.startswith("(gr_rect "):
                if i == 0:
                    end = f"(end {100 + size * 24} {71 + size * 15})"
                    parts.append("  " + item.replace("(end 124 86)", end))
                continue
            # One pour per row keeps even the largest input inside the fill
            # budget. Its ground pads must connect via the pour alone.
            if item.startswith("(zone ") and col != row:
                continue
            if item.startswith("(segment ") and col == row and '(net "GND")' in item:
                continue
            limit = 1 if item.startswith("(footprint ") else 0
            moved = POINT.sub(translate, item, count=limit)
            moved = REFERENCE.sub(rename, moved)
            moved = NET.sub(lambda m: f'(net "{m[1]}_{i + 1}")', moved)
            parts.append("  " + IDENTITY.sub(identify, moved))
    parts.append(")\n")
    return "".join(parts)


def verify_counts(text, size):
    n = size * size
    counts = {
        "(footprint ": 4 * n, "(pad ": 10 * n, "(segment ": 8 * n - size,
        "(via blind ": n, "(via buried ": n, "(via (at ": n,
        "(zone ": size, "(gr_rect ": 1,
    }
    for token, count in counts.items():
        if text.count(token) != count:
            raise ValueError(f"Expected {count} occurrences of {token}")
    ids = IDENTITY.findall(text)
    if len(set(ids)) != len(ids) or len(set(REFERENCE.findall(text))) != 4 * n:
        raise ValueError("Invalid or duplicate identifiers")
    if len(set(NET.findall(text))) != 5 * n:
        raise ValueError("Expected five independent nets per cell")


def check(tool, folder, size):
    def run(*args, expected=0):
        result = subprocess.run([tool, *args], env=dict(os.environ, ROOKCAD_BUILTINS_ONLY="1"),
                                capture_output=True, text=True, timeout=240, cwd=folder)
        if result.returncode != expected:
            raise ValueError(f"{args[0]} returned {result.returncode} (expected {expected})"
                             f"\n{result.stdout}{result.stderr}")
        return result.stdout.strip()

    def drc(path, opens):
        output = run("--board-check", path, expected=opens)
        expected = f"{4 * size * size} footprints, {opens} unrouted connections, 0 layout issues"
        if output != expected:
            raise ValueError(f"Expected {expected!r}, got {output!r}")

    project, custom, prefs, original = read_board(SAMPLE)
    geometry = replicate(original, size)
    verify_counts(geometry, size)
    source = folder / "source.rookpcb"
    copy = folder / "large.rookpcb"
    broken = folder / "missing-via.rookpcb"
    write_board(source, project, custom, prefs, geometry)
    drc(source, 0)
    run("--save-board", source, copy)
    project["meta"]["filename"] = copy.name
    if read_board(copy) != (project, custom, prefs, geometry):
        raise ValueError("Board geometry, rules or routing settings changed during round trip")
    drc(copy, 0)

    # Break the last route, far from the origin. A truncated or partial check
    # cannot pass by reporting no errors in the first few thousand objects.
    before, _, after = geometry.rpartition("  (via buried ")
    write_board(broken, project, custom, prefs, before + after.split("\n", 1)[1])
    drc(broken, 1)
    n = size * size
    print(f"Verified {4*n} footprints, {10*n} pads, {5*n} nets, {8*n-size} tracks, "
          f"{3*n} vias and {size} pours. Removing the last buried via opened one connection.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rookcad", type=Path, default=ROOT / "rookcad", help="RookCAD executable")
    parser.add_argument("--size", type=int, default=12, help="cells per side, 1 to 32 (default 12)")
    parser.add_argument("--keep", type=Path, help="retain the three fixtures in a new directory")
    options = parser.parse_args()
    if not 1 <= options.size <= 32:
        parser.error("--size must be between 1 and 32")
    try:
        if options.keep:
            options.keep.mkdir()
        target = contextlib.nullcontext(options.keep) if options.keep else tempfile.TemporaryDirectory()
        with target as name:
            check(options.rookcad.resolve(), Path(name).resolve(), options.size)
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
