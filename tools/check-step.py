#!/usr/bin/env python3
"""Read exported STEP assemblies with Open CASCADE and measure their solids.

Run with cadquery-ocp installed, or use the uv command in docs/pcb-3d.md.
"""

import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path

from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool

try:
    from OCP.collections import Sequence_TDF_Label as LabelSequence
except ImportError:
    from OCP.TDF import TDF_LabelSequence as LabelSequence


ROOT = Path(__file__).resolve().parents[1]
LAYOUTS = ROOT / "examples/layout"
TOOL = (ROOT / "rookcad").resolve()


def read_assembly(source, destination, *, strict=False, min_colors=2):
    command = [TOOL, "--board-step", source, destination]
    if strict:
        command.append("--strict")
    subprocess.run(command, check=True, timeout=120)
    data = destination.read_bytes()
    protected = subprocess.run(command, capture_output=True, timeout=30)
    assert protected.returncode == 2 and destination.read_bytes() == data
    return inspect_assembly(destination, min_colors)


def inspect_assembly(destination, min_colors=1):
    reader = STEPCAFControl_Reader()
    doc = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    assert reader.ReadFile(str(destination)) == IFSelect_RetDone
    assert reader.Transfer(doc)
    colors = LabelSequence()
    XCAFDoc_DocumentTool.ColorTool_s(doc.Main()).GetColors(colors)
    assert colors.Length() >= min_colors
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    roots, children = LabelSequence(), LabelSequence()
    tool.GetFreeShapes(roots)
    assert roots.Length() == 1
    assert tool.GetComponents_s(roots.Value(1), children)
    parts = {}
    for i in range(1, children.Length() + 1):
        label = children.Value(i)
        name = TDataStd_Name()
        assert label.FindAttribute(TDataStd_Name.GetID_s(), name)
        ref = name.Get().ToExtString()
        assert ref not in parts
        shape = tool.GetShape_s(label)
        assert not shape.IsNull() and BRepCheck_Analyzer(shape).IsValid(), ref
        box, props = Bnd_Box(), GProp_GProps()
        BRepBndLib.AddOptimal_s(shape, box)
        BRepGProp.VolumeProperties_s(shape, props)
        assert props.Mass() > 0, ref
        bounds = tuple(
            value
            for point in (box.CornerMin(), box.CornerMax())
            for value in (point.X(), point.Y(), point.Z())
        )
        parts[ref] = props.Mass(), bounds
    return parts


def geometry_report(path):
    parts = inspect_assembly(path)
    if "PCB" not in parts:
        raise ValueError("Expected a RookCAD assembly with a PCB occurrence")
    items = [
        dict(reference=ref, volume_mm3=round(volume, 6),
             min_mm=[round(v, 6) for v in bounds[:3]], max_mm=[round(v, 6) for v in bounds[3:]])
        for ref, (volume, bounds) in parts.items()
    ]
    return dict(reader="Open CASCADE", file=path.name, valid_occurrences=len(items), parts=items)


def near(value, expected):
    assert math.isclose(value, expected, abs_tol=1e-6), (value, expected)


def check_linked_products(directory):
    # Generate an eccentric annulus as a real nested STEP product so the
    # test can run on a machine without installed component libraries.
    header = """(kicad_pcb (version 20260206) (generator rookcad)
 (layers (0 "F.Cu" signal) (2 "B.Cu" signal) (25 "Edge.Cuts" user))"""
    ring = directory / "ring.kicad_pcb"
    ring.write_text(header + """
 (general (thickness 1.0))
 (gr_circle (center 2 1) (end 3 1) (layer "Edge.Cuts"))
 (gr_circle (center 2 1) (end 2.3 1) (layer "Edge.Cuts")))""")
    link = directory / "ring.step"
    subprocess.run([TOOL, "--board-step", ring, link, "--strict"], check=True, timeout=30)
    original = link.read_bytes().replace(b"DATA;", b"DATA; /* #222; */", 1)
    original = original.replace(b"'Substrate'", b"'Ring #42; 1'' part'")
    link.write_bytes(original)
    board = directory / "linked.kicad_pcb"
    board.write_text(header + """
 (general (thickness 1.6))
 (footprint "Example:Ring" (layer "F.Cu") (at 4 2 90) (property "Reference" "A1")
    (model "ring.step" (offset (xyz 0 0 0.4))))
 (footprint "Example:Ring" (layer "B.Cu") (at -4 2) (property "Reference" "A2")
    (model "ring.step" (offset (xyz 0 0 1))))
 (footprint "Example:Pair" (layer "F.Cu") (at 0 5) (property "Reference" "A3")
    (model "ring.step") (model "ring.step" (offset (xyz -4 0 0))))
 (gr_circle (center 0 0) (end 10 0) (layer "Edge.Cuts")))""")
    output = directory / "linked.step"
    # The board and the test rings all use the same substrate colour.
    products = read_assembly(board, output, strict=True, min_colors=1)
    assert set(products) == {"PCB", "A1", "A2", "A3"}
    assert output.read_bytes().count(b"'Ring #42; 1'' part'") == 4
    for ref, bounds in {
        "A1": (4, -1, 2, 6, 1, 3),
        "A2": (-3, -2, -2, -1, 0, -1),
        "A3": (-3, -7, 1.6, 3, -5, 2.6),
    }.items():
        near(products[ref][0], math.pi * (1 - 0.3**2) * (2 if ref == "A3" else 1))
        for value, expected in zip(products[ref][1], bounds):
            near(value, expected)

    failed = directory / "incomplete.step"
    for broken in (
        original.replace(b"CLOSED_SHELL('',(", b"CLOSED_SHELL('',(#9999999,", 1),
        original.replace(b"CLOSED_SHELL(", b"OPEN_SHELL(", 1),
        original + b"DATA;ENDSEC;",
    ):
        assert broken != original
        link.write_bytes(broken)
        result = subprocess.run([TOOL, "--board-step", board, failed, "--strict"],
                                capture_output=True, timeout=30)
        assert result.returncode == 2 and not failed.exists(), result


def run(directory):
    signal = read_assembly(LAYOUTS / "signal-link.rookpcb", directory / "signal.step")
    assert set(signal) == {"PCB", "R1", "R2", "J1", "J2"}
    volume, bounds = signal["PCB"]
    near(volume, (24 * 15 - 6 * math.pi * 0.5**2) * 1.6)
    near(bounds[2], 0)
    near(bounds[5], 1.6)
    near(signal["R1"][1][2], 1.63)

    stack = read_assembly(LAYOUTS / "four-layer.rookpcb", directory / "stack.stp")
    near(stack["PCB"][1][5], 1.8)
    # F.Cu to In1.Cu, In1.Cu to In2.Cu and a through hole. Internal
    # depths terminate at the centre of each 35 micrometre foil.
    plated = (24 * 15 - 6 * math.pi * 0.5**2) * 1.8
    blind_depth = 0.01 + 1.5 * 0.035 + 0.546667
    buried_depth = 0.035 + 0.546667
    near(stack["PCB"][0], plated - math.pi * 0.15**2 * (1.8 + blind_depth + buried_depth))

    disc = read_assembly(LAYOUTS / "milled-disc.rookpcb", directory / "disc.step")
    drills = math.pi * (6 * 0.5**2 + 0.2**2)
    slot = 6 * 2 + math.pi
    near(disc["PCB"][0], (math.pi * (20**2 - 2**2) - drills - slot) * 1.6)

    advanced = read_assembly(LAYOUTS / "advanced.rookpcb", directory / "advanced.step")
    assert set(advanced) == set(signal)
    volume, bounds = advanced["PCB"]
    near(bounds[3] - bounds[0], 26)
    near(bounds[4] - bounds[1], 17)
    rounded = 26 * 17 - (4 - math.pi) * 3**2
    openings = 2 * math.pi + 4 * 1.4 + math.pi * 0.7**2
    # Arc midpoints are rounded to the nearest nanometre in the native file.
    assert math.isclose(volume, (rounded - drills - openings) * 1.6, abs_tol=0.00005), volume

    # A linked tetrahedron, translated, scaled and mounted on the rear.
    # The unpopulated connector still contributes its rotated drill slot.
    points = ["0 0 0", "1 0 0", "0 1 0", "0 0 1"]
    faces = ["012", "031", "023", "132"]
    with (directory / "body.stl").open("w") as f:
        f.write("solid body\n")
        for face in faces:
            f.write("facet normal 0 0 0\nouter loop\n")
            for index in face:
                f.write(f"vertex {points[int(index)]}\n")
            f.write("endloop\nendfacet\n")
        f.write("endsolid body\n")
    board = directory / "curves.kicad_pcb"
    board.write_text(
        """(kicad_pcb (version 20260206) (generator rookcad) (general (thickness 2.4))
 (layers (0 "F.Cu" signal) (2 "B.Cu" signal) (25 "Edge.Cuts" user))
 (footprint "Example:Test" (layer "B.Cu") (at 4 2 90) (property "Reference" "D2")
   (model "body.stl" (scale (xyz 1 2 3)) (offset (xyz 0 0 1))))
 (footprint "Example:Test" (layer "F.Cu") (at -5 0) (property "Reference" "J1") (attr dnp)
   (pad "1" thru_hole oval (at 0 0 45) (size 2 3) (drill oval 1 2) (layers "*.Cu" "*.Mask")))
 (gr_line (start -10 -10) (end 0 -10) (layer "Edge.Cuts"))
 (gr_arc (start 0 -10) (mid 10 0) (end 0 10) (layer "Edge.Cuts"))
 (gr_line (start 0 10) (end -10 10) (layer "Edge.Cuts"))
 (gr_line (start -10 10) (end -10 -10) (layer "Edge.Cuts"))
 (gr_circle (center 0 0) (end 1 0) (layer "Edge.Cuts")))"""
    )
    curved = read_assembly(board, directory / "curves.step")
    assert set(curved) == {"PCB", "D2"}
    near(curved["PCB"][0], (200 + 50 * math.pi - math.pi - (1 + math.pi / 4)) * 2.4)
    near(curved["D2"][0], 1)
    for value, expected in zip(curved["D2"][1], (4, -2, -4, 6, -1, -1)):
        near(value, expected)
    check_linked_products(directory)
    print("Verified STEP hierarchy, topology, volumes, drilling, placement and strict linked products.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path, nargs="?", help="RookCAD executable for the export tests")
    parser.add_argument("--inspect", type=Path, metavar="FILE", help="validate an existing RookCAD STEP and print JSON")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O so topology and volume checks are active.")
    if args.inspect:
        if args.executable:
            parser.error("--inspect reads an existing STEP file and takes no executable.")
        if not args.inspect.is_file():
            parser.error(f"Cannot read {args.inspect}")
        try:
            print(json.dumps(geometry_report(args.inspect), indent=2, allow_nan=False))
        except (AssertionError, ValueError, RuntimeError) as error:
            parser.exit(1, f"Could not validate every solid in {args.inspect}. {error}\n")
    else:
        if args.executable:
            TOOL = args.executable.resolve()
        with tempfile.TemporaryDirectory(prefix="rookcad-step-") as tmp:
            run(Path(tmp))
