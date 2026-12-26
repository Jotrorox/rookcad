#!/usr/bin/env python3
"""Compare physical pin connectivity with an independent KiCad XML export."""

import argparse
import contextlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


def schematics(source):
    if source.is_dir():
        # A subsheet can occur multiple times with different annotations.
        # Compare each complete project once. Ignore board-only examples.
        for project in sorted(source.rglob("*.kicad_pro")):
            root = project.with_suffix(".kicad_sch")
            if root.is_file():
                yield root
    elif source.suffix in (".kicad_pro", ".kicad_sch"):
        root = source.with_suffix(".kicad_sch")
        if root.is_file():
            yield root


def partition(groups):
    """Group by reference and pad. Ignore net spelling, ordering and stacked pins."""
    pins = {}
    for group in groups:
        members = frozenset(group)
        for pin in members:
            if not all(pin):
                raise ValueError(f"Missing reference or pin number in {pin!r}")
            if pin in pins:
                raise ValueError(f"{pin[0]}.{pin[1]} appears on more than one net")
            pins[pin] = members
    return pins


def kicad_nodes(path):
    nets = ET.parse(path).find("./nets")
    if nets is None:
        raise ValueError("KiCad XML has no netlist")
    return partition(
        ((pin.attrib["ref"], pin.attrib["pin"]) for pin in net.findall("node"))
        for net in nets.findall("net")
    )


def native_nodes(report):
    if report["report"] != "project-check":
        raise ValueError("Expected a RookCAD project report")
    return partition(
        ((pin["reference"], pin["pin"]) for pin in net["pins"])
        for net in report["nets"]
    )


def describe(group):
    if group is None:
        return "missing"
    names = [f"{ref}.{pin}" for ref, pin in sorted(group)[:8]]
    if len(group) > 8:
        names.append(f"and {len(group) - 8} more")
    return " ".join(names)


def compare(expected, actual, stage):
    # Compare each net once. Repeating a large power net comparison for
    # every member would be quadratic in the number of connected pads.
    seen = set()
    for pin in sorted(expected.keys() | actual.keys()):
        group = expected.get(pin)
        if group in seen:
            continue
        result = actual.get(pin)
        if group != result:
            raise ValueError(
                f"{stage} differs at {pin[0]}.{pin[1]}. "
                f"Expected [{describe(group)}], got [{describe(result)}]"
            )
        seen.add(group)
    return len(seen)


def reference_copy(sch, folder):
    # KiCad writes project-local preferences even on a netlist export.
    # Run it on a copy. Keep all sheet filenames and relative paths so
    # references to reused child sheets resolve in the same context.
    dest = folder / "reference"
    files = [
        path for path in sch.parent.rglob("*.kicad_sch")
        if folder.parent not in path.parents and path.is_file()
    ]
    project = sch.with_suffix(".kicad_pro")
    if project.is_file():
        files.append(project)
    for path in files:
        target = dest / path.relative_to(sch.parent)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    return dest / sch.name


def check_one(sch, folder, args):
    folder.mkdir()
    manifest = folder / "native" / "project.rookpro"
    review = folder / "review.json"

    def run(*cmd, cwd=folder):
        with (folder / "commands.log").open("ab") as log:
            log.write((repr(list(map(str, cmd))) + "\n").encode())
            log.flush()
            result = subprocess.run(
                cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=log, timeout=args.timeout
            )
            log.write(result.stdout)
        if result.returncode:
            reason = result.stdout.decode(errors="replace").strip()
            raise ValueError(f"{Path(cmd[0]).name} {cmd[1]} failed ({result.returncode}) {reason[:500]}")

    def export(sheet, name):
        dest = folder / name
        run(args.kicad_cli, "sch", "export", "netlist", "--format", "kicadxml",
            "-o", dest, sheet, cwd=sheet.parent)
        return kicad_nodes(dest)

    expected = export(reference_copy(sch, folder), "source.xml")
    run(args.rookcad, "--import-kicad-project", sch, manifest.parent)
    run(args.rookcad, "--project-report", manifest, review)
    report = json.loads(review.read_text(encoding="utf-8"))
    nets = compare(expected, native_nodes(report), "Imported schematic")
    if args.round_trip or args.review_copy:
        bundle = folder / "bundle"
        run(args.rookcad, "--project-schematic" if args.review_copy else "--project-bundle", manifest, bundle)
        compare(expected, export(bundle / "RookCAD.kicad_sch", "round-trip.xml"), "Exported schematic")
    return {
        "sheets": len(report["sheets"]), "pins": len(expected), "nets": nets,
        "errors": report["errors"], "warnings": report["warnings"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="KiCad project, root schematic or tree of projects")
    parser.add_argument("--rookcad", type=Path, default=Path("./rookcad"))
    parser.add_argument("--kicad-cli", default="kicad-cli")
    parser.add_argument("--keep", type=Path, help="Create this new directory for the inputs to each comparison and the results")
    checks = parser.add_mutually_exclusive_group()
    checks.add_argument("--review-copy", action="store_true", help="Compare the exported schematic even with ERC errors or missing footprints")
    checks.add_argument("--round-trip", action="store_true", help="Also require a checked KiCad bundle and compare its pins")
    parser.add_argument("--timeout", type=int, default=180, help="Seconds allowed for each command")
    args = parser.parse_args()
    args.rookcad = args.rookcad.resolve()
    kicad = shutil.which(args.kicad_cli)
    if not kicad or not args.rookcad.is_file() or args.timeout < 1:
        parser.error("Provide a RookCAD executable, kicad-cli and a positive timeout")
    args.kicad_cli = Path(kicad).resolve()
    source = args.source.resolve()
    files = list(schematics(source))
    if not files:
        parser.error("No KiCad root schematics found")
    results = []
    failures = 0
    with contextlib.ExitStack() as stack:
        if args.keep:
            root = args.keep.resolve()
            try:
                root.mkdir()
            except OSError as error:
                parser.error(str(error))
        else:
            root = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="rook-check-")))
        for number, sheet in enumerate(files, 1):
            ident = f"{number:03d}"
            title = str(sheet.relative_to(source)) if source.is_dir() else sheet.name
            row = {"id": ident, "project": title}
            try:
                row.update(check_one(sheet, root / ident, args))
                outcome = (f"OK  {row['pins']} pins, {row['nets']} nets, "
                           f"RookCAD ERC {row['errors']} errors, {row['warnings']} warnings")
            except (OSError, ValueError, KeyError, ET.ParseError, subprocess.TimeoutExpired) as error:
                failures += 1
                row["failure"] = str(error)
                outcome = f"FAIL  {error}"
            print(ident, title, outcome, flush=True)
            results.append(row)
        if args.keep:
            (root / "summary.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    totals = [sum(row.get(key, 0) for row in results) for key in ("pins", "nets")]
    print(f"{len(files) - failures}/{len(files)} projects match, {totals[0]} pins on {totals[1]} nets")
    return int(failures != 0)


if __name__ == "__main__":
    sys.exit(main())
