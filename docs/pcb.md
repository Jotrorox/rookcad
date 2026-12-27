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

## Controls

| Action | Input |
| --- | --- |
| Move a free footprint | V, then drag. Locked footprints and those with attached tracks stay fixed. |
| Route between two pads on the same net | X, then click the start pad, up to 16 optional waypoints and the end pad |
| Flip the bend or remove the last waypoint | Space or Backspace |
| Cancel the current gesture | Escape or right-click |
| Change copper layer, track width or grid | L, W or G |
| Toggle the ratsnest | N |
| Visit the next local rule violation | D, or click a row in the inspector |
| Fit the board or focus a footprint | Home fits the board. Press F, click **Focus** or double-click the footprint to zoom in. |
| Pan and zoom | Middle drag or trackpad scroll to pan. Use the wheel, Cmd/Ctrl + trackpad scroll, or + and − to zoom. |
| Undo and redo | Cmd+Z and Cmd+Shift+Z, or Ctrl equivalents |
| Save to a new file | Cmd+S or Ctrl+S |

Each completed route is one undo step. Finish or cancel the current track before saving a copy. RookCAD preserves the original board data, updates moved footprint positions and appends the new copper. It refuses to overwrite an existing file. Save a copy before closing to keep changes.

## Checks and boundaries

The ratsnest connects pads that still need copper. Routing follows horizontal, vertical and 45° segments on one outer layer at a time. The preview checks pads, vias, tracks and board edges for conflicts. The local checker uses a 0.20 mm clearance and a 0.10 mm minimum track width. These fixed thresholds are independent of project net classes.

The editor does not place vias, edit zones or outlines, or rip up imported copper. Inner layers, zone fills and complex shapes can make the check partial. An outline-free placement draft has no edge clearance check. Run KiCad's full DRC with your project rules before manufacturing.

```sh
./rookcad --board-check Layout.kicad_pcb
kicad-cli pcb drc --exit-code-violations -o layout.rpt Layout.kicad_pcb
```

The RookCAD command exits with 0 for no detected issues or missing connections, 1 for an incomplete check, violations or remaining airwires, and 2 for an unreadable board or invalid arguments.
