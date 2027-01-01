#!/usr/bin/env python3
"""Exercise SVG placement through native save, reload, KiCad exchange and fabrication."""

import argparse
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
# A bare coupon makes every plotted silk region attributable to the import.
BOARD = """(kicad_pcb (version 20260206) (generator rookcad) (general (thickness 1.6))
  (layers (0 "F.Cu" signal) (2 "B.Cu" signal) (5 "F.SilkS" user) (7 "B.SilkS" user)
          (17 "Dwgs.User" user) (25 "Edge.Cuts" user))
  (gr_rect (start 100 70) (end 130 90) (stroke (width 0.1) (type default))
           (fill no) (layer "Edge.Cuts")))
"""
BOX = ("104.25", "73.5", "16", "10")
MIRROR = ("120.25", "83.5", "-16", "-10")
LAYERS = {"front": "F.SilkS", "back": "B.SilkS", "drawing": "Dwgs.User"}


def svg(content):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'width="160" height="100" viewBox="0 0 160 100">' + content + '</svg>')


ELBOW = svg('<path d="M0 0H160V25H40V100H0Z"/>')
COMPOUND = svg('<path fill-rule="evenodd" d="M0 0H160V100H0Z M25 20H135V80H25Z M65 40H95V60H65Z"/>')
GRADIENT = svg("""
  <defs><linearGradient id="tone">
    <stop offset="0%" stop-color="black"/><stop offset="100%" stop-color="white"/>
  </linearGradient></defs>
  <style>.paint { fill: url(#tone); }</style>
  <rect class="paint" width="160" height="100"/>
""")
COLOURS = svg("""
  <rect width="40" height="100" fill="#ff0000"/>
  <rect x="40" width="40" height="100" fill="#fe0000"/>
  <rect x="80" width="80" height="100" fill="#0000ff"/>
""")
ALPHA = svg("""
  <style>.pale { opacity: 0.3; } .dense { opacity: 0.8; }</style>
  <rect width="80" height="100" class="pale"/>
  <rect x="80" width="80" height="100" class="dense"/>
""")
CUT = svg("""
  <defs>
    <rect id="stamp" width="120" height="80"/>
    <clipPath id="window"><rect width="110" height="100"/></clipPath>
    <mask id="cut" maskUnits="userSpaceOnUse" x="0" y="0" width="160" height="100">
      <rect width="160" height="100" fill="white"/>
      <rect x="50" y="30" width="30" height="40" fill="black"/>
    </mask>
  </defs>
  <g clip-path="url(#window)" mask="url(#cut)"><use xlink:href="#stamp" x="20" y="10"/></g>
""")
TEXT = svg("""
  <mask id="letters">
    <text x="15" y="80" font-size="80" font-family="sans-serif" fill="white">AB</text>
  </mask>
  <rect width="160" height="100" mask="url(#letters)"/>
""")


def regions(data):
    """Read RookCAD's single-contour dark regions in the original 160 by 100 viewport."""
    if b"%FSLAX46Y46*%" not in data or b"%MOMM*%" not in data or b"%LPC*%" in data:
        raise ValueError("Unexpected Gerber format or polarity")
    shapes = []
    for block in re.findall(rb"G36\*(.*?)G37\*", data, re.S):
        points = re.findall(rb"X(-?\d+)Y(-?\d+)D0([12])\*", block)
        if len(points) < 4 or points[0][2] != b"2" or any(p[2] != b"1" for p in points[1:]):
            raise ValueError("Expected one contour per silk region")
        polygon = [((int(x) - 104250000) / 100000, (-int(y) - 73500000) / 100000)
                   for x, y, _ in points]
        if polygon[0] != polygon[-1] or any(not (0 <= x <= 160 and 0 <= y <= 100) for x, y in polygon):
            raise ValueError("Unclosed region or silk ink outside the placement box")
        shapes.append(polygon)
    if not shapes or len(shapes) != data.count(b"G36*") or len(shapes) != data.count(b"G37*"):
        raise ValueError("Expected complete filled Gerber regions")
    return shapes


def inside(polygon, x, y):
    parity = False
    for (a, b), (c, d) in zip(polygon, polygon[1:]):
        if (b > y) != (d > y) and x < a + (c - a) * (y - b) / (d - b):
            parity = not parity
    return parity


def verify(name, shapes, ink, clear, coverage):
    for (x, y), expected in [(p, True) for p in ink] + [(p, False) for p in clear]:
        if any(inside(poly, x, y) for poly in shapes) != expected:
            raise ValueError(f"{name} expected {'ink' if expected else 'clear film'} at {x},{y}")
    # Logo faces tile the silhouette without overlap. Check total area in
    # addition to probes, which could miss gaps, duplicate tiles or stray ink.
    area = sum(abs(sum(a*d - b*c for (a, b), (c, d) in zip(p, p[1:]))) / 2 for p in shapes)
    if not coverage[0] <= area <= coverage[1]:
        raise ValueError(f"{name} ink covers {area:.1f} viewport units, expected {coverage}")


def check(app, tmp):
    def run(*args, expected=(0,)):
        result = subprocess.run([app, *args], cwd=ROOT, timeout=90, capture_output=True, text=True)
        if result.returncode not in expected:
            raise ValueError(f"{args} returned {result.returncode}\n{result.stdout}\n{result.stderr}")
        return result.stdout

    def fabricate(board):
        job = tmp / board.stem
        run("--fabricate", board, job)
        with ZipFile(job / "fabrication.zip") as archive:
            return {key[len(board.stem)+1:]: archive.read(key) for key in archive.namelist()
                    if key.endswith((".gbr", ".drl"))}

    source = tmp / "coupon.kicad_pcb"
    source.write_text(BOARD)
    native = tmp / "original.rookpcb"
    run("--save-board", source, native)
    original = native.read_bytes()
    baseline = fabricate(native)
    if "--board-logo" not in run("--help"):
        raise ValueError("Missing --board-logo help")
    artwork = tmp / "input.svg"

    def place(name, content, options=(), *, box=BOX, ink=(), clear=(), coverage=(1, 16000)):
        artwork.write_text(content)
        board = tmp / f"{name}.rookpcb"
        run("--board-logo", native, artwork, board, *box, *options)
        run("--board-check", board)
        exchange = board.with_suffix(".kicad_pcb")
        run("--save-board", board, exchange)
        side = options[0] if options else "front"
        text = exchange.read_text()
        if "(gr_poly " not in text or f'(layer "{LAYERS[side]}")' not in text:
            raise ValueError(f"{name} lost polygon geometry or its layer after exchange")
        files = fabricate(board)
        changed = {key for key, data in baseline.items() if files.get(key) != data}
        expected = set() if side == "drawing" else {f"{LAYERS[side][0]}_Silkscreen.gbr"}
        if files.keys() != baseline.keys() or changed != expected:
            raise ValueError(f"{name} changed unexpected fabrication layers {changed}")
        if expected:
            verify(name, regions(files[next(iter(expected))]), ink, clear, coverage)

    place("front", ELBOW, ink=[(12, 72), (112, 12)], clear=[(112, 72)], coverage=(6999, 7001))
    place("mirrored", ELBOW, ("back",), box=MIRROR, ink=[(144, 20), (12, 88)],
          clear=[(12, 20)], coverage=(6999, 7001))
    place("drawing", COMPOUND, ("drawing",))
    place("island", COMPOUND, ink=[(10, 52), (80, 52)], clear=[(42, 52)], coverage=(9999, 10001))
    place("gradient", GRADIENT, ("front", "dark", "25"), ink=[(20, 52)],
          clear=[(60, 52), (140, 52)], coverage=(3850, 4150))
    place("light", GRADIENT, ("back", "light", "50"), ink=[(125, 52)], clear=[(25, 52)],
          coverage=(7850, 8150))
    place("red", COLOURS, ("front", "#Ff0000", "1"), ink=[(20, 52)], clear=[(60, 52), (120, 52)],
          coverage=(3850, 4150))
    place("blue", COLOURS, ("front", "#0000FF"), ink=[(120, 52)], clear=[(20, 52), (60, 52)],
          coverage=(7850, 8150))
    place("alpha", ALPHA, ink=[(120, 52)], clear=[(40, 52)], coverage=(7850, 8150))
    place("opacity", ALPHA, ("back", "all", "20"), ink=[(40, 52), (120, 52)], coverage=(15850, 16000))
    place("clipped", CUT, ink=[(35, 52), (95, 52)], clear=[(10, 52), (65, 52), (124, 52)],
          coverage=(5850, 6150))
    place("text", TEXT, clear=[(2, 52), (80, 95)], coverage=(500, 8000))
    (tmp / "sheet.svg").write_text(svg(
        '<symbol id="panel" viewBox="0 0 160 100"><rect width="80" height="100"/></symbol>'))
    place("sprite", svg('<use href="sheet.svg#panel" width="160" height="100"/>'),
          ink=[(45, 50)], clear=[(120, 50)], coverage=(7850, 8150))
    (tmp / "art").mkdir()
    (tmp / "art" / "mark.svg").write_text(ELBOW)
    place("linked", svg('<image href="art/mark.svg" width="160" height="100"/>'),
          ink=[(12, 72), (112, 12)], clear=[(112, 72)], coverage=(6900, 7100))
    (tmp / "alias.svg").symlink_to(tmp / "sheet.svg")

    output = tmp / "bad.rookpcb"
    artwork.write_text(ELBOW)
    for args in [(), BOX[:-1], (*BOX[:2], "0", "1"), (*BOX[:3], "0"), ("nan", *BOX[1:]),
                 ("1e50", *BOX[1:]), (*BOX, "inner"), (*BOX, "back", "#123"),
                 (*BOX, "front", "#RR0000"), (*BOX, "front", "dark", "0"),
                 (*BOX, "front", "all", "100"), (*BOX, "front", "dark", "1.5")]:
        run("--board-logo", native, artwork, output, *args, expected=(2,))
        if output.exists():
            raise ValueError(f"Bad arguments {args} created a PCB")
    run("--board-logo", native, artwork, native, *BOX, expected=(2,))
    wrong = tmp / "wrong.kicad_pcb"
    link = tmp / "link.rookpcb"
    link.symlink_to(output)
    run("--board-logo", native, artwork, wrong, *BOX, expected=(2,))
    run("--board-logo", native, artwork, link, *BOX, expected=(2,))
    run("--board-logo", tmp / "missing.rookpcb", artwork, output, *BOX, expected=(2,))
    run("--board-logo", native, tmp / "missing.svg", output, *BOX, expected=(2,))
    if wrong.exists() or output.exists() or not link.is_symlink():
        raise ValueError("Invalid input or destination created a board or replaced a symlink")
    # Keep visible artwork before rejected elements to catch partial imports.
    invalid = [b"", b"not SVG", b"<svg><g>", svg("").encode(), b" " * (8388608 + 1)]
    for rejected in ["<g>", "<script/>", "<animate/>", '<use href="#missing"/>',
                     '<image href="missing.png" width="5" height="5"/>',
                     '<use href="alias.svg#panel"/>', '<use href="art/../sheet.svg#panel"/>',
                     '<image href="https://example.invalid/logo.png" width="5" height="5"/>']:
        invalid.append(svg('<rect width="160" height="100"/>' + rejected).encode())
    for data in invalid:
        artwork.write_bytes(data)
        try:
            run("--board-logo", native, artwork, output, *BOX, expected=(1, 2))
        except ValueError as exc:
            raise ValueError(f"Bad SVG accepted or crashed the application {data[-80:]!r}") from exc
        if output.exists():
            raise ValueError("Invalid SVG created a PCB")
    if native.read_bytes() != original:
        raise ValueError("SVG placement changed the source PCB")
    print("SVG placement passed vector, mirrored, drawing, CSS, tone, colour, opacity, clip, use, mask, "
          "text, linked assets, Gerber and invalid-input checks.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path, nargs="?", default=ROOT / "rookcad")
    with tempfile.TemporaryDirectory(prefix="rookcad-svg-") as work:
        check(parser.parse_args().app.resolve(), Path(work))
