# PCB layout

Use **File → Open PCB Layout…** to edit a `.rookpcb` document. The schematic stays open with its own selection and undo history. Choose **Close** or press **Cmd+W** on macOS (**Ctrl+W** elsewhere) to return to it.

To start with a schematic, assign footprints and choose **PCB → Create Layout…** on macOS or **Create PCB layout…** in the in-window File menu. This uses the open project or the active standalone sheet. Review the proposed footprints and save to a new file to open the placement draft. It needs a board outline before manufacturing. Dragging a PCB onto a populated schematic opens [change review](pcb-sync.md). Choose **Cross-probe → Edit layout** to work on that board.

## Try a small board

Open the [Signal link exercise](../examples/layout/signal-link.rookpcb) directly.

```sh
./rookcad examples/layout/signal-link.rookpcb
```

This example has two headers, two resistors and three missing connections. Its footprints are embedded.

1. In **Select**, drag R1 slightly upward. Its pads, label and airwires follow the footprint. Undo and redo the move to check the position. R2 already has copper attached. Drag it to see the track reconnect, then undo that move.
2. Press **X**. With the front layer active, click J1 pad 1 and then the left pad of R1. The corresponding airwire disappears.
3. Connect the right pad of R1 to J2 pad 1, then J1 pad 2 to the left pad of R2. The count should now show zero unrouted connections. The bottom ground connection is already routed on the back.
4. Choose **Save copy** and give the result a new name. Reopen that copy and check the counts. The original board stays unchanged.

## Try a layer change and pour

Open the [routed Signal link](../examples/layout/signal-link-routed.rookpcb) to see the result. The track from J1 pad 1 changes from blue to orange at a through via. The shaded front copper connects J1 pad 2 to R2. Select its border and press **Delete**. The missing `B_IN` connection reappears. Undo restores the pour.

To build a similar board, reopen the original [Signal link](../examples/layout/signal-link.rookpcb).

1. Press **R**. Set copper clearance to 0.25 mm, board edge clearance to 0.30 mm, minimum width to 0.15 mm, via diameter to 0.80 mm and drill diameter to 0.40 mm. Use **Tab** to move between fields and **Enter** to apply.
2. Press **O**. Click around the board, keeping the pads and tracks inside. Add two angled corners at the bottom. Click the first point again or press **Enter** to close the outline. The existing rectangle stays in place until the replacement is valid.
3. Switch to **Back** and press **X**. Start at J1 pad 1. Move the pointer to X 107, Y 76 mm and press **B**. The via connects the back track to the front. Click the left pad of R1 to finish. **Backspace** during the route removes the last waypoint or via and restores the previous layer.
4. On the front, connect the right pad of R1 to J2 pad 1. Only `B_IN` should still need a connection.
5. Press **P**, click J1 pad 2 to choose `B_IN`, then click four corners around J1 and the left pad of R2. For example, use a rectangle from (101.5, 74.5) to (112.5, 82.75) mm. Press **Enter**. The pour clears the other nets and the last airwire disappears.
6. Use **V** and drag a corner to reshape the outline or pour. **Save copy** writes the edits to a new board.

Use the [four-layer exercise](pcb-layers.md) to explore blind and buried vias, inner tracks and board thickness.

Open [advanced Signal link](../examples/layout/advanced.rookpcb) to see a
thermal connection and priority-clipped ground mesh on the same board.
Zoom in on J1 for the [pad stack](pad-stacks.md) and on R1 for a custom
polygon pad. The pink five-sided area limits front copper and placement.
The round bores and the slot near the bottom edge go through the board.

## Edit existing copper

The [editing guide](pcb-editing.md) covers group selection, stretching tracks and shared corners, rounding bends, cleaning up a net and recovering an interrupted session.

In **Select**, drag the middle of a track to move it parallel to its original
position. The grid applies to the displacement, so an off-grid trace keeps
its offset. The two circular handles mark the selected segment. **Delete**
removes just that segment. The connection count updates on release.

Try dragging the via near (107, 76) mm on the routed example. Tracks on
both layers reconnect on release. Dragging, turning or flipping a footprint
also reroutes attached tracks. When a flipped pad changes layers the router
can add a through via. Each change, including the connecting copper, is one
undo step. Escape cancels a preview. If a valid connection cannot be found,
the original geometry stays in place and the footer explains why.

Pads and vias take precedence at a junction. At a crossover, **L** changes
which layer is selected first. Locked or grouped features, unsupported
geometry and branches that cannot be preserved may prevent an edit.

## Controls

| Action | Input |
| --- | --- |
| Move a footprint, track or via | V, then drag |
| Delete a track segment | V, click the segment, then Delete or Backspace |
| Turn a selected footprint | T rotates 90° clockwise. Shift+T rotates counterclockwise. |
| Flip a selected footprint to the other side | M or **Flip side** |
| Route on one net | X, then click a pad or via, up to 16 optional waypoints including new vias, and the destination |
| Change routing mode | X, then Tab or Shift+Tab for [push and shove, differential pairs and length matching](pcb-routing.md) |
| Change layer while routing | B at the pointer, or choose Via and click the desired location. Keep routing or press Enter to finish at the new via. |
| Place a standalone through via | B, choose a net, then click on free board space |
| Draw a copper pour or replace the outline | P or O, then click corners. Enter, double-click or click the first corner to close. |
| Edit [zone settings](pcb-zones.md) or draw a copper cutout | Select a pour border with V, then use Shift+P. Choose Add cutout to draw a hole. |
| Edit [keepouts](pcb-keepouts.md) | H, then click corners or select a border. Keys 1–5 switch restrictions and Tab changes layer scope. |
| Draw a circle, arc, cutout or slot | O, then Tab to change [profile tools](pcb-profiles.md). A adds an arc during a contour. |
| Draw [graphics, text, dimensions and logos](pcb-graphics.md) | A from Select opens the graphics tools. |
| Choose a via or pour net | Click a connected pad or via before the first corner, or use Tab and Shift+Tab |
| Move a corner or remove a pour | V, then drag a corner or select the pour border and press Delete |
| Edit board or per-net rules | R opens the panel. Page Up and Page Down switch scope. Enter applies and Escape cancels. |
| Flip the bend or remove the last waypoint | Space or Backspace |
| Cancel the current gesture | Escape or right-click |
| Change copper layer, track width or grid | L, W or G |
| Toggle the ratsnest | N |
| Visit the next local rule violation | D, or click a row in the inspector |
| Fit the board or focus a footprint | Home fits the board. Press F, click **Focus** or double-click the footprint to zoom in. |
| Pan and zoom | Middle drag or trackpad scroll to pan. Use the wheel, Cmd/Ctrl + trackpad scroll, or + and − to zoom. |
| Undo and redo | Cmd+Z and Cmd+Shift+Z, or Ctrl equivalents |
| Save the native document | Cmd+S or Ctrl+S |
| Save to a new file | Cmd+Shift+S or Ctrl+Shift+S, or **Save copy** |
| Find the selected pad or footprint in the schematic | Cmd+Shift+F or Ctrl+Shift+F |
| Review schematic and layout changes | Cmd+Shift+R or Ctrl+Shift+R |
| Inspect STEP models and component gaps | 3 or **3D view** |
| Export a mechanical STEP assembly | Shift+E or **Manufacture → Export STEP Assembly…** |
| Require detailed models for every populated part | Shift+Option+E on macOS, Shift+Alt+E elsewhere |
| Export manufacturing files | E or **Fabricate** |

Each completed route, including its vias, is one undo step. Finish or cancel the current route or polygon before saving.

## Saving and interchange

A `.rookpcb` document includes the board, embedded footprints, layer stack, [rules and net classes](pcb-rules.md), custom constraints and impedance preferences. Keep any external 3D model files with your project. The versioned container stores its four sections with lengths and a CRC-32. The geometry section uses the open board S-expression syntax to preserve unfamiliar items across imports and exports.

**Save** updates an existing native file only when its checksum still matches the opened or last saved revision. If another application changed the file, choose **Save As…** to keep both versions. **Save copy** always needs a new filename. Restored snapshots and imported boards prompt for a new native file on first save.

Use **KiCad → Open Board…** to read an existing `.kicad_pcb` with its neighboring project and custom rule files. **KiCad → Export Board…** writes a separate copy. The native document remains open. On the command line, `--save-board` selects the output format by extension.

```sh
./rookcad --save-board imported.kicad_pcb layout.rookpcb
./rookcad --save-board layout.rookpcb four-layer.rookpcb 4 1.6
./rookcad --save-board layout.rookpcb exchange.kicad_pcb
```

## Checks and boundaries

The ratsnest connects pads that still need copper. Routing follows horizontal, vertical and 45° segments on the active copper layer. The checker starts with 0.20 mm copper and edge clearances and a 0.10 mm minimum track width. Applying new limits rechecks existing copper. Via diameter and drill default to 0.60 and 0.30 mm and affect new holes only.

[Copper zones](pcb-zones.md) support 3–128 corners, polygon cutouts, solid and hatched fills, thermal reliefs and priority clipping. Give overlapping nets on the same layer different priorities. Unsupported, locked and grouped zones stay read-only.

The preview clips copper to board edges, keepouts and other copper, drops isolated regions and updates connectivity. The Gerber exporter uses these same copper strokes. Narrow gaps can differ between fill engines. Complex geometry, unsupported zones, a missing outline or a fill exceeding 32,768 runs can result in a partial check. Large boards display **Checking layout…** during background analysis.

Run `./rookcad --board-check Layout.rookpcb` for a synchronous check. Exit status 0 means no detected issues or missing connections, 1 indicates an incomplete check, violations or remaining airwires, and 2 indicates an unreadable board or invalid arguments.

## Review and export

Press **3** for the [live assembly view](pcb-3d.md). **Manufacture → Export Interactive 3D View…** creates a shareable HTML file. **Fabricate** writes a [new directory](fabrication.md) with Gerbers, Excellon drills, component positions, plots, assembly drawings and a ZIP. Exports read a saved revision and prompt for a copy if you have unsaved changes. You can continue editing while the export runs. Later edits require another export.
