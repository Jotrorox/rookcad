# Using and drawing schematic symbols

Open **Commands** with Cmd+K on macOS or Ctrl+K elsewhere. In this guide,
**Cmd** also means Ctrl on other platforms.

## Find a library symbol

Press **A** to search the sidebar. Click the star beside a built-in or
library symbol to add it to **Favorites**. **Recent** lists the last 24
distinct symbols you placed, newest first. Cancelling placement leaves the
list unchanged. Use Tab in the sidebar search to cycle through **All**,
**Favorites** and **Recent**. The search applies to the current list.

Click **More…** in the sidebar or press **Shift+A** for the full library
browser, including the [built-in RookCAD library](libraries.md). Click the
magnifying glass beside a library result to preview that specific part.
Clicking the name places single-unit symbols directly. The browser lists
include only symbols from the loaded libraries. Cmd+D toggles the star
on the selected result. RookCAD saves up to 64 favorites and the recent
list in `~/.rookcad/symbols.json`. Symbols are identified by library
nickname and symbol name. If a custom library is unavailable, its entries
reappear when you load it again.

Searches accept abbreviations of at least three characters in order.
Try `rstr` for Resistor in the sidebar or `stm405` for STM32F405 in
the library browser. Literal matches appear first in the library browser.

1. Choose **Browse symbol libraries**. Type a few words from the library,
   symbol name, description, keywords or footprint. Try `RookCAD USB` or
   `SPI flash`. Results appear as each library finishes indexing.
2. Select a result with Up and Down. Use Left and Right for the unit and
   Cmd+Left or Cmd+Right for the body style. Check the preview and pin count.
   Click **Footprint** or press Cmd+P to inspect the default package. Scroll
   to zoom, drag to pan and click **Fit** to reset the view. Choose **Symbol**
   or press Cmd+P again to return to the drawing. If the package is missing
   or unassigned you can still place the symbol and assign a footprint later.
3. Press Enter to place the selected unit or Cmd+E to edit the library symbol.
   To change an existing part, select it on the sheet and choose **Compare and
   update selected symbol**. Review the pin changes before applying them.
4. For a multifunction pin, choose **Select alternate pin functions** on the
   placed component. Select a pin and step through its alternatives with Left
   and Right. Each alternative has its own name, electrical type and shape.

Use **Load custom symbol library or table** for a local `.rooksym` file.
You can also drop a library onto the schematic. The browser accepts
`.kicad_sym` and `sym-lib-table` files for interchange. Choose
**Refresh symbol libraries** after editing library files outside RookCAD.
The browser checks a library's size and modification time when loading the
selected drawing. A stale preview cannot be opened for editing.

RookCAD looks in `ROOKCAD_SYMBOL_PATH` first. Supply a list of library files,
directories or tables separated by `:` on Unix or `;` on Windows. The first
registration of a nickname wins. Directories are scanned one level deep.
When a directory contains both `Gates.rooksym` and `Gates.kicad_sym`, the
browser uses `Gates.rooksym`. Open the other file directly to use that copy.
RookCAD then checks `ROOKCAD_SYMBOL_DIR`, the built-in `RookCAD` library,
KiCad's `KICAD10_SYMBOL_DIR`,
`KICAD9_SYMBOL_DIR`, `KICAD8_SYMBOL_DIR` and `KICAD_SYMBOL_DIR`, followed by
common installation directories. Enabled KiCad entries in a library table can
use relative paths, `${KIPRJMOD}` and configured KiCad symbol directory variables.

## Edit a drawing

Choose **Symbol editor** for a new design or to resume a draft after placement.
**Open symbol library** loads the complete component, including other
units and drawing styles. **Edit selected symbol** starts with a copy of the
selected component and any other cached units of the same package on the
sheet. Open the source library when you need unplaced units or alternate
drawings that were never placed.

| Task | Control |
| --- | --- |
| Select, drag or edit | V, then click or drag. Alt-click selects a single segment of a joined path. E or F2 opens an editable field. |
| Add pins | P, then click the electrical connection point. The lead faces the body. R rotates the pending pin. |
| Draw a line or box | L or B, then click two points. Hold Shift on the second click to continue a line. |
| Draw a circle or arc | C for centre and edge. A for start, intermediate point and end. |
| Add text | T, click the anchor, type the label and press Enter. |
| Move or transform a selection | Arrows move by one snap step, Shift+arrows by ten. R rotates, X mirrors, D duplicates and Delete removes. |
| Change view | G cycles snap steps. F or Home fits the drawing. Wheel zooms at the pointer. Pan with a trackpad or middle drag. |
| Undo or redo | Cmd+Z and Cmd+Shift+Z. Drawing edits have their own history. |
| Finish an action | Enter commits a field. Tab and Shift+Tab move between fields. Escape cancels the current field, drag or drawing tool before clearing a selection. |

On the **Symbol** tab, **Pin gap mm** sets the distance from the pin end to
its name. Enter a positive distance in millimetres, `0` for names along the
leads, or `Auto` for the default spacing. This setting applies to all units.
The drawing renders KiCad overbars such as `~{RESET}`, subscripts such as
`IO_{3}` and superscripts such as `A^{2}`. The names stay intact when
edited or exported to a library.

Click a pin in the table to inspect its number, name, electrical type,
shape, visibility, angle, length and anchor. Double-click a number or name
to edit it. Shift-click selects a consecutive range. Cmd+A selects every pin.
Use **Align**, **2.54 mm pitch** or **Renumber** for a range. Check the
resulting numbers against the package footprint. Use **Alternates** to add,
select and remove alternate functions.

The symbol inspector controls the name, reference prefix, value, footprint,
description, datasheet and extra properties. Write a custom property as
`Manufacturer = Example`. To rename one, edit the name before the equals
sign. To delete it, clear the whole field and press Enter. Set **In BOM**,
**On board** and **No sim** independently. These defaults apply to new
placements. Updating a symbol keeps the flags of existing packages.
For a power symbol, **Global** controls its scope. Pin name and number
visibility apply to the entire component.

Use **[** and **]** to switch units. The **+** beside **Unit** copies the
current unit's artwork for each style and leaves its new pin table empty.
The **+** beside **Body style** copies the current drawing style and pins
for every unit. Click **Body style** to cycle through them. Edits to one
drawing stay local to its unit and style. Component properties are shared.
Undo removes a newly added unit or style in one action.

## Build a symbol from a spreadsheet

Choose **Build symbol from pin CSV** or **Build symbol from clipboard CSV**.
The builder creates a rectangular body for each unit. A minimal file needs
only a `number` column. This example creates two gates with shared supply
pins and an alternate input function.

```csv
number,name,type,side,unit,shape,alternate_of
1,A,input,L,1,line,
2,Y,output,R,1,inverted,
3,B,input,L,2,line,
4,Z,output,R,2,inverted,
5,VDD,power_in,T,0,line,
6,GND,power_in,B,0,line,
,CLK,input,,1,clock,1
```

The parser accepts UTF-8 comma, semicolon or tab separated tables, including
quoted cells. Header names ignore ASCII case. Keep pad numbers as text in a
spreadsheet so it retains leading zeroes. A complete table uses these columns.

| Column | Meaning |
| --- | --- |
| `number` | Physical pad identifier, unique within a unit. A stacked group such as `"[1,2,4-6]"` expands to coincident pads. |
| `name` | Display name. Use `~` for an unnamed pin. |
| `type` | `passive`, `input`, `output`, `power_in`, `power_out`, `bidirectional`, `tri_state`, `open_collector`, `open_emitter`, `unspecified`, `free` or `no_connect`. |
| `side` | L, R, T or B. Omit for alternating left and right. Row order controls spacing at 2.54 mm pitch. |
| `unit` | One-based unit number. Use zero for a common pin on all units. |
| `x_mm`, `y_mm` | Optional pair of explicit anchor coordinates in millimetres. Positive X goes right and positive Y goes down from the symbol origin. |
| `length_mm` | Lead length in millimetres. |
| `shape` | `line`, `inverted`, `clock`, `inverted_clock`, `input_low`, `clock_low`, `output_low`, `edge_clock_high` or `non_logic`. |
| `hidden` | Use yes or no, true or false, or 1 or 0. |
| `alternate_of` | On a function row, leave `number` empty and put the primary pad number here. Supply a function name unique on that pin, a type and an optional shape. |

Inside the editor, **Copy** or Cmd+C copies the current unit as a table.
**Export** or Cmd+E writes the same table to disk. **Import** or Cmd+I and
**Paste** or Cmd+V replace the current unit's pin list while preserving its
drawing. On a new, untouched symbol, the starter rectangle automatically
resizes to fit the first imported table. Include every pin you want to keep.
Missing columns retain existing attributes for matching pad numbers. Supplying `side` without coordinates
requests automatic placement. Cmd+Shift+I or Cmd+Shift+V builds a new
component and sizes its body to fit. A malformed table leaves the current
drawing intact and reports the failing row.

## Save or use the result

- **Save** writes all units and styles. New libraries default to `.rooksym`.
  RookCAD identifies the native format by its `(rookcad_symbol_lib (version 1) …)`
  root and rejects unknown versions. Existing libraries keep their format.
  **Save as** can create a library or add to an existing one. Changing the
  symbol name keeps the old definition. RookCAD asks before replacing another
  definition with a matching name. If the file changed on disk, reopen it or
  save to a new location.
- To share the active design on macOS, choose **KiCad → Export Symbol Library…**
  and select a new `.kicad_sym` file. The editor keeps its current library,
  unsaved changes and undo history. On any platform, use **Save as** with
  a `.kicad_sym` filename to switch the editor to that file.
- **Place copy** starts placing the displayed unit on the sheet and keeps the
  draft available through **Symbol editor**. **Apply** updates the original
  selection if its identity and connections are still compatible. Neither
  action saves the library. Existing placed copies keep their embedded data
  until you explicitly update them.
- **Done** closes the editor. Save library changes first if you need to keep
  them. Closing a dirty draft asks before discarding it.

A library update preserves unrelated entries. A properties-only edit keeps
the original drawing records. When possible, unchanged drawing primitives,
property positioning and pin styling survive an in-place drawing edit. New
or modified outlines are saved as native rectangles, circles or arcs when
they can be reconstructed exactly. Other paths are saved as polylines. The
editor displays outlines and basic text and does not reproduce every KiCad
fill or font setting.
Updating an inherited symbol's drawing in place is disabled to keep its
parent relationship intact. Use a new name or a new library to save an
independent drawing. Each saved unit needs unique, nonempty pin numbers.
Check legacy symbols against their datasheets before correcting ambiguous
pin numbers. You can repair several missing or duplicate numbers one at a
time. Saving stays disabled until every number is valid. The editor
supports up to 4,096 unit and style combinations. A custom property name
can use up to 64 UTF-8 bytes and its value up to 512. The browser still
indexes neighboring symbols if one definition exceeds those bounds.

## Command line

These examples assume `rookcad` is on the executable search path. The file
`gates.csv` can contain the example table above. Commands that write files
require new destination paths.

```sh
rookcad --symbols "SPI flash"
rookcad --symbol RookCAD:STM32F405RGTx
rookcad --symbol-pins RookCAD:W25Q32JVSS pins.csv
rookcad --build-symbol gates.csv Gates U Local.rooksym
rookcad --symbols "Gate" ./Local.rooksym
ROOKCAD_SYMBOL_PATH=./Local.rooksym rookcad --place-symbol - gates.rooksch Local:Gates 50.8 25.4 1 1
ROOKCAD_SYMBOL_PATH=./Local.rooksym rookcad --update-symbol gates.rooksch revised.rooksch U1 Local:Gates 1 1
```

The optional last two numbers select unit and style, starting at 1.
Placement coordinates are in millimetres. A dash in place of an input
schematic starts an empty sheet. Pin coordinates printed by `--symbol`
are integer nanometres.

For interchange, use a new `.kicad_sym` output filename with `--build-symbol`.
See KiCad's [symbol library file format](https://dev-docs.kicad.org/en/file-formats/sexpr-symbol-lib/)
and [S-expression conventions](https://dev-docs.kicad.org/en/file-formats/sexpr-intro/)
for details of the exchange format.
