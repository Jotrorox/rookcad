# Interactive PCB routing

Open [Differential routing exercise](../examples/layout/differential.kicad_pcb)
in the [PCB editor](pcb.md). The two headers have matching pairs of
plated pads. The board is an editor exercise with no impedance or signal
integrity validation.

Press **X** to start a single track. Before clicking a pad, use **Tab** to
cycle through the four modes or **Shift+Tab** to go back. The mode control
in the inspector does the same. **L** changes layer and **W** changes
width. A KiCad net class can set the initial width and gap. The minimum
width and clearance for every net still apply.

| Mode | First click | Finish |
| --- | --- | --- |
| Single track | Pad or via | Add optional waypoints or vias, then click the destination. |
| Push and shove | Pad or via | Click another contact of the same net. |
| Differential pair | One contact of a pair | Click the corresponding contact on the same net at the far end. |
| Match length | Straight track on the active layer | Click again or press **Enter** to apply the preview. |

The editor previews the proposed copper and dims displaced segments.
Red indicates a blocked change. **Space** changes the bend or the side of
a meander. **Escape** cancels the gesture and keeps the mode. Press it
again to return to Select. **X** always returns to Single track.
Each completed gesture is a single undo step, including both lanes of a
pair or all displaced copper. Push and shove and differential routing
operate between two contacts on one outer layer. Use Single track for
manual waypoints and new vias.

## Route and tune the example

1. Press **X**, **Tab**, **Tab**. In Differential pair mode, click J1 pad
   1 (USB_P), then point at J2 pad 1. The inspector shows the lengths
   of both proposed lanes and their edge-to-edge gap.
2. Use **[** and **]** or the minus and plus controls to adjust the gap
   in 0.05 mm steps. Hold **Shift** with the bracket keys for 0.5 mm
   steps. Click J2 pad 1. Both airwires should disappear.
3. Press **Tab** once for Match length. Click the middle of the USB_P
   track. Press **Space** to put the meander above the pair, away from
   USB_N. Move the pointer to add length in grid steps, or use the
   brackets to set a fixed target. Press **Enter**.
4. Click the middle of the shorter USB_N track. Press **M** to hold
   the longer mate's length as the target. Use **Space** as needed to
   place the meander below the pair, then **Enter**. Save a copy and
   reopen it to check the connections.

## Geometry and limits

**Push and shove** tests the chosen 45-degree route against existing
copper. A displaced straight segment keeps its endpoints, layer, net and
width. Its bypass can push the next track. The search tries the smaller
displacement first, then the opposite side if blocked. It can replace
up to 14 segments in a gesture and has a 32-step search budget. Locked
tracks, arcs, fixed contacts and mid-segment branches can prevent a
shove. A blocked preview leaves the document and undo history intact.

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
through another branch or pad. It can only add length. Select a longer
segment or flip the preview if the meander will not fit.

RookCAD checks the proposed copper on the board's nanometre coordinate
grid before committing. Refill zones and run full KiCad DRC on the saved
copy before fabrication, especially for partially supported boards.
