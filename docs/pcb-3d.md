# Inspect the live assembly

Open a board and press **3** or choose **3D view**. The editor displays
the current layout, including unsaved edits. Press **Escape** or **3**
to return to the same 2D board. No external CAD installation, converter,
browser or save step is required for this view.

## Move around and adjust placement

| Action | Control |
| --- | --- |
| Orbit around the assembly | Drag with the left mouse button |
| Pan | Shift-drag or drag with the middle button |
| Zoom | Scroll or press **+** and **−** |
| Fit the assembly | **Home** or **Fit** |
| Inspect a side | **Top**, **Bottom**, **Edge** or **3D** |
| Select a part | Click the part or press **Tab**. Shift+Tab goes backwards. |
| Move the selected part | Arrow keys move one board grid step. Hold Shift to move ten steps. |
| Rotate or flip | **T**, Shift+T or **M** |
| Hide board or component geometry | **Board** or **Parts** |
| Load an enclosure | **E** or **Import enclosure** |
| Hide or remove an enclosure | **C** toggles visibility. **Clear** removes it. |

Edits use the board's normal routing checks, locks and undo history.
Press Cmd+Z or Ctrl+Z to undo and add Shift to redo. If a move would
break an unsupported connection, the status bar explains why it failed.
The GPU reuses uploaded triangle data as you move the camera.

## Check clearances and an enclosure

The first check uses **0.5 mm**. The **−** and **+** buttons beside
**Gap** change it by 0.1 mm, as do the **[** and **]** keys. On
[Signal link](../examples/layout/signal-link.rookpcb), try **1.5 mm**.
R1 and R2 have a nominal surface gap of **1.34 mm**. Click the result to
highlight the pair. Set the gap to zero to look for contact or surface
intersections.

Import a millimetre **STL** or **STEP** enclosure in the board's coordinate
system. X increases to the right, Y increases down the 2D board and Z
increases from the rear surface at zero to the front at the board thickness.
The translucent case appears over the board. The check compares it with
both the substrate and populated parts. Hiding geometry leaves it in the
check. Enclosures are session overlays and are excluded from board files
and standalone exports.

RookCAD uses bounding boxes to skip distant pairs, then tests triangle
intersections, edge distances and projected vertex distances. It rechecks
after a placement edit. A partial result is flagged if the native check
reaches eight million triangle pair tests or 1,024 results. A solid
entirely contained in another without crossing its surface can be missed.
This mechanical check excludes electrical limits, courtyards, solder
joints and fabrication tolerances. Verify critical fits against the
component maker's dimensions.

## Geometry and materials

- The board uses the current stack thickness, [profile and internal
  cutouts](pcb-profiles.md), copper paths, fill runs, pads, silk lines
  and surface markings for holes. An unsupported outline falls back to
  the bounding rectangle. The live view marks drill positions on the
  surface. STEP export cuts physical bores. The mask, gold finish, metal
  terminations, resin and ceramic use different colors and highlights.
- Common chip packages and pin headers have built-in nominal geometry.
  Other components use fabrication outlines or pad extents and estimated
  heights. A numeric footprint property named `Height` can set the height
  in millimetres. Footprints marked do-not-populate are skipped.
- Local `.step`, `.stp` and `.stl` models follow the footprint position,
  side, offset, scale and rotation. The viewer supports binary and ASCII
  STL triangles. For STEP previews it reads millimetre Part 21 polygon
  loops and directed edge loops. Curves appear as chords. Trimmed holes,
  nested placements and curved surfaces can be incomplete in this preview.
  For complex enclosures, use an STL in board coordinates. A model file
  can contain up to 32 MiB and the combined preview up to one million
  triangles.

## Resolve detailed component models

Run this command to inspect the model sources for a saved board.

```sh
./rookcad --board-models examples/controller/f405.rookpcb
```

The JSON report lists the reference, footprint, position in layout mm,
angle in degrees and side for every populated part. Each visible model
has its path, transform, inference flag and any lookup problem. A
`resolved` path means the file was located. Use required-model export
below to check that its geometry can be exported. A part with no visible
model is `unassigned`. One broken link makes the part `unresolved`.

The resolver follows these rules.

1. An explicit link on the board takes priority. A hidden or broken link
   suppresses library inference. Use an absolute path, a path relative to
   the board or `${KIPRJMOD}/` for the board directory.
2. With no model entry, RookCAD looks up the exact footprint ID in
   [project, configured and installed libraries](footprints.md). A
   matching `.kicad_mod` supplies its model paths and transforms even for
   a built-in footprint. Plain relative paths also check the module's
   own directory. Without module links, RookCAD tries the matching
   `Library.3dshapes/Name` path for `Library:Name`.
3. Standard KiCad links use the board's adjacent `3dmodels` directory,
   then `ROOKCAD_3DMODEL_DIR`, the named KiCad variable, other configured
   KiCad directories and common installation paths. Supported variable
   names include `KICAD10_3DMODEL_DIR` through `KICAD6_3DMODEL_DIR` and
   `KISYS3DMOD`. For a legacy `.wrl` link, supply a STEP sibling.
   `ROOKCAD_BUILTINS_ONLY=1` disables library discovery.

For example, to supply a local model for `Resistor_SMD:R_0603_1608Metric`,
place `3dmodels/Resistor_SMD.3dshapes/R_0603_1608Metric.step` next to the
board, preserving those subdirectories. Keep the model files with your
project. Library inference assumes the module's placement origin matches
the board. Check edited footprints against the manufacturer's package
drawing.

## Export a mechanical STEP assembly

In the 2D board editor press **Shift+E** or choose **Manufacture → Export
STEP Assembly…**. Save pending edits when prompted, then choose a new
`.step` or `.stp` file. You can continue working while the export runs.
The command line accepts the same saved boards.

Choose **Manufacture → Export STEP with Required Models…** or press
**Shift+Option+E** on macOS (**Shift+Alt+E** elsewhere) for an assembly
without substitute package geometry. This option stops at the first
unassigned, missing, open or unsupported component and leaves no output
file. It accepts supported STEP solids and closed STL meshes.

```sh
./rookcad --board-step examples/layout/four-layer.rookpcb Assembly.step
./rookcad --board-step Board.rookpcb Detailed.step --strict
```

Open the file in a mechanical CAD reader with assembly support. The
product tree contains **PCB** and one occurrence per populated
footprint, named by reference. Dimensions are in millimetres. STEP uses
layout X, negated layout Y and the same Z as the live view, with the
rear surface at zero. This preserves the handedness of component models.
A valid closed profile is required.
Arcs, circular edges and rotated slots use analytic curves. Internal
cutouts, plated and non-plated holes, blind vias and buried cavities
are removed from the substrate. Internal drill depths use the centre of
each terminating copper layer. Drills on unpopulated footprints remain.
Drills that overlap, touch one another or intersect the board profile
must be resolved before exporting. The exporter checks curved edges
with a 0.002 mm chord tolerance.

The exporter embeds supported vendor STEP products with their original
solid geometry, placement hierarchy and curved surfaces. A STEP file
must supply closed solids in millimetres or metres and a supported
AP203, AP214 or AP242 schema. Each model can have up to 256 root
products in one coordinate system. For example, a connector's shield
and contacts stay together under its board reference. A STEP link must
have unit scale. Up to 16 visible models can be attached per footprint.
Required-model export accepts a set of supported STEP links or a set of
closed STL links on each footprint. The output schema is AP214 unless a
linked AP242 product requires AP242.

Ordinary export can use faceted geometry for unsupported STEP links.
Open meshes become surfaces. Unavailable links are flagged. With no
usable geometry, the exporter uses a nominal package or an estimated
body. The completion message reports these cases and the number of
analytic STEP placements. Review all substitutions before fit checks.

The substrate represents the full stack thickness as one body.
Individual copper features, coatings, silkscreen, solder and the
session enclosure are omitted. The output size limit is 256 MiB.

An optional independent check loads the exported products with Open
CASCADE, verifies their topology and measures board and component volumes.

```sh
uv run --python 3.12 --with cadquery-ocp --no-project python tools/check-step.py ./rookcad
```

To check an existing RookCAD export, use the same reader with
`--inspect`. It checks the assembly structure, unique references,
topology and positive volume. The JSON report gives each occurrence's
bounding box and volume in millimetres and cubic millimetres.

```sh
uv run --python 3.12 --with cadquery-ocp --no-project python tools/check-step.py --inspect Assembly.step
```

## Share an offline copy

The command line can write a standalone HTML file from a saved board.

```sh
./rookcad --board-3d examples/layout/four-layer.rookpcb Assembly.html
```

Choose a new destination. Open the file locally with JavaScript and
WebGL 2 enabled. It embeds the same triangle geometry and component
references used by RookCAD. It includes a separate interactive clearance
check and requires no network connection. Treat it as design data.

To verify the export with Node.js 22 or newer, run
`node tools/check-assembly.mjs ./rookcad`. The probe checks placement,
binary STL, two STEP loop types, the measured gap, a rotated collision,
opposite-side parts, missing models, safe text and overwrite protection.
