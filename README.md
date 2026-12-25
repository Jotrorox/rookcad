# RookCAD

A native, GPU-rendered, single-sheet schematic editor in [Gyr](https://github.com/Jotrorox/gyr).
Open the [3.3 V example](examples/supply.rooksch), edit its circuit, check
the connections, and export a KiCad project and grouped bill of materials.
The **+** button starts a blank sheet.

## Run

With the Gyr compiler and its bundled libraries in a sibling checkout, run

```sh
../gyr/build/gyr run
../gyr/build/gyr run . -- examples/supply.rooksch
../gyr/build/gyr build --locked -o build/rookcad
```

If Gyr is on your PATH, use `gyr` in place of `../gyr/build/gyr`.
The interactive app needs a GPU. The macOS window uses Metal.
Linux and Windows have been type-checked. Native Vulkan testing is pending.

## Editing

| Action | Input |
| --- | --- |
| Find a command | Cmd/Ctrl + K or **Commands**. Type a search, use the arrows and press Enter. B toggles the sidebar. |
| Navigate | Two-finger scroll or middle drag pans. The wheel or Cmd/Ctrl + two-finger scroll zooms at the pointer. Home fits the sheet. F frames the selection. |
| Place | A opens symbol search. Keys 1–8 pick parts directly. R rotates, X mirrors and P toggles repeated placement. Click to place. |
| Select | V or Escape, then click. Shift-click toggles membership. Drag right to enclose or left to intersect. Tab cycles overlapping objects. Cmd/Ctrl + A selects all. |
| Move | Drag a component or group, or use G and click to drop. M or Alt/Option-drag detaches. Connected moves that change pin connectivity are rejected. |
| Copy | Cmd/Ctrl + C and V copy and paste within RookCAD. Paste places at the pointer with fresh IDs and references. Equal label names join nets, including pasted ones. |
| Properties | Select a part to edit reference, value, footprint and manufacturer part number. Double-click or E edits its value. Hover a long field for its full text. Enter commits. Escape cancels. |
| Wire | W over a pin starts a wire. Otherwise click the start. Click for corners, Space flips the elbow, Backspace retracts. Finish on a target, double-click or press Enter. Escape cancels the draft. A route is one undo step. |
| Connect | J toggles a junction at a crossing. Insulated crossings stay separate. A pin or wire end on one conductor splits it. Q toggles a no-connect on a pin. |
| Annotate | L places a net label. T places a non-electrical text note. Edit a power symbol's value to name its net. Names are case-sensitive. |
| Inspect | H over a pin or wire highlights its net. Orange dots mark open ends. I or the bottom check count opens electrical checks. Click an issue to center its target. |
| Files | Cmd/Ctrl + N, O and S create, open and save. Shift + Cmd/Ctrl + S saves a copy. You can also drop a sheet on the window. |
| History | Cmd/Ctrl + Z undoes. Shift + Cmd/Ctrl + Z redoes. Text fields have their own undo and clipboard operations. |

### Custom ICs and power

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

Choose **Export KiCad project** and give the new directory a name.
Open `RookCAD.kicad_pro` in KiCad 10. Keep the schematic, project library,
`sym-lib-table` and CSV together. Existing destinations are refused.
**Commands** also offers separate schematic and BOM exports. A standalone
schematic embeds the symbols. KiCad can warn about a missing RookCAD
library when the project-local table is absent.

Duplicate references or pin numbers, conflicting net names, connected
no-connects, conflicting output drivers and missing footprint assignments
block schematic export. Warnings cover dangling wires, open pins, undriven
power inputs and empty component values. Native saves allow diagnostics.
The CSV groups by value, footprint and MPN and sorts references naturally.
Only physical parts are included.

These commands run without opening a window. Substitute `--demo` for the
input filename to use the built-in circuit. A successful command exits with
status 0. Check or export failures exit with 1. Unreadable native input exits with 2.

```sh
build/rookcad --check examples/supply.rooksch
build/rookcad --bundle examples/supply.rooksch new-project
build/rookcad --kicad examples/supply.rooksch new-sheet.kicad_sch
build/rookcad --bom examples/supply.rooksch new-bom.csv
```

## Persistence and limits

- Version 1 JSON stores decimal string IDs, integer nanometres, a fixed
  1.27 mm grid and custom pin tables. Built-in shapes follow the format
  version. Version 0 sheets load with unassigned footprints for review.
- Native saves use atomic replacement. A worker validates, encodes and writes
  a committed snapshot. You can keep editing. The orange unsaved indicator
  stays on if you changed the sheet during the write. Closing or switching
  files waits for a pending save. If the worker cannot start, saves run
  synchronously. New native files use private permissions. An existing
  file keeps its permission bits. Before replacement, the writer checks the
  size, timestamp and mode again and refuses to replace a changed file.
- Recovery writes to `~/.rookcad` after two idle seconds or 30 seconds of
  continuous edits. Recovery opens an untitled copy after an interruption.
  Keep a separate backup of important designs.
- Sheets grow as needed up to 65,536 symbols and annotations and 262,144 wire
  segments. Each wire gesture supports 256 sections. The native file limit
  is 128 MiB. Each export file can use up to 240 MiB. Component values and
  notes hold 32 UTF-8 bytes.
- History keeps up to 31 undo steps. It stores changed records and evicts
  whole oldest steps when either record budget fills. A single-part drag
  previews the symbol and stretched leads until you drop it. The editor
  checks the connections before accepting the move.
- Opening, exporting, full rule checks and complex routing still run on the
  main thread. Board layout, KiCad import, hierarchy and simulation are
  outside this editor's scope.

## Development

```sh
../gyr/build/gyr build --locked -o build/rookcad
ROOKCAD_TEST_BIN="$PWD/build/rookcad" ../gyr/build/gyr test
../gyr/build/gyr run --gpu-debug . -- --smoke
../gyr/build/gyr run . -- --dense
../gyr/build/gyr run . -- --stress
../gyr/build/gyr run . -- --benchmark
../gyr/build/gyr run . -- --stress-benchmark
../gyr/build/gyr run . -- --trace
../gyr/build/gyr run --shader-engine spirv . -- --benchmark
```

The [connectivity test](tests/connectivity.gyr) compares 10,000 seeded
edits with a separate graph walk. The [handoff tests](tests/handoff.gyr)
run KiCad ERC and netlist export when `kicad-cli` is on PATH. The macOS
test also checks pad numbers when the stock KiCad footprints are installed.
Physical board updates still need a graphical verification pass.

Use `--dense` to open 2,000 eight-pin ICs, 4,000 labels and 20,000
segments. `--stress` repeats the circuit ten times and connects a branched
supply trunk. These generated sheets are editable.

The smoke replay opens a native window and compares both retained geometry
buffers against a full pack. The [offscreen benchmark](src/benchmark.gyr)
measures picking, camera motion, a connected drag, undo/redo, checks, GPU
completion, native save/load and KiCad export. The longer `--trace` replay
takes about five minutes. See [measurements and remaining tests](docs/performance.md),
the [editor specification](docs/schematic-editor.md) and the
[standalone wire benchmark](bench/wires/README.md).

## License

[MIT](LICENSE)
