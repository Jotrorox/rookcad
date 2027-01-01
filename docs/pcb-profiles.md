# Board profiles and milling

Open [Milled disc](../examples/layout/milled-disc.rookpcb) to see a
40 mm circular board with a 4 mm internal opening and an 8 × 2 mm
round-ended slot. Press **3** to inspect both openings through the
substrate. This exercise uses the routed Signal link circuit.

Press **O** or choose **Outline** in the [PCB editor](pcb.md).
Before placing the first point, use **Tab** or **Shift+Tab** to change
tools. The inspector shows the current tool and the next step.

| Tool | How to use it |
| --- | --- |
| Board perimeter | Click vertices to replace the external boundary. |
| Circular perimeter | Click the centre, then a point on the circumference. The radius follows the pointer. |
| Internal cutout | Click vertices to mill an opening through the board. |
| Circular cutout | Click the centre and a point on the rim of the opening. |
| Milled slot | Click the start and end of the cutter's travel. Use **[** and **]** for the cutter diameter in 0.1 mm steps, or hold **Shift** for 1 mm steps. |
| Remove cutout | Click inside the unwanted opening. |
| Reshape contour | Click a handle, then its new position. **O**, **Shift+Tab** goes directly to this tool. |

**Backspace** retracts a point during drawing. **Escape** cancels the
draft. Each completed change is one undo step. Replacing the perimeter
preserves the internal cuts. If a replacement would leave one outside,
the original geometry stays in place.

## Mix straight sides and arcs

Start a perimeter or internal cutout. Click the starting vertex of an
arc, press **A**, click a point on the curve, then click its endpoint.
The next segment defaults to a straight side. Repeat **A** to add more
arcs. Finish by clicking the first vertex again, double-clicking the
last point or pressing **Enter**. To close with an arc, press **A**,
click a through-point and press **Enter**. The first point becomes the
arc endpoint.

Use **Reshape contour** on the perimeter or an internal cut. Square
handles move shared vertices or change the radius of a circle. Round
handles move a circle's centre or change a curve. Move the midpoint of
a straight edge off the line to turn it into an arc. Place an arc's
through-point back on its chord to straighten it. For a straight-sided
perimeter of up to 128 corners, **Select** also lets you drag corners.

## Recreate the example

Start with [routed Signal link](../examples/layout/signal-link-routed.rookpcb).
Coordinates are in millimetres. Use the wheel to zoom out until the
whole disc fits.

1. Press **O**, **Tab**. Click (112, 78), then (132, 78).
2. Press **O** and **Tab** three times. Click (112, 68), then (114, 68).
3. Press **O** and **Tab** four times. Set the cutter diameter to 2 mm
   with **Shift+]**. Click (109, 88), then (115, 88). The two semicircular
   ends extend 1 mm beyond the travel at each end.
4. Save a copy and reopen it. Inspect the copper clearances, then review
   the profile layer in the [fabrication package](fabrication.md).

## Geometry and output

A board has one closed perimeter. Internal cuts must be closed, entirely
inside that perimeter and separate from one another. Crossings, touching
boundaries, nested openings and zero-length edges are rejected. Locked,
grouped or footprint-owned cuts stay protected. An incomplete or
unsupported profile can still be inspected and preserved in its source
form. It cannot be used for production output.

Native files and KiCad exchange preserve three-point arcs and circles.
The profile Gerber uses multi-quadrant circular interpolation. All of
these cuts go through the full substrate and appear on the **Edge.Cuts**
profile. Use a drilled pad for a plated hole or slot. Check the cutter
diameter and the smallest inside radius with the fabricator.

The editor accepts up to 128 vertices per drawn path. A board can hold
up to 2,048 profile primitives and 8,192 projected segments in total.
Rendering, routing, copper fills and local checks use chords with a
maximum deviation of 0.002 mm. Clearance checks include that deviation.
Very close curves can be rejected conservatively. Open tool paths,
partial-depth pockets and V-scoring require separate fabrication
instructions.
