#!/usr/bin/env python3
"""Exercise the installed CLI in an isolated workspace with no tools or libraries on PATH."""

import argparse
import csv
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
import zipfile
import zlib


ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sections(path):
    data = path.read_bytes()
    body, trailer = data.rsplit(b"\n", 1)
    require(zlib.crc32(body) == int(trailer), f"Invalid checksum in {path}")
    signature, lengths, raw = body.split(b"\n", 2)
    require(signature == b"ROOKPCB 1", f"Invalid version in {path}")
    a, b, c, n = map(int, lengths.split())
    require(a + b + c + n == len(raw) and n > 0, f"Bad document lengths in {path}")
    return raw[:a], raw[a:a + b], raw[a + b:a + b + c], raw[-n:]


def envelope(*parts):
    lengths = " ".join(str(len(s)) for s in parts).encode()
    body = b"ROOKPCB 1\n" + lengths + b"\n" + b"".join(parts)
    return body + b"\n" + str(zlib.crc32(body)).encode()


def check(app, tmp):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("KICAD", "ROOKCAD_"))}
    env.update(HOME=str(tmp), PATH=str(tmp / "empty"), ROOKCAD_BUILTINS_ONLY="1")

    def run(*args, expected=0):
        result = subprocess.run([app, *args], env=env, cwd=tmp, encoding="utf-8",
                                capture_output=True, timeout=120)
        require(result.returncode == expected,
                f"{args} returned {result.returncode} instead of {expected}\n{result.stdout}{result.stderr}")
        return result.stdout

    run("--symbol-pins", "RookCAD:W25Q32JVSS", "flash.csv")
    run("--build-symbol", "flash.csv", "Flash", "U", "Parts.rooksym")
    require("Parts:Flash" in run("--symbols", "Flash", "./Parts.rooksym"),
            "The native library did not reopen")
    library = (tmp / "Parts.rooksym").read_bytes()
    require(library.startswith(b"(rookcad_symbol_lib"), "Unexpected native symbol library format")
    run("--build-symbol", "flash.csv", "Flash", "U", "Parts.rooksym", expected=2)
    require((tmp / "Parts.rooksym").read_bytes() == library, "An existing library was overwritten")
    run("--place-symbol", "-", "flash.rooksch", "RookCAD:W25Q32JVSS", "50.8", "25.4")
    run("--update-symbol", "flash.rooksch", "updated.rooksch", "U1", "RookCAD:W25Q32JVSS")

    layout = ROOT / "examples/layout"
    project = ROOT / "examples/controller/f405.rookpro"
    draft, controller = tmp / "draft.rookpcb", tmp / "four layer controller.rookpcb"
    run("--create-pcb", project, draft)
    run("--save-board", draft, controller, "4", "1.6")
    settings, _, _, geometry = sections(controller)
    require(b"In2.Cu" in geometry and b"KICAD10_3DMODEL_DIR" not in geometry,
            "Controller has the wrong stack or depends on external model directories")
    classes = json.loads(settings)["net_settings"]["classes"]
    require(any(row["name"] == "Power" and row["track_width"] == 0.5 for row in classes),
            "Board lost the controller power class")
    require("35 matched footprints, 0 changes, 0 conflicts" in run("--eco", project, controller),
            "Controller comparison failed")
    require("USB_D-" in run("--cross-probe", project, controller, "U1.44"), "USB cross-probe failed")
    run("--board-check", controller, expected=1)
    run("--fabricate", controller, "incomplete", expected=1)
    require(not (tmp / "incomplete").exists(), "Fabrication published an incomplete board")

    routed = project.with_suffix(".rookpcb")
    saved = tmp / "controller roundtrip.rookpcb"
    original_board = routed.read_bytes()
    run("--board-check", routed)
    run("--save-board", routed, saved)
    require("35 matched footprints, 0 changes, 0 conflicts" in run("--eco", project, saved),
            "The routed controller no longer matches the project")
    run("--board-check", saved)
    run("--board-3d", saved, "controller.html")
    run("--fabricate", saved, "controller-output", "--preset", "assembly")
    fab = tmp / "controller-output"
    report = json.loads((fab / "drc.json").read_bytes())
    require(report["layers"] == 4 and not report["partial"] and not report["violations"]
            and not report["unconnected_items"], "Incomplete controller export")
    with (fab / "placement.csv").open(newline="") as stream:
        refs = {row["Ref"] for row in csv.DictReader(stream)}
        require(len(refs) == 35 and {"J1", "U1", "U2", "U3"} <= refs, "Incorrect controller placement list")
    require(routed.read_bytes() == original_board, "The routed example changed on disk")

    advanced = layout / "advanced.rookpcb"
    run("--board-check", advanced)
    run("--save-board", advanced, "advanced.rookpcb")
    run("--board-check", "advanced.rookpcb")
    rules, _, _, copper = sections(tmp / "advanced.rookpcb")
    for token in (b"(keepout ", b"(priority 4)", b"(thermal_gap 0.32)", b"(mode hatch)",
                  b"(padstack ", b"smd custom", b"(gr_arc ", b"(gr_circle ", b"(dimension ",
                  b'(gr_text "SIGNAL LINK"', b'RookCAD.Pour/thermal/5/22.5', b'(hatch_orientation 32.5)'):
        require(token in copper, f"Integrated board lost {token}")
    require(b'"min_hole_clearance"' in rules and b'"max_vias"' in rules,
            "Integrated board lost manufacturing or electrical constraints")
    models = json.loads(run("--board-models", "advanced.rookpcb"))["parts"]
    require(len(models) == 4 and all(len(p["models"]) == 1 and not p["models"][0]["resolved"]
                                     for p in models), "Unexpected model resolution in isolated mode")
    run("--board-step", "advanced.rookpcb", "strict.step", "--strict", expected=2)
    require(not (tmp / "strict.step").exists(), "Missing models left a partial STEP file")
    run("--board-step", "advanced.rookpcb", "advanced.step")
    step = (tmp / "advanced.step").read_bytes()
    require(step.startswith(b"ISO-10303-21;") and step.rstrip().endswith(b"END-ISO-10303-21;")
            and step.count(b"NEXT_ASSEMBLY_USAGE_OCCURRENCE(") == 5,
            "Incomplete four-component STEP assembly")
    run("--board-step", "advanced.rookpcb", "advanced.step", expected=2)
    require((tmp / "advanced.step").read_bytes() == step, "STEP export overwrote an assembly")
    run("--fabricate", "advanced.rookpcb", "advanced-output")
    advanced_out = tmp / "advanced-output"
    require(b"G02*" in (advanced_out / "advanced-Edge_Cuts.gbr").read_bytes(),
            "Integrated profile lost its Gerber arcs")
    report = json.loads((advanced_out / "drc.json").read_bytes())
    require(report["layers"] == 4 and not report["partial"] and not report["violations"]
            and not report["unconnected_items"], "Incomplete integrated board export")

    source = layout / "four-layer.rookpcb"
    original = source.read_bytes()
    project_data, custom, params, geom = sections(source)
    run("--board-check", source)
    run("--board-3d", source, "view.html")
    require('id="triangles"' in (tmp / "view.html").read_text(), "Missing assembly mesh")
    run("--fabricate", source, "panel", "--preset", "assembly", "--panel", "2", "2", "2")
    out = tmp / "panel"
    with zipfile.ZipFile(out / "fabrication.zip") as archive:
        require(archive.testzip() is None, "Corrupt fabrication ZIP")
        names = archive.namelist()
        require(any("Blind-L1-L2" in name for name in names) and
                any("Buried-L2-L3" in name for name in names), "Missing span drills")
        for name in names:
            require(Path(name).name == name and archive.read(name) == (out / name).read_bytes(),
                    f"Unexpected or mismatched fabrication entry {name}")
    with (out / "placement.csv").open(newline="") as stream:
        require(len(list(csv.DictReader(stream))) == 16, "Incorrect panel placements")
    for name in ("assembly.svg", "preview.html", "drc.json"):
        require((out / name).stat().st_size > 0, f"Missing {name}")

    foreign = tmp / "copy.kicad_pcb"
    back = tmp / "return.rookpcb"
    run("--save-board", source, foreign)
    run("--save-board", foreign, back)
    run("--board-check", back)
    roundtrip = sections(back)[3]
    for token in (b"In1.Cu", b"In2.Cu", b"(via blind", b"(via buried"):
        require(token in roundtrip, f"Round trip lost {token}")
    prior = back.read_bytes()
    run("--save-board", draft, back, expected=2)
    require(prior == back.read_bytes() and source.read_bytes() == original, "Existing file changed")

    rng = random.Random(20261227)
    bad = [b"", b"ROOKPCB 1\n4294967295 0 0 0\n0", original[:-1], original + b"!",
           envelope(b"{", custom, params, geom), envelope(project_data, custom, b"wrong", geom),
           envelope(project_data, custom, params, b"(" * 4096)]
    for _ in range(32):
        item = bytearray(original)
        item[rng.randrange(len(item))] ^= 1 << rng.randrange(8)
        bad.append(item)
    for data in bad:
        (tmp / "broken.rookpcb").write_bytes(data)
        run("--board-check", "broken.rookpcb", expected=2)
    print(f"Verified native symbols, draft and routed controllers, advanced PCB geometry, four-layer interchange, STEP, fabrication and {len(bad)} invalid documents.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path, nargs="?", default=ROOT / "rookcad")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="rookcad standalone ") as name:
        check(args.app.resolve(), Path(name))
