# Choosing and checking footprints

Select a component and click **Browse…** beside **Footprint** in the inspector.
For several components, select them together and choose **Browse and assign
footprints** from **Commands**. You can also browse without a selection and
copy a footprint ID for later use.

1. Type part of a library or footprint name. For example, `0805 resistor_smd`
   finds both the standard and hand-soldering versions. All words must match,
   in any order. ASCII case is ignored.
2. **Symbol filter** uses the first selected component's KiCad footprint
   patterns when available. Turn it off to see alternatives. **Match pads**
   compares the actual numbered copper contacts against every selected
   package. You can select an early result or refine the search while the
   remaining candidates load. **Rescan** refreshes the directory index and
   cached matches after a library changes.
3. Scroll over the preview to zoom around the pointer and use **Fit** to reset.
   Hover over a pad to see the corresponding pin, dimensions and position in
   mm. All pads sharing that electrical number light up together. Red marks
   a pad with no corresponding symbol pin. The reported outer dimensions
   include drawing strokes and courtyard lines.
4. Choose **Assign footprint**. RookCAD reopens the file and checks the entire
   selection before editing. A locked unit or incompatible package prevents
   all changes. Undo restores all affected units together.

## Review a sheet

Choose **Check footprint assignments** from **Commands**. The report lists
the first problem for each physical package. **Locate** centres the sheet on
that component. **Choose footprint** opens the browser for the affected
package, then returns to the refreshed report after assignment. **Show all
parts** includes valid assignments so you can also review or replace them.
The report opens on all parts when every package passes.

| Key | Action |
| --- | --- |
| Up / Down, Page Up / Page Down, Home / End | Move through results |
| Enter | Assign the preview or choose a replacement from the report |
| Tab | Switch between the browser and the report |
| Esc | Close |
| L | Locate the selected report row |
| Ctrl+P | Toggle exact pad matching |
| Ctrl+F | Toggle the symbol filter or show all parts in the report |
| Ctrl+R | Rescan |
| Ctrl+A, Ctrl+V | Select or paste search text |
| Ctrl+C | Copy the footprint ID, or the selected search text |
| Ctrl+=, Ctrl+− | Zoom in or out |

On macOS, Command also works in place of Control.

## Library search paths

A footprint ID such as `Resistor_SMD:R_0805_2012Metric` resolves to
`Resistor_SMD.pretty/R_0805_2012Metric.kicad_mod`. The first matching file
wins. RookCAD looks in the following locations in order.

1. `ROOKCAD_FOOTPRINT_PATH`, a list of library roots, individual `.pretty`
   folders or explicit `fp-lib-table` files. Separate entries with a colon on
   macOS and Linux, or a semicolon on Windows.
2. `ROOKCAD_FOOTPRINT_DIR`, `KICAD10_FOOTPRINT_DIR`,
   `KICAD9_FOOTPRINT_DIR`, `KICAD8_FOOTPRINT_DIR` and `KISYSMOD`.
3. Standard KiCad application locations on macOS, common Linux system,
   Flatpak and Snap paths, and KiCad 10 under Windows Program Files.

For a project-specific table and an extra library in a shell, run

```sh
export ROOKCAD_FOOTPRINT_PATH="$PWD/fp-lib-table:$PWD/hardware/Connectors.pretty"
./rookcad
```

Local KiCad table entries retain their nicknames. Relative paths and
`${KIPRJMOD}` resolve beside the table. The KiCad footprint directory
variables above are supported, with installed libraries as a fallback.
Disabled entries, unsupported variables and remote plugins are skipped.
Opening a sheet alone never executes a library plugin or searches a
project-local table. Configure the same paths for the GUI and automated
checks to keep resolution consistent.

## Command line

```sh
./rookcad --footprints '0805 resistor_smd'
./rookcad --footprints '0805' 'Resistor_SMD:R_* Capacitor_SMD:C_*'
./rookcad --footprint Package_TO_SOT_SMD:SOT-223-3_TabPin2 regulator.svg
./rookcad --check examples/supply.rooksch
```

The optional second search argument contains space-separated glob
alternatives. A pattern without a library prefix matches only the footprint
name. Quote globs to keep the shell from expanding them. Omitting the SVG
path prints package metadata. SVG output requires a new file.

With libraries available, the sheet check and KiCad handoff reject missing,
unreadable and incompatible assignments. A library-free command-line run
reports that pad checks were skipped and can still run electrical checks.
BOM export works independently.

## Interpreting a match

Each distinct numbered copper pad must correspond to a symbol pin and
vice versa. Numbers are compared literally, including letters and leading
zeros. Duplicate pads with the same number count once. For example, the
SOT-223 package above has four physical pads and three contacts because its
tab and centre lead both use pad 2. Unnumbered pads, non-plated holes and
paste-only pads do not participate. Multi-unit symbols use the union of
their pins and share one assignment. Parts excluded from the board are
skipped.

A match establishes numbering only. Check polarity, package dimensions,
pitch, manufacturer pin functions and the datasheet before layout. The
2D preview approximates graphics and custom pads. It omits text, 3D models,
zones and manufacturing-specific clearances. Use a PCB editor for fabrication
review. RookCAD reads the local files and stores their IDs in the schematic.
It leaves the library files unchanged.

KiCad documents the [footprint file format](https://dev-docs.kicad.org/en/file-formats/sexpr-footprint/)
and [pad and drawing syntax](https://dev-docs.kicad.org/en/file-formats/sexpr-intro/).
