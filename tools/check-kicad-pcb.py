#!/usr/bin/env python3
"""Exercise RookCAD PCB creation and reannotation against KiCad 10's own reader and writer."""

import argparse
import contextlib
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
BOARD = "RookCAD.kicad_pcb"


def run(*args):
    result = subprocess.run(args, capture_output=True, text=True, timeout=180)
    if result.returncode:
        raise ValueError(f"{' '.join(map(str, args))} failed\n{result.stdout}\n{result.stderr}")
    return result.stdout.strip()


def check_board(rookcad, kicad, design, board, count, save=False):
    """KiCad must actually compare the schematic, including warning-level differences."""
    report = board.with_suffix(".drc.json")
    options = ["--refill-zones", "--save-board"] if save else []
    run(kicad, "pcb", "drc", "--schematic-parity", "--format", "json", *options, "-o", report, board)
    data = json.loads(report.read_text(encoding="utf-8"))
    if data["schematic_parity"] != []:
        issues = data["schematic_parity"]
        raise ValueError(f"{design.name} has {len(issues)} schematic parity issues. First: {issues[0]['description']}")
    if not {"warning", "error"}.issubset(data["included_severities"]):
        raise ValueError("KiCad must include warnings and errors")
    # These are unrouted drafts, but both the first layout and the
    # reannotated copy must carry the correct package definitions.
    for issue in data["violations"]:
        if issue["type"].startswith("lib_footprint"):
            raise ValueError(f"{board.name} library check failed: {issue['description']}")
    review = run(rookcad, "--eco", design, board)
    if review != f"{count} matched footprints, 0 changes, 0 conflicts":
        raise ValueError(f"{design.name} still differs from its board\n{review}")

    output = board.with_suffix(".pos.csv")
    run(kicad, "pcb", "export", "pos", "--format", "csv", "--units", "mm", "-o", output, board)
    with output.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"Ref", "Val", "Package", "PosX", "PosY", "Rot", "Side"}.issubset(reader.fieldnames or ()):
            raise ValueError("Unexpected KiCad position file")
        rows = list(reader)
    positions = {row.pop("Ref"): row for row in rows}
    if len(positions) != count or len(rows) != count:
        raise ValueError(f"Expected {count} unique footprints in {output}")
    return positions


def probe(rookcad, design, board, pin, net):
    result = run(rookcad, "--cross-probe", design, board, pin)
    instance, symbol, sheet, pad = result.splitlines()
    ref, uuid = symbol.split("    PCB UUID ")
    if ref != pin or not uuid or not pad.endswith("  " + net):
        raise ValueError(f"Unexpected probe result for {pin}\n{result}")
    return instance, uuid, sheet, pad


def check_example(root, rookcad, kicad, controller):
    if controller:
        source = EXAMPLES / "controller/f405.rookpro"
        count = 35
        rename = {"U1": "U91"}
        reference, pad, net = "U1", ".44", "USB_D-"
    else:
        source = EXAMPLES / "hierarchy/blocks.rookpro"
        count = 8
        rename = {"R101": "R1", "R201": "R2", "C101": "C1", "C201": "C2"}
        reference, pad, net = "R201", ".1", "/IN2"

    work = root / source.stem
    work.mkdir()
    design = work / source.name
    shutil.copyfile(source, design)
    for sheet in source.parent.glob("*.rooksch"):
        shutil.copyfile(sheet, work / sheet.name)
    before = work / "original" / BOARD
    after = work / "reannotated" / BOARD
    revised = work / "renumbered.rookpro"
    run(rookcad, "--project-bundle", design, before.parent)
    if controller:
        run(rookcad, "--create-pcb", design, before)
        shutil.copyfile(design, revised)
        run(rookcad, "--project-ref", revised, "controller", reference, rename[reference])
    else:
        # KiCad fills out the minimal board in our scratch directory. Test
        # the same ECO path a user would take with an existing empty PCB.
        blank = work / "blank.kicad_pcb"
        blank.write_text('(kicad_pcb (version 20260206) (generator "rookcad") (general (thickness 1.6)))\n')
        run(kicad, "pcb", "drc", "--refill-zones", "--save-board", "-o", work / "blank.rpt", blank)
        run(rookcad, "--apply-eco", design, blank, before)
        run(rookcad, "--project-annotate", design, revised, "--reset")

    # The input to the second ECO is KiCad's own serialization, with the
    # footprint IDs, pad IDs, paths and geometry that must survive the edit.
    initial = check_board(rookcad, kicad, design, before, count, save=True)
    original = before.read_bytes()
    target = probe(rookcad, design, before, reference + pad, net)
    run(rookcad, "--project-bundle", revised, after.parent)
    run(rookcad, "--apply-eco", revised, before, after)
    updated = check_board(rookcad, kicad, revised, after, count)
    if updated != {rename.get(ref, ref): row for ref, row in initial.items()}:
        raise ValueError(f"{source.name} footprint assignments, sides, angles or locations changed")
    if target != probe(rookcad, revised, after, rename[reference] + pad, net):
        raise ValueError(f"{source.name} lost the original package identity or pin location")
    restored = work / "restored.kicad_pcb"
    run(rookcad, "--apply-eco", design, after, restored)
    if before.read_bytes() != original or restored.read_bytes() != original:
        raise ValueError(f"{source.name} changed the source board or failed byte-for-byte restoration")
    noun = "reference" if len(rename) == 1 else "references"
    print(f"{source.name}: {count} placements retained, {len(rename)} {noun} changed, "
          "zero parity issues before and after, original board restored exactly", flush=True)


def check_mismatch(kicad, board):
    """A 20 µm change to one land must still trigger the real KiCad comparison."""
    variant = board.with_stem("edited-pad")
    text = board.read_text(encoding="utf-8")
    reference = text.index('(property "Reference" "C1"')
    pad = text.index('(pad "1" ', reference)
    start = text.index("(size ", pad) + len("(size ")
    end = text.index(" ", start)
    variant.write_text(text[:start] + f"{float(text[start:end]) + .02:.4f}" + text[end:], encoding="utf-8")
    shutil.copyfile(board.with_suffix(".kicad_pro"), variant.with_suffix(".kicad_pro"))
    report = variant.with_suffix(".json")
    run(kicad, "pcb", "drc", "--refill-zones", "--format", "json", "-o", report, variant)
    issues = json.loads(report.read_text(encoding="utf-8"))["violations"]
    if len(issues) != 1 or issues[0]["type"] != "lib_footprint_mismatch" or issues[0]["severity"] != "warning":
        raise ValueError(f"Expected exactly one library warning after editing C1, got {issues[:2]}")


def check_routed(root, rookcad, kicad):
    """Refill a separate export so the native reference board stays untouched."""
    project = EXAMPLES / "controller/f405.rookpro"
    board = root / "routed.kicad_pcb"
    report = root / "routed.json"
    source = project.with_suffix(".rookpcb")
    run(rookcad, "--save-board", source, board)
    modules = sorted((root / "RookCAD-footprints").glob("*.pretty/*.kicad_mod"))
    if not (root / "fp-lib-table").is_file() or len(modules) != 10:
        raise ValueError("Expected the controller's ten distinct footprints in local libraries")
    # A local copy of a native package must not mask external model links.
    def links(path):
        return {part["ref"]: part["models"] for part in json.loads(run(rookcad, "--board-models", path))["parts"]}

    if links(source) != links(board):
        raise ValueError("The footprint library changed model resolution during board export")
    check_mismatch(kicad, board)
    run(kicad, "pcb", "drc", "--refill-zones", "--save-board", "--exit-code-violations",
        "--format", "json", "-o", report, board)
    result = json.loads(report.read_text(encoding="utf-8"))
    if not {"warning", "error"}.issubset(result["included_severities"]):
        raise ValueError("The controller report omitted warnings or errors")
    if result["unconnected_items"]:
        raise ValueError("The routed controller has open connections after refill")
    if result["violations"]:
        raise ValueError(f"Unexpected routed controller issue: {result['violations'][0]['description']}")
    run(rookcad, "--board-check", board)
    if run(rookcad, "--eco", project, board) != "35 matched footprints, 0 changes, 0 conflicts":
        raise ValueError("The refilled controller no longer matches the original project")
    print("Routed controller passed both checkers after refill, 35 placements, 10 local packages, zero warnings")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rookcad", type=Path, default=Path("./rookcad"))
    parser.add_argument("--kicad-cli", default="kicad-cli")
    parser.add_argument("--keep", type=Path, help="Create a new directory and retain the generated projects and reports")
    args = parser.parse_args()
    rookcad = args.rookcad.resolve()
    kicad = shutil.which(args.kicad_cli)
    if not rookcad.is_file() or not kicad:
        parser.error("Provide a RookCAD executable and kicad-cli")
    try:
        with contextlib.ExitStack() as stack:
            if args.keep:
                root = args.keep.resolve()
                root.mkdir()
            else:
                root = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="rook-pcb-")))
            print("KiCad", run(kicad, "version"), flush=True)
            for controller in (False, True):
                check_example(root, rookcad, kicad, controller)
            check_routed(root, rookcad, kicad)
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
        print(f"FAIL  {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
