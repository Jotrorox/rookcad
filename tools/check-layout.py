#!/usr/bin/env python3
"""Verify RookCAD layout edits with native Gyr and KiCad 10's zone filler and DRC."""

import argparse
import contextlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples/layout/signal-link.kicad_pcb"
# Endpoints of the connection provided exclusively by the front copper pour.
B_IN = {"a80a79e7-16ea-5f3a-9ce7-c960d36ff422", "625bd23e-24bd-5196-8af9-3b64e30f0bcf"}


def run(*args):
    subprocess.run(args, cwd=ROOT, timeout=180, check=True)


def check_drc(kicad, board, poured):
    report = board.with_suffix(".json")
    if not poured and b"(filled_polygon" in board.read_bytes():
        raise ValueError("Removing the zone left behind its filled copper")
    # KiCad's console summary combines warnings and errors. Classify them
    # from the report so missing demo libraries do not hide real failures.
    result = subprocess.run(
        [kicad, "pcb", "drc", "--refill-zones", "--save-board", "--format", "json", "-o", report, board],
        cwd=ROOT, timeout=180, capture_output=True, text=True,
    )
    if result.returncode:
        raise ValueError(f"{board.name} DRC failed\n{result.stdout}\n{result.stderr}")
    data = json.loads(report.read_text(encoding="utf-8"))
    if "error" not in data["included_severities"]:
        raise ValueError(f"{board.name} DRC skipped errors")
    # This self-contained example embeds its footprints without installing
    # an Example library. Ignore only the resulting library warnings.
    for issue in data["violations"]:
        if issue["severity"] != "warning" or issue["type"] != "lib_footprint_issues":
            raise ValueError(f"{board.name} DRC found {issue['description']}")
    missing = data["unconnected_items"]
    if poured:
        if missing or b"(filled_polygon" not in board.read_bytes():
            raise ValueError("KiCad did not fill the zone and connect all pads")
    elif len(missing) != 1 or {item["uuid"] for item in missing[0]["items"]} != B_IN:
        raise ValueError("Removing the zone must disconnect only J1.2 and R2.1")
    print(f"KiCad checked {board.name} with {len(missing)} missing connections "
          f"and {len(data['violations'])} example library warnings", flush=True)


def check_net_limit(kicad, board):
    # A clean board could also mean KiCad silently ignored the assignment.
    # Tighten only GND on a copy. The moved trace and its two short leads
    # should fail, while equal-width tracks on other nets should still pass.
    probe = board.with_name("tight.kicad_pcb")
    for suffix in [".kicad_pcb", ".kicad_pro"]:
        shutil.copyfile(board.with_suffix(suffix), probe.with_suffix(suffix))
    rules = board.with_suffix(".kicad_dru").read_text(encoding="utf-8")
    probe.with_suffix(".kicad_dru").write_text(
        rules.replace("track_width (min 0.250000mm)", "track_width (min 0.310000mm)"),
        encoding="utf-8",
    )
    report = probe.with_suffix(".json")
    run(kicad, "pcb", "drc", "--refill-zones", "--format", "json", "-o", report, probe)
    data = json.loads(report.read_text(encoding="utf-8"))
    errors = [v for v in data["violations"] if v["severity"] == "error"]
    if data["unconnected_items"] or len(errors) != 3 or any(
        v["type"] != "track_width" or len(v["items"]) != 1
        or "[GND]" not in v["items"][0]["description"] for v in errors
    ):
        raise ValueError(f"Expected width errors only on the three GND segments, got {errors}")
    print("KiCad applied the tighter limit to all three GND tracks and no others.", flush=True)


def check(root, kicad, gyr):
    driver = root / "check-layout"
    run(gyr, "build", "tools/check-layout.gyr", "--host", "native", "--locked", "-o", driver)
    source = root / "original.kicad_pcb"
    edited = root / "edited.kicad_pcb"
    filled = root / "filled.kicad_pcb"
    removed = root / "removed.kicad_pcb"
    shutil.copyfile(SAMPLE, source)
    run(driver, "edit", source, edited)
    if source.read_bytes() != SAMPLE.read_bytes():
        raise ValueError("Editing changed the original board")
    for suffix in [".kicad_pcb", ".kicad_pro", ".kicad_dru"]:
        shutil.copyfile(edited.with_suffix(suffix), filled.with_suffix(suffix))
    check_drc(kicad, filled, poured=True)
    before = filled.read_bytes()
    reworked = root / "reworked.kicad_pcb"
    run(driver, "rework", filled, reworked)
    check_drc(kicad, reworked, poured=True)
    check_net_limit(kicad, reworked)
    run(driver, "remove", filled, removed)
    if filled.read_bytes() != before:
        raise ValueError("Removing the zone changed the input board")
    check_drc(kicad, removed, poured=False)
    rotated = root / "rotated.kicad_pcb"
    run(driver, "rotated", SAMPLE.with_name("rotated-zones.rookpcb"), rotated)
    check_drc(kicad, rotated, poured=True)
    run(driver, "rotated", rotated, root / "rotated-copy.rookpcb")
    print("Both readers verified the layer change and pour. Only B_IN opened after zone removal.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gyr", type=Path, default=ROOT / "tools/gyr")
    parser.add_argument("--kicad-cli", default="kicad-cli")
    parser.add_argument("--keep", type=Path, help="Create a new directory and keep the boards and reports")
    args = parser.parse_args()
    try:
        with contextlib.ExitStack() as stack:
            if args.keep:
                root = args.keep.resolve()
                root.mkdir()
            else:
                root = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="rook-layout-")))
            run(args.kicad_cli, "version")
            check(root, args.kicad_cli, args.gyr.resolve())
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print(f"FAIL  {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
