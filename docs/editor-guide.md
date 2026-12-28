# RookCAD editor guide

See the [quick start](../README.md) to open the example sheet or build the editor.
Use a release build for large schematics. For high refresh rates, launch
`./rookcad` on a display running at 120 Hz or faster. The editor keeps
display sync enabled and sleeps between events when no work is pending.

## Editing

The header shows the active sheet. An orange dot beside its name means you
have unsaved changes. Hover over a tool on the left to see its name and
shortcut. Project navigation, simulation and canvas preferences are at the
bottom of that toolbar.

Use **Quick place** in the right inspector to add common symbols. Select a
part to see its properties there. The button at the top right toggles the
inspector, leaving more room for the schematic.

| Action | Input |
| --- | --- |
| Find a command | Cmd/Ctrl + K or **Commands**. Type a search, use the arrows and press Enter. B toggles the right inspector. |
| Navigate | Two-finger scroll or middle drag pans. The wheel or Cmd/Ctrl + two-finger scroll zooms at the pointer. Home fits the sheet. F frames the selection. |
| Library | A opens the left sidebar. Search by name, alias or value, including values from this sheet. Click a result or use the arrows and Enter. Escape returns focus to the canvas. |
| Place | Keys 1–8 pick parts directly. R rotates, X mirrors and P toggles repeated placement. Click to place. |
| Select | V or Escape, then click. Shift-click toggles membership. Drag right to enclose or left to intersect. Tab cycles overlapping objects. Cmd/Ctrl + A selects all. |
| Move | Drag a component or group, or use G and click to drop. M or Alt/Option-drag detaches. Red rings mark both sides of each broken physical contact. Escape cancels a pending move. |
| Copy | Cmd/Ctrl + C and V share a RookCAD selection through the system clipboard. Paste places at the pointer with fresh IDs and references. Equal label names join nets, including pasted ones. |
| Properties | Select a part to edit reference, value, footprint and manufacturer part number. Double-click or E edits its value. Click or drag in the text to select. Tab and Shift + Tab commit and move between fields. Enter commits. Escape cancels. |
| Custom fields | Select a physical component and choose **Fields**. Use **+ Add field** for a new property and **−** to remove one. Choose **Back** to return to the standard properties. |
| Grid | Click **Grid** in the status bar or find **Change snap grid** to cycle spacing. Existing geometry stays in place. Undo restores the previous spacing. |
| Wire | W over a pin starts a wire. Otherwise click the start. Shift+Space cycles 90°, 45° and free angles. Click for corners, Space flips the bend, Backspace retracts the last section. Finish on a target, double-click or press Enter. Escape cancels the draft. A route is one undo step. |
| Connect | J toggles a junction at a crossing. Insulated crossings stay separate. A pin or wire end on one conductor splits it. Q toggles a no-connect on a pin. |
| Annotate | L places a net label. T places a non-electrical text note. Edit a power symbol's value to name its net. Names are case-sensitive. |
| Inspect | H over a pin or wire highlights its net. Orange dots mark open ends. I or the bottom check count opens electrical checks. Click an issue to center its target. |
| Files | Click **File** or press Alt/Option + F. Use the arrow keys and Enter to choose an action. Escape closes the menu. Cmd/Ctrl + N, O and S create, open and save. Shift + Cmd/Ctrl + S saves a copy. You can also drop a sheet on the window. |
| History | Cmd/Ctrl + Z undoes. Shift + Cmd/Ctrl + Z redoes. Text fields have their own undo and clipboard operations. |

For wiring and electrical labels, the closest eligible pin within six logical
screen pixels takes priority. Next come wire endpoints, junctions and the
nearest point on a wire, in that order. The grid is the fallback. The status
bar identifies the target. J also finds the exact intersection of two
unjoined wires. At a free angle the nearest possible contact must still
fall exactly on the wire at nanometre resolution. A crossing between
representable coordinates cannot be joined until you move an endpoint
or insert a bend.

Select a label to change **Label scope** in the inspector. Local labels
connect within the sheet, global labels connect across the project, and
hierarchical ports require a parent binding. Use **Direction** for input,
output, bidirectional, tri-state or passive graphics on global labels and
ports. The [project port binding](hierarchy.md) controls electrical checks
and the generated child interface. Changing a label's drawing leaves that
binding in place. Switching back to a local label clears the direction.

Local text sits above its wire. Rotate a label to read along a vertical
wire, then click anywhere on its text to select it. Labels support
`~{RESET}` for an overbar, `IO_{3}` for a subscript and `V^{2}` for a
superscript. The canvas, PDF and SVG draw these marks while the inspector
and netlist keep the original spelling. Every part of a linked caption
in the printed document goes to the same destination.

At overview zoom the names of sheet blocks remain visible. Selecting a
generated sheet contact shows its child sheet, direction and pin name.
Use **Trace project net** to follow it across sheets. When viewing a
drawing on its own, **Open project** loads the project for tracing.
The same commands can be assigned keyboard shortcuts.

Open **Project navigator → Rules** to edit a net class, assignment or
differential pair. Select a row and choose **Show nets** to see which
signals it matches. **Esc** returns to the list. The [project rules
guide](hierarchy.md#rules-and-checks) covers precedence and units.

A worker updates connectivity and rechecks affected nets. **Nets pending**
hides old markers, highlights and check results until the latest revision
is ready. Ordinary edits can continue. For a complex connected move, the
editor waits for the worker to confirm that the same pins remain connected
before adding the move to history. You can pan, zoom or cancel during that
check.

### Component properties

Select a physical component to see its reference, value, footprint and
manufacturer part number in the inspector. Press B to show the inspector if
it is hidden. Choose **Fields** to view custom properties on that instance.

Enter a name and a value separated by the first equals sign, such as
`Tolerance = 1%` or `Supplier code = AB=17`. Enter saves the edit. Escape
cancels it. Tab and Shift + Tab save and step through the list, including
the next page. Use the arrow buttons to browse eight rows at a time, or
press Page Up or Page Down while editing. If the last page is full, the
next page offers **+ Add field** until you reach 256 properties.

Names must be unique on the component regardless of ASCII case. They cannot
contain an equals sign. `Reference`, `Value`, `Footprint`, `MPN` and
`RookCAD_Library` are reserved. Each custom property holds a single line of
text. An empty value is permitted. Removing a property is a separate action.

To edit a named field across several packages, open the
[component table](productivity.md#editing-the-component-table) with
Cmd/Ctrl + T. For catalog part assignments, see [managed components](managed.md).

For multi-unit components, editing the reference, value, footprint or MPN
updates the package. **DNP**, **No BOM**, **No PCB** and **No sim** control
population, parts list, board and simulation inclusion. **No sim** leaves
assembly and purchasing data unchanged. Use the same commands across
a selection. Each command changes all units of each selected package in
one undo step. An amber line under a control shows that a
[rule area](drawing.md#set-assembly-rules-for-an-area) applies that setting.
Edit the area to remove it.

At a readable zoom, drag a visible property separately from its component.
**Field appearance** controls visibility, alignment, rotation, lettering and
position for each field of the selected unit. Double-click any visible
property on the canvas to edit its text. For the reference and value,
the inspector also has **Move** and **Hide** shortcuts. **Reset**
restores default positions and visibility. Use **Auto arrange component
fields** on a selection or clear the selection to arrange the whole sheet.
See [field placement](productivity.md#placing-component-fields).

### Custom ICs and power

Use the [symbol editor](symbols.md) for arbitrary outlines, pin counts,
alternate functions, units, styles and CSV pin tables. For a small two-sided
part you can also use the built-in **Custom IC**.

Place **Custom IC** and select it. Use **+** and **−** above its table to
add or remove the last pin. Click a row and enter four space-separated
fields such as `1 VIN L power_in`. Use a dash for an empty name. Pin numbers
are strings of up to four bytes. Pin names hold nine bytes. Each side
(`L` or `R`) holds four pins. Left rows run downwards and right rows upwards.
Types are `passive`, `input`, `output`, `bidirectional`, `power_in` and
`power_out`. Detach wired pins before changing their positions. The pin
table is stored in the sheet.

Power symbols name nets. On a connector, **External supply** marks both
pins as power sources for ERC. It is enabled for the demo input. Check
the actual component, polarity, pin numbering and package before layout.
Built-in footprint assignments are editable starting points.

## Checks and KiCad handoff

Choose **KiCad → Export Sheet as Project and BOM…** on macOS or **Export KiCad project and BOM** in the command palette elsewhere and give the new
directory a name.
Open `RookCAD.kicad_pro` in KiCad 10. Keep the schematic, project library,
`sym-lib-table` and CSV together. Existing destinations are refused.
**File** also offers separate schematic and BOM exports. A standalone
schematic embeds the symbols. KiCad can warn about a missing RookCAD
library when the project-local table is absent.

Use [electrical rules](electrical-rules.md) to review violations, change
severity levels and exclude individual findings with a reason. Check driver
conflicts, missing footprints and unconnected pins before handoff.
Native saves allow diagnostics. Structural errors can still block export.
For existing designs, see [KiCad import and board review](interchange.md).
The CSV groups by value, footprint and MPN and sorts references naturally.
Only physical parts are included.

These commands run without opening a window. Substitute `--demo` for the
input filename to use the built-in circuit. A successful command exits with
status 0. Check or export failures exit with 1. Unreadable native input exits with 2.

```sh
./rookcad --check examples/supply.rooksch
./rookcad --bundle examples/supply.rooksch new-project
./rookcad --kicad examples/supply.rooksch new-sheet.kicad_sch
./rookcad --bom examples/supply.rooksch new-bom.csv
```

## Persistence and limits

- Version 3 JSON stores decimal string IDs, integer nanometre coordinates,
  the grid, electrical rules, embedded library symbols and instance overrides.
  It also keeps KiCad identities and label positions. Versions 0 through 2
  still load. Version 0 leaves footprints unassigned for review.
  A [project manifest](hierarchy.md) links one or more sheet files.
- The default grid is 1.27 mm. The other presets are 0.635, 0.3175, 0.254,
  0.1, 0.5 and 1 mm. The model accepts integer spacings from 1 nm to
  41,615,360,000 nm. Camera and zoom calculations use double precision.
- A file worker opens, saves, exports and writes recovery snapshots. It keeps
  a committed copy and receives changed records after the initial transfer.
  An edit during open keeps your current sheet. An edit during save leaves
  the unsaved indicator on. Wait for one file operation to finish before
  starting another. Closing waits for pending writes. If a worker cannot
  start, its operations run synchronously.
- Native saves use atomic replacement. New files use private permissions.
  An existing file keeps its permission bits. Before replacement, the writer
  rechecks the size, timestamp and mode and refuses to replace a changed file.
- Recovery writes to `~/.rookcad` after two idle seconds or 30 seconds of
  continuous edits. Recovery opens an untitled copy after an interruption.
  Keep a separate backup of important designs.
- Sheets grow as needed up to 65,536 symbols and annotations and 262,144 wire
  segments. Each wire gesture supports 256 sections. The native file limit
  is 128 MiB. Each export file can use up to 240 MiB. Component values and
  notes hold 192 UTF-8 bytes, footprints 256 bytes and manufacturer part
  numbers 96 bytes. A physical component can store 256 custom fields with
  names up to 64 UTF-8 bytes and values up to 512 UTF-8 bytes. KiCad receives
  these as hidden properties.
- History keeps up to 255 undo steps. It stores changed records and evicts
  whole oldest steps when either record budget fills. A single-part drag
  previews the symbol and stretched leads until you drop it. The editor
  checks the connections before accepting the move.
- Routing, geometry normalization and the initial snapshot copy still use
  the input thread. For circuit analysis, see [simulation](simulation.md).
  Use the [PCB editor](pcb.md) to draw an outline, place footprints, route
  copper, add vias and pour zones. Run **PCB → Check Layout** and review the fabrication plots.

## Testing large sheets

Open the generated working sheet with `./rookcad --dense`. It includes 2,000
eight-pin ICs, 4,000 labels and 20,000 wire segments. Use `./rookcad --stress`
for a sheet ten times as large with a branched supply trunk.

For frame pacing, `--trace-short` runs all six gestures in about 20 seconds.
`--trace` replays five minutes of input at 120 Hz on an offscreen 2560 × 1440
target. Both count late frames against the original schedule, including
wake-up delays. `--trace-window` measures one minute of the same gestures
in a synced native window after five seconds of warmup. Add `--fastest` on
macOS to use the display with the highest advertised refresh rate.
Add `--fullscreen` to test at the full display resolution. Escape stops
the window test.

See the [performance tests](performance.md) for measurements and reproduction
commands.
