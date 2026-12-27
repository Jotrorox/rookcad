# PCB layout

Use **File → Open PCB layout…** to edit a KiCad board in RookCAD. The schematic stays open with its own selection and undo history. Choose **Close** or press **Cmd+W** on macOS (**Ctrl+W** elsewhere) to return to it.

To start with a schematic, assign footprints and choose **File → Create PCB layout…**. This uses the open project or the active standalone sheet. Review the proposed footprints and save to a new file to open the placement draft. It needs a board outline before manufacturing. Dragging a PCB onto a schematic still opens the [change review](interchange.md). Choose **Cross-probe → Edit layout** to work on that board.

## Try a small board

Open the [Signal link exercise](../examples/layout/signal-link.kicad_pcb) directly.

```sh
./rookcad examples/layout/signal-link.kicad_pcb
```

This example has two headers, two resistors and three missing connections. Its footprints are embedded. KiCad may warn that the example library is unavailable.

1. In **Select**, drag R1 slightly upward. Its pads, label and airwires follow the footprint. Undo and redo the move to check the position. R2 already has copper attached and stays fixed.
2. Press **X**. With the front layer active, click J1 pad 1 and then the left pad of R1. The corresponding airwire disappears.
3. Connect the right pad of R1 to J2 pad 1, then J1 pad 2 to the left pad of R2. The count should now show zero unrouted connections. The bottom ground connection is already routed on the back.
4. Choose **Save copy** and give the result a new name. Reopen that copy and check the counts. The original board stays unchanged.

## Try a layer change and pour

Open the [routed Signal link](../examples/layout/signal-link-routed.kicad_pcb) to see the result. The track from J1 pad 1 changes from blue to orange at a through via. The shaded front copper connects J1 pad 2 to R2. Select its border and press **Delete**. The missing `B_IN` connection reappears. Undo restores the pour.

To build a similar board, reopen the original [Signal link](../examples/layout/signal-link.kicad_pcb).

1. Press **R**. Set copper clearance to 0.25 mm, board edge clearance to 0.30 mm, minimum width to 0.15 mm, via diameter to 0.80 mm and drill diameter to 0.40 mm. Use **Tab** to move between fields and **Enter** to apply.
2. Press **O**. Click around the board, keeping the pads and tracks inside. Add two angled corners at the bottom. Click the first point again or press **Enter** to close the outline. The existing rectangle stays in place until the replacement is valid.
3. Switch to **Back** and press **X**. Start at J1 pad 1. Move the pointer to X 107, Y 76 mm and press **B**. The via connects the back track to the front. Click the left pad of R1 to finish. **Backspace** during the route removes the last waypoint or via and restores the previous layer.
4. On the front, connect the right pad of R1 to J2 pad 1. Only `B_IN` should still need a connection.
5. Press **P**, click J1 pad 2 to choose `B_IN`, then click four corners around J1 and the left pad of R2. For example, use a rectangle from (101.5, 74.5) to (112.5, 82.75) mm. Press **Enter**. The pour clears the other nets and the last airwire disappears.
6. Use **V** and drag a corner to reshape the outline or pour. **Save copy** writes the edits to a new board.

## Controls

| Action | Input |
| --- | --- |
| Move a free footprint | V, then drag. Locked footprints and those with attached tracks stay fixed. |
| Route on one net | X, then click a pad or via, up to 16 optional waypoints including new vias, and the destination |
| Change layer while routing | B at the pointer, or choose Via and click the desired location. Keep routing or press Enter to finish at the new via. |
| Place a standalone through via | B, choose a net, then click on free board space |
| Draw a copper pour or replace the outline | P or O, then click corners. Enter, double-click or click the first corner to close. |
| Choose a via or pour net | Click a connected pad or via before the first corner, or use Tab and Shift+Tab |
| Move a corner or remove a pour | V, then drag a corner or select the pour border and press Delete |
| Edit board rules | R opens the panel. Defaults stages the original settings. Enter applies and Escape cancels. |
| Flip the bend or remove the last waypoint | Space or Backspace |
| Cancel the current gesture | Escape or right-click |
| Change copper layer, track width or grid | L, W or G |
| Toggle the ratsnest | N |
| Visit the next local rule violation | D, or click a row in the inspector |
| Fit the board or focus a footprint | Home fits the board. Press F, click **Focus** or double-click the footprint to zoom in. |
| Pan and zoom | Middle drag or trackpad scroll to pan. Use the wheel, Cmd/Ctrl + trackpad scroll, or + and − to zoom. |
| Undo and redo | Cmd+Z and Cmd+Shift+Z, or Ctrl equivalents |
| Save to a new file | Cmd+S or Ctrl+S |

Each completed route, including its vias, is one undo step. Finish or cancel the current route or polygon before saving a copy. RookCAD preserves unrelated data and refuses to overwrite an existing file. Save a copy before closing to keep changes.

## Checks and boundaries

The ratsnest connects pads that still need copper. Routing follows horizontal, vertical and 45° segments on the outer layers. The local checker starts with 0.20 mm copper and edge clearances and a 0.10 mm minimum track width. Applying new limits rechecks existing copper. Via diameter and drill default to 0.60 and 0.30 mm and affect new holes only.

RookCAD saves these five settings in the board's `RookCAD:Rules` property. They are independent of KiCad project net classes. KiCad 10.0.9 drops the property when resaving the board. If that happens, RookCAD reads copper clearance from the first compatible RookCAD pour and uses defaults for the remaining settings. Keep the RookCAD copy if you need to preserve all five.

Outlines and pours support one simple polygon of 3 to 128 corners each. Crossing edges and overlapping pours on different nets on the same layer are rejected. Locked or grouped outlines, curves, cutouts and zones with unsupported settings stay read-only. Imported tracks and vias keep their original geometry.

RookCAD previews solid, direct-connect pours with overlapping 0.20 mm copper runs. The preview clips to board edges and other copper, drops isolated regions and updates connectivity. Narrow gaps can differ from KiCad's refill. RookCAD saves the zone boundary for KiCad to fill. Complex geometry, inner layers, unsupported zones, a missing outline or a fill exceeding 32,768 runs can result in a partial check.

Refill zones and run KiCad's full DRC with your project rules before manufacturing.

```sh
./rookcad --board-check Layout.kicad_pcb
kicad-cli pcb drc --refill-zones --exit-code-violations -o layout.rpt Layout.kicad_pcb
```

The RookCAD command exits with 0 for no detected issues or missing connections, 1 for an incomplete check, violations or remaining airwires, and 2 for an unreadable board or invalid arguments.

Run `python3 tools/check-layout.py` from the repository root to reproduce the round trip. It edits a temporary copy, verifies KiCad's refill, removes the pour and checks that only `B_IN` becomes disconnected. Add `--keep build/layout-check` to retain the boards and JSON reports in a new directory.
