# Choosing and checking footprints

The [built-in parts](libraries.md) cover the included examples. You can
also add project-specific packages and optional external libraries.
Use the [footprint editor](footprint-editor.md) to draw a new package or
choose **Edit copy** in the browser to start from supported geometry.

Select a component and click **Browse…** beside **Footprint** in the inspector.
For several components, select them together and choose **Browse and assign
footprints** from **Commands**. You can also browse without a selection and
copy a footprint ID for later use.

1. Type part of a library or footprint name. For example, `0805 resistor_smd`
   finds the included 0805 resistor. All words must match,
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
4. Choose **Assign footprint**. RookCAD reloads the package and checks the entire
   selection before editing. A locked unit or incompatible package prevents
   all changes. Undo restores all affected units together.

## Review a sheet

Choose **Check footprint assignments** from **Commands**. The report lists
the first problem for each physical package. **Locate** centres the sheet on
that component. **Choose footprint** opens the browser for the affected
package, then returns to the refreshed report after assignment. **Show all
parts** includes valid assignments so you can also review or replace them.
The report opens on all parts when every package passes.

For a batch change, tick the boxes beside the components and choose
**Choose for group**. For example, select two connectors to give them the
same replacement footprint. **Select all** includes the entire filtered
report, even rows below the fold. **Clear**, **Rescan**, and changing the
report filter clear those checkboxes. Verify the selected count in the
header before assigning.

| Key | Action |
| --- | --- |
| Up / Down, Page Up / Page Down, Home / End | Move through results |
| Enter | Assign the preview or choose a replacement from the report |
| Tab | Switch between the browser and the report |
| Esc | Close |
| L | Locate the selected report row |
| Space | Tick or untick a report row |
| Ctrl+A in the report | Select all listed packages or clear the current group |
| Ctrl+M in the browser | Open the pad mapper |
| Ctrl+P | Toggle exact pad matching |
| Ctrl+F | Toggle the symbol filter or show all parts in the report |
| Ctrl+R | Rescan |
| Ctrl+A, Ctrl+V | Select or paste search text |
| Ctrl+C | Copy the footprint ID, or the selected search text |
| Ctrl+=, Ctrl+− | Zoom in or out |

On macOS, Command also works in place of Control.

## Map pins to different pad numbers

If a connector has pins `1` and `2` but the footprint uses `A2` and `A10`,
make a renumbered copy. This also works for a reversed connector pinout.

1. Select the components, open the browser and choose the source footprint.
   Turn off **Match pads** if different numbers hide it. Click **Map pads…**.
2. Select a symbol pin on the left and click its physical pad on the right.
   The preview always displays the original pad numbers. Changing two
   assigned endpoints swaps them. Linking a free pin to an occupied pad
   leaves its old owner open. **Unlink** clears one connection. For custom
   pads, click the drawn copper or the anchor. All shapes belonging to the
   same contact highlight together.
3. **Reset** links identical numbers. **By order** pairs the two lists in
   natural order, so `A2` precedes `A10`. **Reverse** pairs pins in ascending
   order with pads in descending order. These commands do not infer polarity
   or orientation. Check the pin names and manufacturer drawing.
4. Click **Copy name** to replace the suggested name. Use up to 128 ASCII
   letters, digits or `_ + - .` characters, with no leading or trailing dot.
   Resolve all open pins, then choose **Save copy + assign**. **Library**
   discards the draft and returns to the previous search.

Use Up and Down for pins, Left and Right for source pads, Space to link,
Delete to unlink, Tab for the next open pin and Ctrl+R to reset. Press N
to edit the copy name. Enter finishes name editing, then Enter saves.
Esc leaves the name field or returns to the browser. When front and back
pads overlap, move the pointer off the preview and use Left, Right and
Space to select the intended source number.

The mapper requires equal counts of distinct pins and electrical contacts,
up to 4,096. All selected packages must use the same set of pin numbers.
Pads sharing a number move together. Holes, paste apertures, copper geometry,
graphics and model references are preserved. A source change during editing,
a net tie, board-specific pad connection data or a name conflict prevents
saving. The original library file is never overwritten.

RookCAD creates a new `RookCAD_Mapped:Name` footprint in
`~/.rookcad/RookCAD_Mapped.pretty`. Set `ROOKCAD_MAPPED_FOOTPRINT_DIR` to
choose a different output directory. Undo restores all previous assignments
together and keeps the reusable library copy. The `--bundle` command
includes the referenced copies and a project-local `fp-lib-table` for KiCad.

Both `--bundle` and `--project-bundle` collect used footprints from the
project directory. Each distinct module is copied once, under its library
nickname. KiCad project import also carries these modules into the new
directory. Other modules, system libraries and external 3D models stay in
their original locations. A mapped copy is included even when it lives in
the configured mapping directory.

## Library search paths

A footprint ID such as `Resistor_SMD:R_0805_2012Metric` can refer to a built-in
part or to a file named `Resistor_SMD.pretty/R_0805_2012Metric.kicad_mod`.
RookCAD uses the first match in the following order.

1. The project directory, then the active sheet or PCB directory. Each
   directory's `fp-lib-table` supplies aliases first, followed by its
   `.pretty` folders. Only local directories inside that tree participate
   automatically. Symlinked tables and module files are skipped.
2. `ROOKCAD_FOOTPRINT_PATH`, a list of library roots, individual `.pretty`
   folders or explicit `fp-lib-table` files. Separate entries with a colon on
   macOS and Linux, or a semicolon on Windows.
3. The mapped-copy directory above, under the nickname `RookCAD_Mapped`.
4. `ROOKCAD_FOOTPRINT_DIR`, `KICAD10_FOOTPRINT_DIR`,
   `KICAD9_FOOTPRINT_DIR`, `KICAD8_FOOTPRINT_DIR` and `KISYSMOD`.
5. The built-in footprint library.
6. Standard KiCad application locations on macOS, common Linux system,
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
To use an alias that points outside the project, configure the table
explicitly in `ROOKCAD_FOOTPRINT_PATH`. The browser, automatic pad checks,
publishing, KiCad handoff and PCB review use the same search order. The
mapper refuses to create a copy whose ID is already available.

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

The sheet check and KiCad handoff reject missing, unreadable and incompatible
assignments. The built-in library enables pad checks on a fresh installation.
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
2D browser preview shows the default pad face and approximates curved
graphics. It omits text, 3D models, zones and manufacturing-specific
clearances. Inspect [custom pads and layer-specific pad stacks](pad-stacks.md)
on each active copper layer before fabrication. RookCAD stores footprint IDs in the schematic. Share any custom
libraries with everyone editing the project.

KiCad documents the [footprint file format](https://dev-docs.kicad.org/en/file-formats/sexpr-footprint/)
and [pad and drawing syntax](https://dev-docs.kicad.org/en/file-formats/sexpr-intro/).
