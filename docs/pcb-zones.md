# Copper zones and thermal reliefs

Open [Copper zones](../examples/layout/copper-zones.rookpcb) and zoom in on
J1. On the front layer, the solid `A_IN` zone has priority 13. It displaces
the hatched `B_IN` zone at priority 12. The square opening below the mesh
centre is a cutout. The mesh carries the connection from J1 pad 2 to R2.

Open [Rotated zones](../examples/layout/rotated-zones.rookpcb) to see
the same board with a 32.5° mesh on `B_IN`. Its five spokes start at
−17.25°. The solid `A_IN` zone has four spokes starting at 45°.

## Draw or edit a zone

1. Press **P** and choose a layer with **L**. Click a connected pad or
   cycle nets with **Tab** or **Shift+Tab** before drawing the first corner.
2. Choose **Zone settings** in the inspector or press **Shift+P**. Click
   the pad connection and fill buttons to cycle their options. **Page Up**
   cycles connections and **Page Down** cycles fill patterns. Use **Tab**
   to move among numeric fields. Use **Ctrl+C**, **Ctrl+X** and **Ctrl+V**
   to copy, cut and paste a value (**Command** on macOS). **Enter** applies
   and **Escape** cancels.
3. Click around the boundary, then click its first point or press **Enter**.
   **Backspace** retracts a point. An invalid polygon stays open for edits.
   You can change settings while drawing without losing the corners.
4. To change an existing zone, press **V**, click its border and open
   **Zone settings**. Drag any corner to reshape the boundary.
   **Tab** and **Shift+Tab** cycle among existing zones with a zone selected.
   Use this to reach overlapping borders. The new fill, connectivity and
   checks update after each change.

Settings for new zones last until you open another layout. Settings for
an existing zone affect only that zone. Each applied change can be undone.

## Fill, connections and priority

| Setting | Effect |
| --- | --- |
| Priority | An integer from 0 to 9999. The higher number wins on the same layer. Overlapping different nets need distinct priorities. |
| Solid connection | Copper meets all matching pads directly. This is the default. |
| Thermal relief | Spokes cross a gap around each matching pad. Obstacles and zone boundaries can clip or remove spokes. |
| Thermal on THT | Through-hole pads use thermal reliefs. Surface-mount pads connect directly. |
| Isolated | The fill keeps the net clearance around matching component pads. Vias still bond to their own net. |
| Thermal gap and spoke width | The gap is measured from the pad's copper boundary. The spoke width is the diameter of the connecting stroke. |
| Spoke count | Choose 2 to 8 equally spaced spokes. The default is 4. |
| First spoke angle | Rotates the spokes independently of the hatch. The first spoke points right at 0°. |
| Solid fill | Overlapping 0.20 mm strokes form continuous copper wherever space permits. |
| Hatched fill | Two sets of perpendicular stripes form a mesh. Pitch equals hatch width plus the open gap. Short ties connect pads to nearby stripes. |
| Hatch angle | Rotates the entire mesh. At 0° the stripes run horizontally and vertically. |

Both angles default to 0° and accept −360° to 360° with up to six decimal
places. Positive angles turn counterclockwise in the front view.

Gaps range from 0.001 to 30 mm. Spoke and hatch widths range from 0.20
to 30 mm. Choose dimensions appropriate for the pads and manufacturing
process. Inspect the remaining spokes on small pads and near boundaries.
A connected pad can have fewer spokes than requested. The checker tests
connectivity without enforcing a minimum spoke count.

## Cutouts and keepouts

Select a zone border, open **Zone settings** and choose **Add cutout**.
Draw the opening as a closed polygon strictly inside the outer boundary.
A zone accepts up to 16 disjoint cutouts with 128 corners in total.
Cutouts can have either winding and may not touch each other or the perimeter.
Drag a cutout corner to adjust it. Select its border and press **Delete**
to restore the copper. Select the outer boundary to delete the entire zone.

A cutout affects just its zone. A lower-priority zone can fill the opening
when clearances and connectivity permit. Enable the **Pours** restriction
on a [keepout](pcb-keepouts.md) to reserve space across zones. Both types of copper exclusion leave the
board material intact.

## Checks and manufacture

The fill respects copper layers, pad geometry, board edges, pour keepouts
and [net rules](pcb-rules.md). It drops regions with no connection to a
pad or via. Narrow channels can disappear during sampling. The checker
reports a partial result when it cannot complete a fill, including when
the board exceeds 32,768 copper runs. [Fabrication](fabrication.md) uses
the same checked runs for the Gerbers and stops on incomplete checks.

Native boards save zone settings and geometry. KiCad exports use single-layer
zones named `RookCAD.Pour` and the standard `hatch_orientation` field.
For custom thermal settings, RookCAD appends the spoke count and angle to
the zone name, as in `RookCAD.Pour/thermal/5/-17.25`. Keep these names
intact to edit the zones again in RookCAD. It preserves other zones in the
source and marks the check partial.

KiCad uses its own pad rules for thermals when refilling a zone. Refill and
check after exchange because spoke geometry, hatch placement and island
removal can differ. Use RookCAD's Gerbers to manufacture the exact copper
shown in RookCAD.
