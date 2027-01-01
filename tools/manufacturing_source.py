"""Cross-check physical production geometry against the exported board."""

from dataclasses import dataclass
import hashlib
import math
import zlib

import sexpdata
import shapely as geo
from shapely.affinity import translate


@dataclass(frozen=True)
class Drill:
    path: geo.Geometry
    width: float
    lo: int
    hi: int
    plated: bool


def require(condition, message):
    if not condition:
        raise ValueError(message)


def children(node, name):
    return (v for v in node[1:] if isinstance(v, list) and v and str(v[0]) == name)


def field(node, name):
    return next(children(node, name), [])[1:]


def position(node):
    x, y, *rotation = field(node, "at")
    return float(x), -float(y), float(rotation[0]) if rotation else 0.0


def rotate(x, y, angle):
    angle = math.radians(angle)
    return x * math.cos(angle) - y * math.sin(angle), x * math.sin(angle) + y * math.cos(angle)


def read_board(data):
    if data.startswith(b"ROOKPCB "):
        body, crc = data.rsplit(b"\n", 1)
        signature, lengths, raw = body.split(b"\n", 2)
        require(signature == b"ROOKPCB 1" and zlib.crc32(body) == int(crc), "Invalid native board checksum")
        a, b, c, n = map(int, lengths.split())
        require(min(a, b, c) >= 0 and n > 0 and a + b + c + n == len(raw), "Invalid board sections")
        data = raw[-n:]
    root = sexpdata.loads(data.decode("utf-8"), nil=None, true=None)
    require(str(root[0]) == "kicad_pcb", "Unrecognized board geometry")
    return root


def profile_paths(root):
    """Reconstruct Edge.Cuts independently from the plot's interpolation commands."""
    def xy(values):
        return float(values[0]), -float(values[1])

    for node in root[1:]:
        if not isinstance(node, list) or field(node, "layer") != ["Edge.Cuts"]:
            continue
        kind = str(node[0])
        if kind == "gr_poly":
            yield geo.LinearRing([xy(p[1:]) for p in field(node, "pts")])
            continue
        start = xy(field(node, "center" if kind == "gr_circle" else "start"))
        end = xy(field(node, "end"))
        if kind == "gr_line":
            yield geo.LineString([start, end])
        elif kind == "gr_rect":
            yield geo.box(*start, *end).boundary
        elif kind == "gr_circle":
            r = math.dist(start, end)
            yield geo.Point(start).buffer(r, quad_segs=max(16, math.ceil(60 * math.sqrt(r)))).boundary
        elif kind == "gr_arc":
            mid = xy(field(node, "mid"))
            # Intersect the two perpendicular bisectors in local coordinates.
            ax, ay = mid[0] - start[0], mid[1] - start[1]
            bx, by = end[0] - start[0], end[1] - start[1]
            det = 2 * (ax * by - ay * bx)
            a, b = ax * ax + ay * ay, bx * bx + by * by
            x = start[0] + (a * by - b * ay) / det
            y = start[1] + (b * ax - a * bx) / det
            r = math.dist(start, (x, y))
            phase = math.atan2(start[1] - y, start[0] - x)
            direction = 1 if det > 0 else -1
            sweep = direction * (((math.atan2(end[1] - y, end[0] - x) - phase) * direction) % math.tau)
            n = max(4, math.ceil(abs(sweep) * math.sqrt(r) * 40))
            angles = (phase + sweep * i / n for i in range(1, n))
            yield geo.LineString([start, *((x + r * math.cos(t), y + r * math.sin(t)) for t in angles), end])
        else:
            raise ValueError(f"Unknown source profile object {kind}")


class Connections:
    """Each contiguous copper island is a node. Plating joins touched layers."""

    def __init__(self, copper, holes):
        self.index = {i: geo.STRtree(geo.get_parts(metal)) for i, metal in copper.items()}
        self.parent = {}
        for hole in holes:
            if hole.plated:
                nodes = [self.node(i, hole.path.centroid) for i in range(hole.lo, hole.hi + 1)]
                for node in nodes[1:]:
                    if node is not None and nodes[0] is not None:
                        self.parent[self.root(node)] = self.root(nodes[0])

    def node(self, layer, point):
        ids = self.index[layer].query(point, predicate="intersects")
        if len(ids) == 1:
            return self.root((layer, int(ids[0])))
        return None

    def root(self, node):
        while node in self.parent and self.parent[node] != node:
            parent = self.parent[node]
            self.parent[node] = self.parent.get(parent, parent)
            node = self.parent[node]
        return node


def check_drills(check, expected, actual):
    tree = geo.STRtree([hole.path for hole in actual])
    unmatched = set(range(len(actual)))
    for hole in expected:
        for i in tree.query(hole.path, predicate="dwithin", distance=0.000003):
            hit = actual[i]
            if i in unmatched and (hole.lo, hole.hi, hole.plated) == (hit.lo, hit.hi, hit.plated) and (
                    abs(hit.width - hole.width) < 0.000002 and hit.path.hausdorff_distance(hole.path) < 0.000003):
                unmatched.remove(i)
                break
        else:
            check.add("source_drill", f"L{hole.lo}-L{hole.hi}", hole.path.centroid,
                      f"Missing or changed {hole.width:g} mm {'plated' if hole.plated else 'unplated'} hole")
    for i in sorted(unmatched):
        hit = actual[i]
        check.add("extra_drill", f"L{hit.lo}-L{hit.hi}", hit.path.centroid, "Unexpected drill or slot")


def check_placement(check, parts, fp, ref, origin, rotation):
    row = parts.pop(ref, None)
    if row is None:
        check.add("placement_missing", ref, origin, "Missing populated component")
        return
    x, y, angle, side, package, value = row
    expected_side = "top" if field(fp, "layer")[0] == "F.Cu" else "bottom"
    nominal = str(fp[1]).split(":")[-1]
    expected_value = next((str(p[2]) for p in children(fp, "property") if p[1].lower() == "value"), "")
    if (origin.distance(geo.Point(x, y)) > 0.000003 or abs(math.remainder(angle - rotation, 360)) > 0.000002
            or side != expected_side or nominal != package or value != expected_value):
        check.add("placement_changed", ref, origin, "Position, angle, side, package or value differs from board")


def compare_source(check, source, boards, copper, layers, drills, parts, spec):
    data = source.read_bytes()
    root = read_board(data)
    outline = geo.MultiLineString(list(profile_paths(root)))
    require(not outline.is_empty, "Missing source profile")
    count = len(copper)
    ids = {"F.Cu": 1, "B.Cu": count} | {f"In{i}.Cu": i + 1 for i in range(1, count - 1)}
    names = {str(v[1]) for v in field(root, "layers") if isinstance(v, list) and str(v[1]).endswith(".Cu")}
    require(not names or names == ids.keys(), "Source layer count differs from plotted stack")
    thickness = field(next(children(root, "general"), []), "thickness")
    require(not thickness or abs(float(thickness[0]) - spec["BoardThickness"]) < 0.000002,
            "Source thickness differs from plotted stack")
    nets = {n[1]: str(n[2]) for n in children(root, "net") if len(n) > 2}
    graph = Connections(copper, drills)
    physical, logical, expected, remaining = {}, {}, [], dict(parts)
    pad_count = 0

    def contact(item, point, layer, copy, name):
        node = graph.node(layer, point)
        if node is None:
            check.add("pad_registration", f"L{layer}", point, f"Missing copper beneath {name}")
            return
        net = field(item, "net")
        if not net or net[0] == 0 or net[0] == "":
            return
        key = (copy, nets.get(net[0], str(net[0])))
        if physical.setdefault(node, key) != key:
            check.add("short", f"L{layer}", point, f"{name} on {key[1]} joins {physical[node][1]}")
        if logical.setdefault(key, node) != node:
            check.add("open", f"L{layer}", point, f"{name} is disconnected on {key[1]}")

    # RookCAD panelizes row-major in board coordinates. Gerber Y is positive up.
    ordered = sorted(boards, key=lambda p: (-round(p.bounds[3], 5), p.bounds[0]))
    x0, _, _, y0 = ordered[0].bounds
    for copy, board in enumerate(ordered, 1):
        dx, dy = board.bounds[0] - x0, board.bounds[3] - y0
        deviation = geo.hausdorff_distance(translate(board.boundary, -dx, -dy), outline)
        if not math.isfinite(deviation) or deviation > 0.0005:
            check.add("source_profile", "Edge.Cuts", board.representative_point(),
                      f"Board {copy} profile differs from source by {deviation:.6f} mm")
        for fp in children(root, "footprint"):
            ref = next((str(p[2]) for p in children(fp, "property") if p[1].lower() == "reference"), "")
            ref = ref if len(boards) == 1 else f"{ref}_{copy}"
            x, y, angle = position(fp)
            attrs = set(map(str, field(fp, "attr")))
            origin = geo.Point(x + dx, y + dy)
            if not attrs.intersection({"dnp", "exclude_from_pos_files"}):
                check_placement(check, remaining, fp, ref, origin, angle)
            for pad in children(fp, "pad"):
                a, b, rotation = position(pad)
                u, v = rotate(a, b, angle)
                point = geo.Point(origin.x + u, origin.y + v)
                desc = f"{ref}.{pad[1]}"
                flags = field(pad, "layers")
                unplated = str(pad[2]) == "np_thru_hole"
                hole = field(pad, "drill")
                if hole:
                    if str(hole[0]) == "oval":
                        w, h = map(float, hole[1:3])
                    else:
                        w = h = float(hole[0])
                    sx, sy = rotate(max(0, w - h) / 2, max(0, h - w) / 2, rotation)
                    path = point if w == h else geo.LineString([(point.x - sx, point.y - sy),
                                                               (point.x + sx, point.y + sy)])
                    expected.append(Drill(path, min(w, h), 1, count, not unplated))
                if not unplated:
                    pad_count += 1
                    contact(pad, point, count if "B.Cu" in flags else 1, copy, desc)
                for side in ("F", "B"):
                    for kind in ("Mask", "Paste"):
                        if f"{side}.{kind}" in flags or f"*.{kind}" in flags:
                            key = f"{side}_{kind}"
                            if not layers[key][0].covers(point):
                                check.add("opening_registration", key, point, f"Missing opening at {desc}")
                            if "dnp" in attrs and kind == "Paste":
                                check.add("dnp_paste", key, point, f"Confirm stencil at {desc}", "review")
        for via in children(root, "via"):
            x, y, _ = position(via)
            point = geo.Point(x + dx, y + dy)
            lo, hi = sorted(ids[n] for n in field(via, "layers"))
            expected.append(Drill(point, float(field(via, "drill")[0]), lo, hi, True))
            contact(via, point, lo, copy, "Via")
    for ref, row in remaining.items():
        check.add("placement_extra", ref, geo.Point(row[:2]), "Unexpected populated component")
    check_drills(check, expected, drills)
    return dict(sha256=hashlib.sha256(data).hexdigest(), copper_pads=pad_count,
                named_nets=len(logical), expected_drills=len(expected))
