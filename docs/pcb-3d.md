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

- The board uses the current stack thickness, simple polygon outline,
  copper paths, fill runs, pads, silk lines and surface markings for holes.
  An unsupported outline falls back to the bounding rectangle. Drill
  markings do not cut physical bores. The mask, gold finish, metal
  terminations, resin and ceramic use different colors and highlights.
- Common chip packages and pin headers have built-in nominal geometry.
  Other components use fabrication outlines or pad extents and estimated
  heights. A numeric footprint property named `Height` can set the height
  in millimetres. Footprints marked do-not-populate are skipped.
- Linked local `.step`, `.stp` and `.stl` files use the footprint placement,
  side, offset, scale and rotation. Resolve relative paths and
  `${KIPRJMOD}/` from the saved board's directory. Standard library
  placeholders use built-in packages. An unreadable link is flagged and
  falls back to nominal geometry when no other model is available.
- STL supports binary and ASCII triangles. The STEP reader handles
  millimetre Part 21 polygon loops and directed edge loops. It approximates
  curved edges with chords. Trimmed holes, full assemblies, model material
  definitions and curved surface reconstruction are unsupported. Export
  complex enclosures as a triangulated STL in board coordinates for
  predictable placement. Each imported file is limited to 32 MiB and
  the combined scene to one million triangles.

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
