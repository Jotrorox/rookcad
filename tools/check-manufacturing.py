#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["gerbonara==1.6.3", "shapely==2.2.0", "sexpdata==1.0.2"]
# ///
"""Inspect actual RookCAD Gerber and Excellon output independently of the editor."""

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
import warnings
import zipfile

from gerbonara import ExcellonFile, GerberFile, graphic_primitives as gp
from gerbonara.utils import MM
import shapely as geo
from shapely.ops import nearest_points

from manufacturing_source import compare_source, Drill, require


# Geometry in millimetres. This is a sample process, not a supplier specification.
DEFAULT = dict(copper_gap=0.10, copper_to_edge=0.15, drill_to_edge=0.20, drill_width=0.20,
               drill_gap=0.20, annular_ring=0.10, npth_to_copper=0.15, mask_web=0.075,
               silk_to_mask=0.10, silk_to_edge=0.10, paste_to_edge=0.10,
               paste_overhang=0.025, silk_width=0.10, max_through_aspect=10.0)
CHORD = 0.00005
EPS = 0.0002


def positive(value):
    return type(value) in (float, int) and math.isfinite(value) and value > 0


def load_profile(path):
    if not path:
        return DEFAULT.copy()
    settings = json.loads(path.read_text())
    require(isinstance(settings, dict), "Process profile must be a JSON object")
    for key, value in settings.items():
        require(key in DEFAULT and positive(value), f"Unknown or invalid process limit {key}")
    return DEFAULT | settings


def read_package(path):
    archive = path / "fabrication.zip" if path.is_dir() else path
    with zipfile.ZipFile(archive) as z:
        files = {}
        require(len(z.infolist()) <= 550 and sum(v.file_size for v in z.infolist()) <= 512 << 20,
                "Package exceeds the CAM check's size limit")
        for info in z.infolist():
            name = info.filename
            require(name and "/" not in name and "\\" not in name and ":" not in name
                    and name not in (".", "..") and name.casefold() not in {f.casefold() for f in files},
                    f"Unexpected or duplicate entry {name}")
            require(name == "placement.csv" or name.endswith((".gbr", ".gbrjob", ".drl")),
                    f"Unexpected production file {name}")
            files[name] = z.read(info)
            if path.is_dir():
                loose = path / name
                require(not loose.is_symlink() and loose.is_file() and loose.stat().st_size == info.file_size
                        and loose.read_bytes() == files[name], f"ZIP and loose file differ for {name}")
    if path.is_dir():
        for loose in path.iterdir():
            if loose.suffix.lower() in (".gbr", ".gbrjob", ".drl", ".csv"):
                require(loose.name in files, f"Extra loose file {loose.name}")
    return files


def manifest(files):
    jobs = [n for n in files if n.endswith("-job.gbrjob")]
    require(len(jobs) == 1 and "placement.csv" in files, "Expected one job and one placement file")
    job = json.loads(files[jobs[0]])
    info = job["GeneralSpecs"]
    stem = info["ProjectId"]["Name"]
    layers = info["LayerNumber"]
    require(jobs[0] == stem + "-job.gbrjob" and type(layers) is int and 2 <= layers <= 32
            and layers % 2 == 0, "Invalid project name or stack in job")
    require(all(positive(v) for v in (info["BoardThickness"], info["Size"]["X"], info["Size"]["Y"])),
            "Invalid thickness or size in job")
    roles = {"Edge_Cuts": ("Profile", "Profile,NP")}
    for i in range(1, layers + 1):
        layer, side = ("F", "Top") if i == 1 else ("B", "Bot") if i == layers else (f"In{i-1}", "Inr")
        roles[layer + "_Cu"] = (f"Copper,L{i},{side}",) * 2
    for layer, side in (("F", "Top"), ("B", "Bot")):
        roles[layer + "_Mask"] = (f"SolderMask,{side}", f"Soldermask,{side}")
        roles[layer + "_Paste"] = (f"SolderPaste,{side}", f"Paste,{side}")
        roles[layer + "_Silkscreen"] = (f"Legend,{side}",) * 2
    attributes = {a["Path"]: a for a in job["FilesAttributes"]}
    expected = {stem + "-" + key + ".gbr" for key in roles}
    require(len(attributes) == len(job["FilesAttributes"]) and
            expected == set(attributes) == {n for n in files if n.endswith(".gbr")},
            "Job and required Gerber set do not agree")
    plots = {}
    for key, (role, function) in roles.items():
        name = f"{stem}-{key}.gbr"
        attr = attributes[name]
        polarity = "Negative" if key.endswith("_Mask") else "Positive"
        require(attr["FileFunction"] == role and attr["FilePolarity"] == polarity,
                f"Job layer function or polarity mismatch for {name}")
        raw = files[name].decode("ascii")
        require(raw.rstrip().endswith("M02*") and "%MOMM*%" in raw and "%FSLAX46Y46*%" in raw,
                f"Invalid or truncated Gerber {name}")
        g = GerberFile.from_string(raw, filename=name)
        attrs = g.file_attrs
        require(attrs[".FileFunction"] == tuple(function.split(",")) and
                attrs[".FilePolarity"] == (polarity,) and attrs[".SameCoordinates"] == ("Original",),
                f"Gerber function, registration or polarity mismatch for {name}")
        plots[key] = g
    return info, plots


def arc_points(arc):
    a = (arc.x1, arc.y1)
    b = (arc.x2, arc.y2)
    c = (arc.cx, arc.cy)
    radius = math.dist(a, c)
    require(radius > 0 and abs(math.dist(b, c) - radius) < 0.000005, "Invalid circular interpolation")
    start = math.atan2(a[1] - c[1], a[0] - c[0])
    stop = math.atan2(b[1] - c[1], b[0] - c[0])
    direction = -1 if arc.clockwise else 1
    sweep = direction * (((stop - start) * direction) % math.tau or math.tau)
    n = max(4, math.ceil(abs(sweep) / (2 * math.acos(max(0.0, 1 - CHORD / radius)))))
    angles = (start + sweep * i / n for i in range(1, n))
    return [a, *((c[0] + radius * math.cos(t), c[1] + radius * math.sin(t)) for t in angles), b]


def primitives(plot):
    for obj in plot.objects:
        for p in obj.to_primitives(unit=MM):
            require(p.polarity_dark, "Unsupported clear-polarity operation")
            yield p


def centerline(p):
    require(isinstance(p, (gp.Line, gp.Arc)), "Expected a line or an arc")
    pts = arc_points(p) if isinstance(p, gp.Arc) else [(p.x1, p.y1), (p.x2, p.y2)]
    return geo.LineString(pts)


def substrate(plot, size):
    paths = [centerline(p) for p in primitives(plot)]
    require(paths, "Empty board profile")
    contours = geo.line_merge(geo.MultiLineString(paths))
    require(contours.is_simple and all(p.is_ring for p in geo.get_parts(contours)),
            "Open, branched or intersecting board profile")
    board = geo.build_area(contours)
    require(board.is_valid and not board.is_empty, "Invalid board profile")
    x, y, u, v = board.bounds
    require(abs(u - x - size["X"]) < 0.003 and abs(v - y - size["Y"]) < 0.003,
            "Measured board profile size differs from job")
    return board


def artwork(plot):
    shapes, strokes = [], []
    for p in primitives(plot):
        if isinstance(p, gp.ArcPoly):
            require(not any(p.arc_centers) and p.outline[0] == p.outline[-1],
                    "Unsupported or unclosed Gerber region")
            shape = geo.Polygon(p.outline)
        elif isinstance(p, gp.Circle):
            shape = round_buffer(geo.Point(p.x, p.y), p.r)
        else:
            shape = round_buffer(centerline(p), p.width / 2)
            strokes.append((p.width, shape))
        require(shape.is_valid and shape.area > 0, "Invalid Gerber feature")
        shapes.append(shape)
    # Copper, openings in negative mask plots, paste and ink are each unions
    # of dark primitives. A tiny precision grid removes polygon seam noise.
    return geo.union_all(shapes, grid_size=1e-7), strokes


def round_buffer(path, r):
    require(positive(r), "Zero or invalid aperture")
    segments = max(8, math.ceil(math.pi / (4 * math.acos(max(0.0, 1 - CHORD / r)))))
    return path.buffer(r, quad_segs=segments)


def read_drills(files, stem, layers):
    spans, drills = {}, []
    for name in sorted(files):
        if not name.endswith(".drl"):
            continue
        data = files[name].decode("ascii")
        m = re.findall(r"^; #@! TF.FileFunction,(\w+),(\d+),(\d+),(\w+)$", data, re.M)
        require(len(m) == 1 and data.startswith("M48\n") and "\nMETRIC\nICI,OFF\n" in data
                and data.rstrip().endswith("M30"), f"Invalid metric Excellon header or trailer in {name}")
        plating, first, last, kind = m[0]
        lo, hi = int(first), int(last)
        plated = plating == "Plated"
        through = (lo, hi) == (1, layers)
        process = ("PTH" if plated else "NPTH") if through else (
            "Blind" if lo == 1 or hi == layers else "Buried")
        label = kind if through else f"{kind}-L{lo}-L{hi}"
        require(1 <= lo < hi <= layers and (plated or (plating == "NonPlated" and through))
                and process == kind and name == f"{stem}-{label}.drl", f"Drill span or plating mismatch for {name}")
        hits = ExcellonFile.from_string(data, filename=name, plated=plated).objects
        require(len(hits) == len(re.findall(r"^X", data, re.M)), f"Unparsed drill hits in {name}")
        spans[label] = len(hits)
        for obj in hits:
            p, = obj.to_primitives(unit=MM)
            if isinstance(p, gp.Circle):
                path, width = geo.Point(p.x, p.y), 2 * p.r
            else:
                require(isinstance(p, gp.Line), f"Unsupported drill path in {name}")
                path, width = centerline(p), p.width
            drills.append(Drill(path, width, lo, hi, plated))
    require({"PTH", "NPTH"} <= spans.keys(), "Missing plated or non-plated drill file")
    return spans, drills


def placements(data):
    reader = csv.reader(io.StringIO(data.decode("utf-8")), strict=True)
    require(next(reader, []) == ["Ref", "Val", "Package", "PosX", "PosY", "Rot", "Side"],
            "Unexpected placement file header")
    parts = {}
    for ref, value, package, x, y, angle, side in reader:
        coords = tuple(map(float, (x, y, angle)))
        require(ref and ref not in parts and side in ("top", "bottom") and all(map(math.isfinite, coords)),
                f"Invalid or duplicate placement {ref}")
        parts[ref] = (*coords, side, package, value)
    return parts


class Inspection:
    def __init__(self, process):
        self.rules = process
        self.findings = []
        self.totals = {}

    def add(self, code, layer, point, detail, severity="error"):
        key = (severity, code)
        self.totals[key] = self.totals.get(key, 0) + 1
        if self.totals[key] <= 25:
            self.findings.append(dict(severity=severity, check=code, layer=layer,
                                      xy_mm=[round(point.x, 6), round(point.y, 6)], detail=detail))

    def gap(self, code, layer, a, b):
        if a.is_empty or b.is_empty:
            return
        gap = a.distance(b)
        if gap + EPS < self.rules[code] or a.intersects(b):
            self.add(code, layer, nearest_points(a, b)[0],
                     f"{gap:.5f} mm separation, minimum {self.rules[code]:g} mm")

    def edge(self, code, layer, shape, board):
        if shape.is_empty:
            return
        if not board.covers(shape):
            self.add(code, layer, shape.difference(board).representative_point(), "Outside the routed substrate")
        else:
            self.gap(code, layer, shape, board.boundary)

    def spaces(self, code, layer, shape):
        islands = geo.get_parts(shape)
        index = geo.STRtree(islands)
        for i, island in enumerate(islands):
            for j in index.query(island, predicate="dwithin", distance=self.rules[code]):
                if i < j:
                    self.gap(code, layer, island, islands[j])

    def check_drills(self, board, thickness, drills, copper):
        holes = [round_buffer(d.path, d.width / 2) for d in drills]
        index = geo.STRtree(holes)
        for i, d in enumerate(drills):
            label = f"L{d.lo}-L{d.hi}"
            hole = holes[i]
            self.edge("drill_to_edge", label, hole, board)
            if d.width < self.rules["drill_width"]:
                self.add("drill_width", label, d.path.centroid, f"Tool diameter {d.width:g} mm")
            if d.plated and d.lo == 1 and d.hi == len(copper):
                aspect = thickness / d.width
                if aspect > self.rules["max_through_aspect"]:
                    self.add("max_through_aspect", label, d.path.centroid, f"Aspect ratio {aspect:.3f}")
            for j in index.query(hole, predicate="dwithin", distance=self.rules["drill_gap"]):
                other = drills[j]
                if j > i and d.lo <= other.hi and other.lo <= d.hi:
                    self.gap("drill_gap", label, hole, holes[j])
            for layer in range(d.lo, d.hi + 1):
                metal = copper[layer]
                if d.plated:
                    ring = hole.distance(metal.boundary) if metal.covers(hole) else 0
                    if ring + EPS < self.rules["annular_ring"] or ring == 0:
                        self.add("annular_ring", f"L{layer}", d.path.centroid,
                                 f"{ring:.5f} mm copper remaining around {d.width:g} mm drill")
                else:
                    self.gap("npth_to_copper", f"L{layer}", hole, metal)
        return holes

    def inspect(self, path, source):
        files = read_package(path)
        spec, plots = manifest(files)
        layer_count = spec["LayerNumber"]
        board = substrate(plots.pop("Edge_Cuts"), spec["Size"])
        boards = list(geo.get_parts(board))
        if path.is_dir():
            native = json.loads((path / "drc.json").read_bytes())
            require(native["partial"] is False and native["violations"] == [] and native["unconnected_items"] == []
                    and native["boards"] == len(boards) and native["layers"] == layer_count,
                    "Native DRC status or panel count does not match the production plots")
        spans, drills = read_drills(files, spec["ProjectId"]["Name"], layer_count)
        parts = placements(files["placement.csv"])
        for ref, row in parts.items():
            anchor = geo.Point(row[:2])
            if not board.covers(anchor):
                self.add("placement_outside", ref, anchor, "Check placement origin", "review")
        layers = {name: artwork(plot) for name, plot in plots.items()}
        copper = {1: layers["F_Cu"][0], layer_count: layers["B_Cu"][0]}
        for i in range(2, layer_count):
            copper[i] = layers[f"In{i-1}_Cu"][0]
        for number, metal in copper.items():
            self.edge("copper_to_edge", f"L{number}", metal, board)
            self.spaces("copper_gap", f"L{number}", metal)
        holes = self.check_drills(board, spec["BoardThickness"], drills, copper)
        for side, number in (("F", 1), ("B", layer_count)):
            mask, _ = layers[side + "_Mask"]
            paste, _ = layers[side + "_Paste"]
            silk, strokes = layers[side + "_Silkscreen"]
            self.spaces("mask_web", side, mask)
            self.gap("silk_to_mask", side, silk, mask)
            self.edge("silk_to_edge", side, silk, board)
            self.edge("paste_to_edge", side, paste, board)
            for width, shape in strokes:
                if width < self.rules["silk_width"]:
                    self.add("silk_width", side, shape.representative_point(), f"{width:g} mm ink stroke")
            if not mask.is_empty and not board.covers(mask):
                self.add("mask_outside", side, mask.difference(board).representative_point(), "Opening crosses profile")
            for i, drill in enumerate(drills):
                if number < drill.lo or number > drill.hi:
                    continue
                if holes[i].intersects(paste):
                    self.add("paste_over_drill", side, drill.path.centroid, "Verify filled/capped via or stencil")
                if holes[i].intersects(silk):
                    self.add("silk_over_drill", side, drill.path.centroid, "Ink intersects a drill or slot", "review")
            for material, geometry in (("mask", mask), ("copper", copper[number])):
                excess = paste.difference(geometry.buffer(self.rules["paste_overhang"] + EPS))
                if not excess.is_empty:
                    self.add("paste_registration", side, excess.representative_point(),
                             f"Stencil aperture extends beyond {material}")
        stats = dict(boards=len(boards), internal_cuts=sum(len(p.interiors) for p in boards),
                     area_mm2=round(board.area, 6), layers=layer_count, thickness_mm=spec["BoardThickness"],
                     placements=len(parts), drills=spans, slots=sum(d.path.geom_type == "LineString" for d in drills))
        if source:
            stats["source_comparison"] = compare_source(self, source, boards, copper, layers, drills, parts, spec)
        totals = {f"{kind}.{key}": n for (kind, key), n in sorted(self.totals.items())}
        result = "fail" if any(kind == "error" for kind, _ in self.totals) else "review" if totals else "pass"
        return dict(status=result, process=self.rules, measured=stats, findings=self.findings,
                    counts=totals, sample_limit_per_check=25,
                    sha256={k: hashlib.sha256(v).hexdigest() for k, v in sorted(files.items())})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="RookCAD fabrication folder or fabrication.zip")
    parser.add_argument("--source", type=Path, help="compare pad connectivity, holes and placements with this board")
    parser.add_argument("--profile", type=Path, help="JSON overrides for process limits in millimetres")
    parser.add_argument("--report", type=Path, help="new JSON report file")
    args = parser.parse_args()
    try:
        inspection = Inspection(load_profile(args.profile))
        with warnings.catch_warnings():
            warnings.simplefilter("error", SyntaxWarning)
            report = inspection.inspect(args.package, args.source)
    except Exception as error:
        # External CAM parsers can raise a range of syntax and topology errors.
        # An incomplete inspection never produces a positive result.
        report = dict(status="incomplete", error=f"{type(error).__name__}: {error}")
    summary = json.dumps(report, indent=2, allow_nan=False)
    if args.report:
        try:
            with args.report.open("x", encoding="utf-8") as f:
                print(summary, file=f)
        except OSError as error:
            print(f"Cannot create report: {error}", file=sys.stderr)
            return 2
        print("Independent CAM check", report["status"], report.get("error", report.get("counts")), args.report)
    else:
        print(summary)
    return {"pass": 0, "fail": 1, "review": 1, "incomplete": 2}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
