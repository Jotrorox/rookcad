#!/usr/bin/env python3
"""Compare connectivity, names, classes and assembly settings using independent KiCad XML exports."""

import argparse
from collections import Counter, namedtuple
import contextlib
import filecmp
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


Network = namedtuple("Network", "pins attributes component_classes assembly")
ASSEMBLY = {"dnp": "dnp", "exclude_bom": "exclude_from_bom", "exclude_board": "exclude_from_board"}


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


def partition(groups, component_classes=(), assembly=()):
    """Keep attributes separate so renames can never mask connectivity errors."""
    pins = {}
    attributes = {}
    for group, name, classes in groups:
        members = frozenset(group)
        if not members:
            continue
        attributes[members] = (name, classes)
        for pin in members:
            if not all(pin):
                raise ValueError(f"Missing reference or pin number in {pin!r}")
            if pin in pins:
                raise ValueError(f"{pin[0]}.{pin[1]} appears on more than one net")
            pins[pin] = members
    # Component classes apply to a package, including every gate of a
    # multi-unit symbol. Keep each gate's row so one missing assignment
    # cannot be hidden by taking the union over a package.
    by_ref = {}
    for ref, names in component_classes:
        by_ref.setdefault(ref, set()).add(tuple(sorted(set(names))))
    flags = {}
    for ref, names in assembly:
        flags.setdefault(ref, set()).add(tuple(sorted(names)))
    return Network(pins, attributes, {ref: values for ref, values in by_ref.items() if values != {()}}, flags)


def kicad_nodes(path):
    doc = ET.parse(path)
    nets = doc.find("./nets")
    if nets is None:
        raise ValueError("KiCad XML has no netlist")
    groups = (
        ([(pin.attrib["ref"], pin.attrib["pin"]) for pin in net.findall("node")],
         net.attrib["name"], net.get("class") or "Default")
        for net in nets.findall("net")
    )
    classes = (
        (part.attrib["ref"], (v.text for v in part.findall("./component_classes/class") if v.text))
        for part in doc.findall("./components/comp")
    )
    # KiCad emits the effective flags as presence-only properties. Keep
    # unflagged components too, including packages without electrical pins.
    assembly = (
        (part.attrib["ref"], {v.get("name") for v in part.findall("property")
                              if v.get("name") in ASSEMBLY.values() and "value" not in v.attrib})
        for part in doc.findall("./components/comp")
    )
    return partition(groups, classes, assembly)


def native_nodes(report):
    if report["report"] != "project-check":
        raise ValueError("Expected a RookCAD project report")
    groups = (
        ([(pin["reference"], pin["pin"]) for pin in net["pins"]],
         net.get("kicad_name", "" if net["labels"] else None),
         ",".join(net.get("classes", [])) or net.get("class") or "Default")
        for net in report["nets"]
    )
    classes = ((part["reference"], part.get("component_classes", [])) for part in report.get("components", []))
    assembly = (
        (part["reference"], [prop for key, prop in ASSEMBLY.items() if part.get(key)])
        for part in report.get("components", [])
    )
    return partition(groups, classes, assembly)


def compare_units(before, after):
    """KiCad XML omits simulation settings and the provenance of each flag."""
    def units(report):
        return Counter(
            (part["reference"], part["unit"], tuple(key for key in (*ASSEMBLY, "exclude_sim") if part.get(key)),
             part.get("area_rules", 0))
            for part in report["components"]
        )

    expected, actual = units(before), units(after)
    if expected != actual:
        lost = sorted((expected - actual).items())[:3]
        added = sorted((actual - expected).items())[:3]
        raise ValueError(f"Reimported component units or attributes differ. Lost {lost}, added {added}")


def describe(group):
    if group is None:
        return "missing"
    names = [f"{ref}.{pin}" for ref, pin in sorted(group)[:8]]
    if len(group) > 8:
        names.append(f"and {len(group) - 8} more")
    return " ".join(names)


def compare(expected, actual, stage, args, native=False):
    # Compare each net once. Repeating a large power net comparison for
    # every member would be quadratic in the number of connected pads.
    seen = set()
    for pin in sorted(expected.pins.keys() | actual.pins.keys()):
        group = expected.pins.get(pin)
        if group in seen:
            continue
        result = actual.pins.get(pin)
        if group != result:
            raise ValueError(
                f"{stage} differs at {pin[0]}.{pin[1]}. "
                f"Expected [{describe(group)}], got [{describe(result)}]"
            )
        seen.add(group)
        name, classes = expected.attributes[group]
        found, membership = actual.attributes[result]
        # Native unnamed nets use a stable @ref.pin identifier. KiCad
        # generates a name for them. Compare those names after export.
        anonymous = native and found is None and name.startswith(("unconnected-(", "Net-("))
        if args.names and not anonymous and name != found:
            raise ValueError(f"{stage} net name differs on [{describe(group)}]. "
                             f"Expected {name!r}, got {found!r}")
        if args.classes and classes != membership:
            raise ValueError(f"{stage} classes differ on {name!r} [{describe(group)}]. "
                             f"Expected {classes!r}, got {membership!r}")
    if args.classes:
        for ref in sorted(expected.component_classes.keys() | actual.component_classes.keys()):
            wanted = expected.component_classes.get(ref, {()})
            got = actual.component_classes.get(ref, {()})
            if wanted != got:
                raise ValueError(f"{stage} component classes differ on {ref}. "
                                 f"Expected {sorted(wanted)!r}, got {sorted(got)!r}")
    if args.attributes:
        for ref in sorted(expected.assembly.keys() | actual.assembly.keys()):
            wanted, got = expected.assembly.get(ref), actual.assembly.get(ref)
            # Pseudo-components such as #SYM logos are absent from KiCad
            # XML. Limit the exception to hidden, non-manufactured artwork.
            if (native and wanted is None and ref.startswith("#") and
                    all({"exclude_from_board", "exclude_from_bom"}.issubset(v) for v in got)):
                continue
            if wanted != got:
                raise ValueError(f"{stage} assembly attributes differ on {ref}. "
                                 f"Expected {sorted(wanted or [])!r}, got {sorted(got or [])!r}")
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


def exact_source_files(sch, folder, count):
    """Match only linked drawings, including sheets shared by several channels."""
    files = sorted(path.relative_to(folder) for path in folder.rglob("*.kicad_sch"))
    if Path(sch.name) not in files or len(files) != count:
        raise ValueError(f"Expected {count} drawings including {sch.name}, got {len(files)}")
    expected = list(files)
    project = sch.with_suffix(".kicad_pro")
    if project.is_file() and not project.is_symlink():
        expected.append(Path(project.name))
    for name in expected:
        source, copy = sch.parent / name, folder / name
        if not source.is_file() or not copy.is_file() or not filecmp.cmp(source, copy, shallow=False):
            raise ValueError(f"Unedited source file differs: {name}")
    return files


def update_copy(sch, manifest, folder, run, args):
    """Check a byte-preserving no-op first. Then edit every distinct drawing."""
    original = folder / "unchanged"
    run(args.rookcad, "--update-kicad-project", manifest, sch, original)
    data = json.loads(manifest.read_text(encoding="utf-8"))
    pages = {row["file"] for row in data["sheets"]}
    copied = exact_source_files(sch, original, len(pages))
    marker = "RookCAD source update check"
    drawing = folder / "marker.json"
    drawing.write_text(json.dumps([{"kind": "text", "at": [0, 0], "size": 1.5, "text": marker}]), encoding="utf-8")
    replacements = {}
    for number, name in enumerate(sorted(pages)):
        target = manifest.parent / f"edited-{number}.rooksch"
        run(args.rookcad, "--draw", manifest.parent / name, target, drawing)
        replacements[name] = target.name
    for row in data["sheets"]:
        row["file"] = replacements[row["file"]]
    edited = manifest.parent / "edited.rookpro"
    edited.write_text(json.dumps(data), encoding="utf-8")
    output = folder / "updated"
    run(args.rookcad, "--update-kicad-project", edited, sch, output)
    for name in copied:
        before = (original / name).read_bytes().count(marker.encode())
        if (output / name).read_bytes().count(marker.encode()) != before + 1:
            raise ValueError(f"Expected one added note on {name}")
    return output / sch.name, len(copied)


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
    imported = native_nodes(report)
    nets = compare(expected, imported, "Imported schematic", args, native=True)
    updated = 0
    if args.round_trip or args.review_copy or args.source_update:
        if args.source_update:
            generated, updated = update_copy(sch, manifest, folder, run, args)
        else:
            bundle = folder / "bundle"
            run(args.rookcad, "--project-schematic" if args.review_copy else "--project-bundle", manifest, bundle)
            generated = bundle / "RookCAD.kicad_sch"
        compare(expected, export(generated, "round-trip.xml"), "Exported schematic", args)
        if args.reimport:
            reopened = folder / "reopened"
            second = folder / "reopened.json"
            run(args.rookcad, "--import-kicad-project", generated, reopened)
            run(args.rookcad, "--project-report", reopened / "project.rookpro", second)
            snapshot = json.loads(second.read_text(encoding="utf-8"))
            compare(expected, native_nodes(snapshot), "Reimported schematic", args, native=True)
            if args.attributes:
                compare_units(report, snapshot)
    return {
        "sheets": len(report["sheets"]), "pins": len(expected.pins), "nets": nets,
        "named": sum(bool(name) for name, _ in imported.attributes.values()),
        "classified_packages": len(expected.component_classes),
        "packages": len(expected.assembly), "units": len(report.get("components", [])),
        "checked_attributes": args.attributes,
        "checked_names": args.names, "checked_classes": args.classes,
        "checked_export": args.round_trip or args.review_copy or args.source_update,
        "checked_reimport": args.reimport, "updated_drawings": updated,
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
    checks.add_argument("--source-update", action="store_true", help="Require unchanged files to match byte for byte, add a note to each drawing and check the updated KiCad project")
    parser.add_argument("--names", action="store_true", help="Check all named nets and KiCad's generated names on export")
    parser.add_argument("--classes", action="store_true", help="Compare ordered net classes and component class assignments per package")
    parser.add_argument("--attributes", action="store_true", help="Compare package DNP, BOM and board flags. With --reimport, check each unit's simulation and area settings too")
    parser.add_argument("--reimport", action="store_true", help="Import the exported project into a second native directory and check it again")
    parser.add_argument("--timeout", type=int, default=180, help="Seconds allowed for each command")
    args = parser.parse_args()
    if args.reimport and not (args.round_trip or args.review_copy or args.source_update):
        parser.error("--reimport requires --round-trip, --review-copy or --source-update")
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
    pins, nets, named = (sum(row.get(key, 0) for row in results) for key in ("pins", "nets", "named"))
    suffix = f", {named} named" if args.names else ""
    if args.source_update:
        updated = sum(row.get("updated_drawings", 0) for row in results)
        suffix += f", {updated} drawings preserved and edited"
    if args.classes:
        classified = sum(row.get("classified_packages", 0) for row in results)
        suffix += f", {classified} classified packages"
    if args.attributes:
        packages = sum(row.get("packages", 0) for row in results)
        suffix += f", {packages} package attributes checked"
        if args.reimport:
            units = sum(row.get("units", 0) for row in results)
            suffix += f", {units} units reopened"
    print(f"{len(files) - failures}/{len(files)} projects match, {pins} pins on {nets} nets{suffix}")
    return int(failures != 0)


if __name__ == "__main__":
    sys.exit(main())
