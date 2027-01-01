# PCB fabrication files

Open a saved `.rookpcb` or `.kicad_pcb` in the [PCB editor](pcb.md).
Choose **Fabricate** or press **E** and name a new folder. If the board
has edits, save a copy when prompted. The background export reads that
saved revision. Later edits belong to the next export.

RookCAD checks and plots the board locally with its built-in exporter.
It requires no external CAD application, footprint library, font pack,
network connection or ZIP program.

## Presets and panels

The **Manufacture** menu offers the standard export, two additional
checks and a 2 × 2 panel with 2 mm gaps. The command line also accepts
custom panel dimensions and a preset in the same invocation.

```sh
./rookcad --fabricate examples/layout/four-layer.rookpcb four-layer-fab
./rookcad --fabricate examples/layout/signal-link-routed.rookpcb panel --preset prototype --panel 2 3 2.5
./rookcad --fabricate my-board.rookpcb assembly-check --preset assembly
```

| Preset | Checks |
| --- | --- |
| `standard` | Native board rules, net connectivity, supported geometry and production file checks |
| `prototype` | Standard checks plus at least 0.15 mm board clearance, 0.20 mm edge clearance, 0.15 mm track width and 0.30 mm drill diameter |
| `assembly` | Standard checks plus assigned references, package names, values and pads on populated placements |

All presets produce the same file types. Presets leave the board's rules
and geometry unchanged. Confirm limits with the chosen manufacturer.

`--panel COLS ROWS GAP_MM` repeats the entire design from left to right,
then top to bottom. Each axis accepts 1–16 copies, with 100 boards maximum
and a 1–50 mm gap between profile bounding boxes. Placements and the
assembly drawing use suffixes such as `J1_1` and `J1_2`. Each copy has a
separate routed outline. Agree on rails, tabs, scoring, fiducials and
other tooling with the fabricator before submitting a panel. RookCAD
does not generate those features.

## Files and review

The folder contains the following production files both loose and in
**fabrication.zip**.

| File | Contents |
| --- | --- |
| `*.gbr` | Metric Gerbers with X2 file attributes for each copper layer, front and back solder mask, paste and silkscreen, and one profile file |
| `*-job.gbrjob` | Layer manifest, overall profile dimensions, layer count and board thickness |
| `*-PTH.drl`, `*-NPTH.drl` | Separate plated and non-plated metric Excellon drill files, including G85 slots |
| `*-Blind-L1-L2.drl`, `*-Buried-L2-L3.drl` and similar | One additional plated drill file per blind or buried layer pair in use. Layer 1 is the front. |
| `placement.csv` | Reference, value, package, X, Y, rotation and side. DNP and placement-excluded parts are omitted. |

The plots, drills and placements share the board's absolute origin in
millimetres, with positive Y upwards. Placement coordinates use footprint
anchors and the board's rotation in degrees. Bottom placements retain
their X coordinates. Check pin 1, zero-angle conventions and bottom-side
orientation with your assembler.

Three review files stay outside the ZIP.

- On macOS, the desktop opens **Fabrication Review** after export for
  previews up to 32 MiB. Close the review with **Cmd+W** to return to the
  editor. The saved **preview.html** works offline on all platforms and
  replays the same Gerber and drill commands. Select **Front**, **Back** or **All**, or toggle individual
  layers. Drag to pan, scroll to zoom and choose **Fit** to reset. All
  layers are viewed from above. Mask highlights indicate openings.
- Open **assembly.svg** to locate parts from above and below. Rectangles
  show footprint bounds. A dot marks pad 1 or A1. Dashed outlines indicate
  DNP parts. Hover a part to see its value and package.
- Read **drc.json** for the selected preset, panel dimensions, board rule
  limits and review reminders. Export stops on a native rule violation,
  an unrouted connection, incomplete checks or unsupported production
  geometry. Inspect the board in the editor for error locations.

Run the [independent CAM check](manufacturing-validation.md) on the folder
before handoff. It reads the plotted layers and actual drill files and can
compare the resulting copper connectivity with the saved board.

## Supported manufacturing geometry

- One closed [board profile](pcb-profiles.md) with straight edges, arcs,
  circles, internal cutouts and milled slots. Gerber plots retain arcs
  and circles with multi-quadrant interpolation.
- 2–32 copper layers in even counts, straight tracks and [copper zones](pcb-zones.md)
  with thermal reliefs, solid or hatched fill, priorities and cutouts.
  The plotted pours respect [keepouts](pcb-keepouts.md) and use the same
  copper strokes as the connectivity check.
- Circular, oval, rectangular and rounded rectangular pads, [custom
  polygons and layer-specific pad stacks](pad-stacks.md), centred
  plated and non-plated drills and slots, and tented vias. Blind and
  buried drill pairs require fabricator approval of the stack and
  lamination sequence. Each drill file supports up to 99 tool sizes.
- Independent mask and paste openings with supported pad margins.
  [Board graphics](pcb-graphics.md) on either silkscreen include lines,
  rectangles, circles, arcs, polygons, logos and labels in a built-in
  uppercase stroke alphabet. Dimensions stay on the drawing layer.
  Review the plotted lettering and artwork against the mask openings.
- Curved tracks, custom via stacks, offset drills,
  exposed vias, unsupported pours, complex rule areas and graphical copper require
  changes before export. An empty mask, paste, silk or drill layer can
  be intentional.

The exporter checks the layer manifest against the files, verifies a drawn
profile, drill headers and placement records, and writes the ZIP last.
It refuses existing destinations. The command returns 0 on success,
1 on export failure and 2 for invalid arguments.

Before ordering, independently review registration, copper and hole
geometry, annular rings, mask webs, silk clearance, stencil openings,
paste on DNP pads and assembly orientation. Native electrical checks
cannot certify a manufacturer's process or verify that the net assignments
match the intended schematic. Confirm material, finish, impedance,
stackup, routing and drill tolerances separately.
