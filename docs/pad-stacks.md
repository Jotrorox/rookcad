# Custom pads and layer-specific pad stacks

Open [Pad stacks](../examples/layout/pad-stacks.rookpcb) and zoom in on
TP1. Its track lands on the long arm of the L, away from the contact centre.
Select the track and delete it to see the missing connection. Undo restores
the connection.

Press **L** to cycle between the four copper layers. Watch J1 pad 1 change
from a square to a circle, an oval and a rounded rectangle. J1 pad 2 has
the same circle on both inner layers. The drill stays fixed. The same
geometry is available in the [exchange file](../examples/layout/pad-stacks.kicad_pcb).

## Draw a polygon pad

1. In the [footprint editor](footprint-editor.md), place an **SMD** or
   **Through** pad. Set its contact number, position, width and height.
2. Select **Pad polygon** and click corners around the pad centre. Use
   **Backspace** to remove a corner and **Enter** to close the polygon.
   A simple outline can have up to 128 corners and can be concave.
3. The polygon and the rectangular anchor both contribute copper. Make
   the anchor small enough to fit inside the intended shape. On a
   plated pad, leave room for the drill and the required annular ring.
4. Save the footprint and assign it to the component. A newly generated
   layout embeds the geometry in its board file.

The routing target stays at the pad centre. Picking, connectivity, copper
clearance, zone clipping and Gerber output include the complete polygon.
A disconnected primitive triggers a layout issue. Moving, turning or
flipping a footprint transforms the copper with its anchor.

## Change a plated stack

Select a **Through** pad. Use **Stack** to choose **Front / default**,
**Inner** or **Back**. Set the shape and the width and height for the
selected face. **Inherit** clears its override. The inner setting applies
to all internal copper layers. The drill belongs to the physical pad and
is common to every layer. Check the smallest annular ring against the
fabricator's limits using [design rules](pcb-rules.md).

A board can also contain individual inner-layer overrides from an imported
footprint. The example uses these records for J1 pad 1.

```lisp
(padstack (mode custom)
  (layer "In1.Cu" (shape circle) (size 1.2 1.2))
  (layer "In2.Cu" (shape oval) (size 2.8 1.4))
  (layer "B.Cu" (shape roundrect) (size 2.4 2) (roundrect_rratio 0.25)))
```

The board editor reverses the order of the stack when the part changes
sides. Remove explicit inner-layer assignments before deleting those
layers. Use the footprint editor's shared inner setting for parts intended
to work across several board thicknesses and layer counts.

## Exchange and fabrication details

RookCAD reads filled polygons, rectangles, filled circles and stroked
lines in custom pad primitives. Rectangles and polygons can also have
stroked boundaries. A pad can have up to 512 extra pieces after splitting
polygons into triangles and strokes. Coordinates are local to the pad.
Complex or malformed primitives that cannot be represented result in a
partial check and block production output.

Layer overrides support rectangular, circular, oval and rounded rectangular
lands on plated through holes. A custom polygon on the default face
combined with other layer overrides can be rotated but cannot be flipped.
The footprint editor authors shared-inner stacks. The PCB reader also
supports individually named inner layers. Via stacks, backdrilling and
offset drills require separate manufacturing review.

The [fabrication package](fabrication.md) plots each copper layer
independently. Mask and paste follow their own outer face. For polygon
pads, use zero or positive absolute opening margins and a zero paste
ratio. Unsupported erosion or ratio adjustments block export. Verify
the plotted openings and drill files before sending the board out.
