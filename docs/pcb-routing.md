# Interactive PCB routing

Open [Differential routing exercise](../examples/layout/differential.rookpcb)
in the [PCB editor](pcb.md). The two headers have matching pairs of
plated pads. The exercise works entirely in the editor.

Press **X** to start a single track. Before clicking a pad, use **Tab** to
cycle through the four modes or **Shift+Tab** to go back. The mode control
in the inspector does the same. **L** changes layer and **W** changes
width. A net class can set the initial width and gap. The minimum
width and clearance for every net still apply.

| Mode | First click | Finish |
| --- | --- | --- |
| Single track | Pad or via | Add optional waypoints or vias, then click the destination. |
| Push and shove | Pad or via | Add optional waypoints or vias, then click another contact on the same net. |
| Differential pair | One contact of a pair | Click the corresponding contact on the same net at the far end. |
| Match length | Straight track on the active layer | Click again or press **Enter** to apply the preview. |

The editor previews the proposed copper and dims displaced segments.
Red indicates a blocked change. **Space** changes the bend or the side of
a meander. **Escape** cancels the gesture and keeps the mode. Press it
again to return to Select. **X** always returns to Single track.
Each completed gesture is a single undo step, including both lanes of a
pair or all displaced copper. All four modes support enabled copper
layers. Differential pair routing stays on the selected layer.

## Route around obstacles

Press **X**, **Tab** to enter Push and shove. Start on a connected pad
or via and move the pointer past a track. The preview keeps the track's
endpoints fixed and bends its middle to clear the new route. If a
contact, locked track or another obstacle blocks that move, the router
tries to walk around it. Press **A** to prefer walking around existing
copper. Press **A** again to return to shoving.

Click empty space to keep a waypoint. Each pointer movement recomputes
the displaced tracks for the entire path, including earlier legs. **B**
adds a via under the pointer and switches to its destination layer.
**Shift+L** cycles the destination. On a multilayer board, **Shift+B**
switches between a through via and a span limited to those two layers.
**Backspace** retracts a waypoint or via and restores the previous layer.
Click a destination contact or press **Enter** immediately after a via
to finish. No copper changes until that last step.

## Route and tune the example

1. Press **X**, **Tab**, **Tab**. In Differential pair mode, click J1 pad
   1 (USB_P), then point at J2 pad 1. The inspector shows the lengths
   of both proposed lanes and their edge-to-edge gap.
2. Use **[** and **]** or the minus and plus controls to adjust the gap
   in 0.05 mm steps. Hold **Shift** with the bracket keys for 0.5 mm
   steps. Click J2 pad 1. Both airwires should disappear.
3. Press **Tab** once for Match length, then **U** to tune both lanes.
   Click the middle of USB_P. Press **Shift+]** to add 0.5 mm to each
   lane and **Space** to change the bend direction. Inspect both lengths
   and press **Enter**. This adjustment preserves existing skew.
4. To correct skew separately, use ordinary Match length and select
   a straight segment on the shorter net. Press **M** to target the
   longer mate's length. Alternatively, move the pointer to add length
   in grid steps or use the brackets to pin a target. Press **Space**
   to bend away from the mate and **Enter** to commit.

## Set impedance targets

Press **X**, then **I** before starting a route. **Tab** and **Shift+Tab**
cycle the five fields. Use **[** and **]** or the minus and plus controls
to change a value. Hold **Shift** with a bracket for a tenfold step.
**Delete** resets a field, **Enter** applies the settings, and **Escape**
discards the draft. Settings are saved in native `.rookpcb` boards.

| Field | Default | Step |
| --- | --- | --- |
| Single track | Off, first increase selects 50 Ω | 1 Ω |
| Differential pair | Off, first increase selects 100 Ω | 1 Ω |
| Relative permittivity | 4.2 | 0.1 |
| Plane distance | Adjacent dielectric thickness | 0.01 mm |
| Copper thickness | Active layer's foil thickness | 0.001 mm |

A target sets the width of new tracks. Changing the layer or differential
gap recalculates the width. The router blocks targets that would violate
the minimum width. Existing copper and length tuning retain their width.

The calculator uses the microstrip and symmetric stripline approximations
in the [Texas Instruments LVDS Owner's Manual, figure 5-1](https://www.ti.com/lit/ug/snla187/snla187.pdf#page=39).
It assumes ideal adjacent reference planes. Inner layers use the mean
of the two adjacent dielectric thicknesses unless you supply an override.
These estimates omit solder mask, return-plane discontinuities, copper
roughness and frequency effects. Confirm the stack and controlled
impedance geometry with your fabricator.

## Geometry and limits

**Push and shove** tests the chosen 45-degree route against existing
copper. A displaced straight segment keeps its endpoints, layer, net and
width. Its bypass can push the next track. The search tries the smaller
displacement first, then the opposite side if blocked. It can replace
up to 14 segments in a gesture and has a 32-step search budget. Locked
tracks, arcs, fixed contacts and mid-segment branches can prevent a
shove. A blocked preview leaves the document and undo history intact.
The walk-around search uses 45-degree and orthogonal legs at corners of
clearance-expanded obstacles. Its local search is bounded to 98 nodes and
1,024 nearby obstacles. Add an intermediate waypoint if the router
cannot find a clear path through a dense region.

**Differential pair** uses two distinct nets assigned to a schematic
project's `RookPair_` class when available. It also recognizes names
ending in `+` and `-`, `_P` and `_N`, `.P` and `.N`, or `DP` and `DM`,
including matching channel digits such as `LVDS_P2` and `LVDS_N2`.
The mate is the nearest matching pad of the same footprint and layer, or
a matching via for a via start. Check both endpoints in the preview.
The lanes taper from the pad pitch to the requested gap and follow
parallel straight and diagonal runs. The gap applies to the coupled run.
Different pad spacing, swapped pads, obstacles or insufficient space for
the tapers can block a connection.

**Match length** sums the centrelines of all visible model tracks on
the selected net, including branches and disconnected pieces. Imported
arcs use the displayed line approximation. Via barrels, pads, pours
and package delays are excluded. Use a point-to-point net for meaningful
pair matching. The tool adds up to 15 chamfered excursions to a single
straight segment, checking clearances and rejecting a new shortcut
through another branch or pad. Coupled tuning uses the nearest parallel
mate on the same layer, keeps the pitch through the bends and adds up
to seven excursions. The shared run needs at least six times the
centre-to-centre pitch. Both modes can only add length. Select a longer
segment or flip the preview if the meander will not fit.

RookCAD checks the proposed copper on the board's nanometre coordinate
grid before committing. Review the board checks and refreshed zone fills
before fabrication, especially for partially supported boards.
