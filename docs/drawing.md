# Drawing tools

Open **Drawing tools** beside the sheet name or choose **Commands → Drawing
tools**. A drawing is an editable object on the schematic. It has no pins
and contributes no nets, ERC contacts, packages or board footprints.
Crossing an arrow with a wire leaves the wire intact.

## Place and edit

Choose a tool, set the color and dimensions, then choose **Draw on sheet**.
For a quick start, search for **Draw arrow** or another individual shape
in Commands. The pointer shows a preview and measurements in millimetres.

| Tool | Points to choose |
| --- | --- |
| Line, arrow | Start and end. Shift constrains the direction to 45° increments. |
| Polyline | Under **Line**, toggle **Shape**. Click the corners and press Enter to finish. Click the first point to close the path. |
| Rectangle | Opposite corners. Hold Shift to draw a square. |
| Circle | Center and any point on the circumference. |
| Arc | Start, a point on the curve, then the end. Use three distinct points away from a straight line. |
| Text | Alignment point, initially the center. Enter adds a line. Ctrl+Enter or Cmd+Enter starts placement. |
| Text box | Two corners. The text scales down as needed to fit the box. |
| Table | Edit the [table](#drawing-tables), then choose the upper-left corner. |
| Image | Center of a full-color image or upper-left corner of a monochrome trace. |
| Rule area | Draw opposite corners or toggle **Shape** to draw a polygon. Press Enter to close a polygon of at least three corners. |
| Class flag | Choose **Nets** to [assign signals](hierarchy.md#place-a-net-class-flag) or **Components** to [group physical packages](hierarchy.md#component-classes). |

Press **Tab** while drawing to adjust the pen. **Backspace** retracts a
point. **Esc** or right-click cancels a placement. Turn on **Repeat
placement** to draw several objects with the same settings. Click the
stroke of a hollow shape to select it. You can still select circuit
components inside its border.

A polyline or polygon is one object with up to 8192 points. The editor
keeps the original corners when you restyle or resize it. Scaling uses
the first corner as its origin. A rule area can apply both net and
component classes when flags are on its border. An ordinary rectangle has no electrical effect.

To enter an exact size, edit the offsets or toggle **Set size on the
canvas** to **Use exact dimensions**. The second point and arc point are
offsets from the first point. Either direction can be negative. A circle
uses the distance from the center to the end offset as its radius. For a
5 mm radius use 5 and 0.

Double-click an existing drawing or select it and choose **Edit drawing
properties**. Change the local dimensions, text, pen color, width, dash
pattern, fill or image pitch, then choose **Apply changes**. The original
orientation, group and identity stay intact. Changes participate in Undo
and Redo. Unlock locked objects first. Edit generated project graphics
through the project navigator.

- Colors use six hexadecimal RGB digits. The palette provides common inks.
- Use a width from 0.01 to 2.55 mm. The canvas rounds to 0.01 mm for
  display. PDF and SVG preserve the specified width.
- Line styles include solid, dashed, dotted and dash-dot. Open **Paint**
  for a rectangle, circle, polyline or text box. Choose a separate fill
  color, match the border, or leave the interior hollow. Turning off the
  border of a shape leaves its fill visible. A text box can also have
  neither. A filled polyline connects the last point to the first for the
  interior. The outline only follows the segments you placed.
- Text size ranges from 0.01 to 20 mm. Each drawing supports 32 explicit
  lines and 2048 UTF-8 bytes overall. Free notes allow 256 bytes per line.
  Text boxes wrap long paragraphs and keep your original line breaks for
  editing, search, replacement and KiCad export. Resize the box to reflow
  the text. Paste a tabbed table or press Ctrl+Tab to insert a tab. Tabs
  advance to the next multiple of eight characters. Aligned columns and
  template lines shrink to fit the box. Text stays readable
  when a shape rotates through a half turn. PDF and SVG expand variables
  such as `${PROJECT}`, `${VARIANT}` and `${PAGE}` in notes and text boxes.
  The editor keeps the source expressions for future releases.

### Set assembly rules for an area

Choose **Rule area** and enable any combination of **DNP**, **No BOM**,
**No PCB** and **No simulation**. A class flag is optional. These controls
also appear when you reopen an existing rectangle or polygon.

The editor tests the polygon against the symbol's bounding rectangle,
including the contact ends of pins, stroke width and visible reference and
value. Touching a boundary counts. Moving a field can therefore move a
component into or out of a rule area. Text width is estimated, so check
parts close to an edge after changing typography or importing a drawing.

- Rules from overlapping areas accumulate with the component's own settings.
  Moving an area away leaves direct settings intact.
- All gates share the result. The sheet inspector considers the open
  drawing. The project table and project exports also consider gates on
  other sheets in the same package.
- An amber line below a button or checkbox indicates an area assignment.
  The control edits the direct setting. Double-click the boundary to
  change its rules. A cross through the symbol indicates DNP.

Try the [optional pull-up](../examples/drawing/assembly.json). The board
keeps the R1 footprint. The parts list and default simulation omit R1.
R2 and J1 remain unchanged.

```sh
out=$(mktemp -d)
build/rookcad --import-kicad examples/exchange/divider.kicad_sch "$out/base.rooksch"
build/rookcad --draw "$out/base.rooksch" "$out/option.rooksch" examples/drawing/assembly.json
build/rookcad --netlist "$out/option.rooksch" "$out/option.json"
build/rookcad --capture "$out/parts.png" table "$out/option.rooksch"
```

### Align and style text

Select **Text** or **Text box**, then open **Text style**. Click the
horizontal and vertical alignment buttons to cycle forward. Shift-click
cycles backward. Alignment determines the anchor of a free note and the
position inside a box. Rotating or mirroring the box moves its margins with it.

- Use **Bold** and **Italic**, or press Ctrl+B and Ctrl+I while typing.
  On macOS, use Cmd+B and Cmd+I. These apply to the entire annotation.
- Set **Text color** independently of **Border color**. **Match border**
  links the two again.
- Enter a single margin for all four edges, or four numbers separated by
  spaces in left, top, right, bottom order. Values are in millimetres.
  **Auto margins** restores padding based on text size.
- **Font width** sets horizontal scaling. Zero follows the text height.
  **Font name for KiCad** and **Thickness** are preserved for interchange.
  RookCAD uses its own screen and publication fonts. A named external font
  can change line lengths in KiCad.
- **Exclude from simulation** or **Skip simulation** keeps the note out of
  the [analysis setup](simulation.md). The note still appears on the sheet.

Return to **Content** to edit the wording and dimensions. Applying the
dialog records all changes as one undo step. Esc exits a focused field
first, then cancels the dialog.

## Drawing tables

Use **Drawing tools → Table** for pin assignments, power sequencing,
revision notes or a test-point list. These cells are printed on the page.
To edit part records across sheets, use the
[project component table](hierarchy.md#project-component-table).

Start with a blank grid or choose **Import CSV**. Type directly in a cell
to replace it. Double-click or press **F2** to continue editing the current
value. The text area below the grid shows the entire raw value. A long
value can be clipped in the grid. **Fit cells** sizes the rows and columns
using the expanded text. A cell can hold 2048 UTF-8 bytes and 32 lines.

| Gesture | Result |
| --- | --- |
| Click and drag, or Shift + arrow | Select a rectangle. Click a heading for a whole row or column. |
| Tab or Enter | Move to the next visible cell across or down. Shift+Tab goes back. |
| Shift+Enter while editing | Insert a line break. Ctrl+Tab or Cmd+Tab inserts a tab. |
| Drag a heading separator | Change a width or height. The Cell panel also accepts exact mm values. |
| + Row or + Column | Insert after the selection. Hold Shift to insert before it. |
| Merge or Split | Join the selection under the top-left value or restore its covered cells. |
| Delete or Backspace | Clear the visible values in the selection and keep the formatting. |
| Ctrl/Cmd+C, X, V | Copy, cut or paste a rectangle. In a text field these operate on the selected text. |
| Ctrl/Cmd+Z or Shift+Ctrl/Cmd+Z | Undo or redo draft changes. The editor keeps up to 128 actions or 16,384 changed cells. |
| Esc | Cancel the current text edit first, then close the draft. |
| Ctrl/Cmd+Enter | Start placing the table, or apply the changes to the selected table. |

**Cell** changes the selected range's emphasis, alignment, orientation,
letter height and colors. **Text** controls margins, font name and stroke
dimensions. **Lines** controls the outer border, rule under the first row
and interior separators. A zero pen width uses the default. Click the
upper-left corner of the grid to select everything. The first placement
point is the table's upper-left corner before rotation. The sheet's undo
command reverses an entire placement or edit.

### References and spreadsheets

Rows and columns are numbered from zero. The first cell is **A0**.
Use `${ROW}`, `${COL}` or `${ADDR}` to display the current location.
`${CELL(2,1)}` displays the contents of **B2**. References use coordinates
even after inserting or removing a row. The viewer leaves unresolved or
circular references visible. Other document variables can expand during
[publishing](publishing.md).

Drop a CSV on the open table, or press Ctrl/Cmd+O. This replaces the draft
with a new grid and can be undone. Ctrl/Cmd+S exports a new CSV. A CSV
holds raw cell text, with blank entries under merged cells. Keep the
native sheet for styles, dimensions, spans and covered text. Clipboard
ranges use tabs. Both formats accept quoted values, double quotes escaped
by doubling them, embedded newlines and a UTF-8 byte order mark. Export
prefixes possible spreadsheet formulas and leading apostrophes with a
single apostrophe. RookCAD removes this escape on import.

Paste can expand the table from one cell, repeat one row or column across
the selection, or fill a selection with one value. A nonempty value
landing under a merge in a multi-cell paste cancels the paste. Use up to
256 rows or columns, 4096 cells total and 8 MiB per CSV or clipboard
range. The sheet's geometry and file-size limits still apply.

## Place an image

Choose **Drawing tools → Image** or drop a PNG, JPEG, BMP or PPM onto the
window. **Full color** and **Trace ink** show two ways to place the same
source. Switch between them before placement. RookCAD reads the file once,
so moving or changing it later has no effect on the drawing.

**Full color** embeds the PNG with its transparency. Other formats are
converted to PNG. Enter either width or height in millimetres. The other
dimension follows the source proportions. The initial size uses the PNG
resolution when present and otherwise assumes 300 pixels per inch. Choose
**Place on sheet**, press **R** to rotate or **X** to mirror, then click
the center. Wires and symbols stay visible and selectable over the image.

Double-click to resize it or choose **Replace image…**. Replacement keeps
the center, width, rotation, mirror and group. Other copies keep the original
image. Undo restores the previous version. The canvas can scale a preview
down to 2048 pixels per side. The document and exports keep the full pixel
dimensions.

The input file and embedded PNG can each use up to 16 MiB. The image can
have up to 4096 pixels per side and 8,388,608 pixels in total. PPM accepts
P3 or P6 with a maximum sample value from 1 to 255.

### Trace a logo or diagram

Choose **Trace ink**. Adjust **Threshold** to choose how much of the image
becomes ink. Toggle **Dark pixels** to **Light pixels** to trace a light
mark on a dark background. Transparent areas contribute no ink. The
preview updates as you adjust the threshold.

Pixel pitch controls physical scale. The default 0.254 mm gives 25.4 mm
for a 100-pixel-wide source. Images are reduced proportionally to fit
160 × 160 samples before tracing.

RookCAD embeds the result as monochrome linework. Recolor and resize
the embedded object at any time. To change the trace threshold after
placement, import the source again. Use a simple high-contrast image for
the clearest result. The sample [tower mark](../examples/drawing/rook.ppm)
is an editable P3 pixmap.

## Add a set of graphics from JSON

Run these commands from the repository root with the built executable.

```sh
build/rookcad --draw --demo annotated.rooksch examples/drawing/annotations.json
build/rookcad --pdf annotated.rooksch annotated.pdf
build/rookcad --svg annotated.rooksch annotated.svg
build/rookcad --kicad annotated.rooksch annotated.kicad_sch
```

The [sample plan](../examples/drawing/annotations.json) adds an embedded
logo, grouped callouts, a leader and a dashed boundary around the indicator.
Replace `--demo` with a saved sheet or `--blank` for an empty page.
Each operation requires a new output path. A malformed object or missing
image aborts the plan without writing a partial schematic.

```json
[
  { "kind": "arc", "at": [0, 0], "through": [5, -4], "end": [10, 0],
    "width": 0.2, "color": "#287E7A", "style": "dash_dot" },
  { "kind": "text_box", "at": [0, 2], "end": [20, 10],
    "text": "Sensor input\nChannel A", "size": 1.65 }
]
```

Use a JSON array with 1 to 4096 elements and a file size up to 4 MiB.
Every object needs a `kind` and an `at` point. Plan coordinates are
**absolute** pairs in millimetres relative to the native sheet origin.
Positive X goes right and positive Y goes down. Unknown, repeated and
null properties are rejected.

| Property | Meaning |
| --- | --- |
| `kind` | `line`, `arrow`, `rectangle`, `circle`, `arc`, `text`, `text_box`, `table`, `image`, `bitmap`, `polyline`, `rule_area`, `net_class` or `component_class` |
| `end` | Second absolute point for two-point shapes, arcs and rectangular rule areas. |
| `vertices` | Absolute points after `at` for a polyline or polygonal rule area. Omit `end`. |
| `dnp`, `exclude_bom`, `exclude_board`, `exclude_sim` | Boolean exclusions on a `rule_area`. Omit a setting or set it to false to leave it to the component and other areas. |
| `shape`, `stem`, `hidden` | A `net_class` or `component_class` flag requires a class name in `text`. Choose `dot`, `diamond`, `circle` or `rectangle`, a positive stem length in mm and whether to hide the name. |
| `through` | Absolute point on the arc, required for arcs only. |
| `text`, `size` | Text and text boxes require text. The optional size is in mm. |
| `align`, `valign` | Horizontal `left`, `center` or `right` and vertical `top`, `center` or `bottom`. Both default to `center`. |
| `bold`, `italic`, `exclude_sim` | Boolean settings for text and text boxes. Each defaults to false. |
| `font_width`, `thickness`, `face` | Font width and KiCad stroke thickness in mm from 0 to 20. A zero value selects the default. The optional KiCad font name accepts up to 128 UTF-8 bytes. |
| `text_color`, `margins` | For text boxes, a separate `#RRGGBB` text color and an array of four nonnegative mm values in left, top, right, bottom order. |
| `width` | Full image width, bitmap pixel pitch or stroke width in mm. Omit for plain text. |
| `style` | `solid`, `dashed`, `dotted` or `dash_dot` on stroked paths and boxes. |
| `color`, `fill` | Use a `#RRGGBB` pen color except on full-color images. Rectangles, circles, polylines and text boxes accept a Boolean fill. |
| `fill_color`, `outline` | An optional `#RRGGBB` interior color enables fill. Use `"outline": false` for a borderless shape. Choose a different text color for a filled text box. |
| `image`, `threshold`, `invert` | Both `image` and `bitmap` require a path relative to the plan or an absolute path. Only `bitmap` accepts a threshold from 1 to 255 (default 128) and inversion (default false). |
| `group`, `locked` | Equal positive group numbers create one group within the plan. Locking is optional and defaults to false. |

Save this plan next to the [sample pixmap](../examples/drawing/rook.ppm)
to compare full color with a recolored trace at the same physical size.

```json
[
  { "kind": "image", "at": [-7, 0], "image": "rook.ppm", "width": 9 },
  { "kind": "bitmap", "at": [2.5, -5], "image": "rook.ppm", "width": 1, "color": "#208C74" }
]
```

To try a component class, import the divider and apply the example
[drawing plan](../examples/drawing/classes.json) in a new directory.

```sh
work=$(mktemp -d)
./rookcad --import-kicad examples/exchange/divider.kicad_sch "$work/base.rooksch"
./rookcad --draw "$work/base.rooksch" "$work/grouped.rooksch" examples/drawing/classes.json
./rookcad --netlist "$work/grouped.rooksch" "$work/netlist.json"
```

Open `grouped.rooksch` and move a resistor across the border. The
`Sensor divider` class initially covers R1 and R2. J1 stays outside.

The following plan adds a polygonal rule area and a
leader. Grouping keeps the class flag and border together. Define
`Signal` in the project before running project checks.

```json
[
  { "kind": "rule_area", "at": [5, 1], "vertices": [[10, 1], [9, 6], [5, 4]],
    "group": 2 },
  { "kind": "net_class", "at": [5, 1], "text": "Signal", "shape": "diamond",
    "stem": 3, "group": 2 },
  { "kind": "polyline", "at": [0, 1.5], "vertices": [[2, 3], [4, 2.1]] }
]
```

### Generate a table

The [power sequence plan](../examples/drawing/rails.json) imports a
[CSV](../examples/drawing/rails.csv), merges its heading and styles the
nominal voltage and test point columns.

```sh
build/rookcad --draw --blank rails.rooksch examples/drawing/rails.json
build/rookcad --capture rails.png drawing-table rails.rooksch
build/rookcad --kicad rails.rooksch rails.kicad_sch
```

A table requires either a `csv` path or a rectangular `cells` array.
Paths resolve relative to the plan. Arrays include every position, even
those hidden under a span. A cell can be a string or an object with
`text`, positive `columns` and `rows` for its span, and text box formatting.
Use `vertical` for rotated text and `fill_color` for a cell background.

```json
[
  {
    "kind": "table", "at": [5, 12],
    "widths": [24, 28], "heights": [7, 6, 6],
    "cells": [
      [{"text": "Supply rails", "columns": 2, "align": "center"}, ""],
      ["Digital", "3.30 V"],
      ["Analog", "${CELL(1,1)}"]
    ],
    "styles": [
      {"range": [1, 1, 1, 2], "align": "right", "text_color": "#287E7A"}
    ]
  }
]
```

`styles` applies formatting in order. Each `range` is an inclusive
`[left column, top row, right column, bottom row]`. Use `"merge": true`
to combine that rectangle. Widths and heights are in mm and default to
25.4 and 5.08 respectively. Cells default to 1.27 mm lettering, left
aligned, vertically centered and bold in the first row. The switches
`outer`, `header`, `row_lines` and `column_lines` default to true. Each
of `border` and `dividers` accepts a pen with optional `color`, `width`
and `style`.

## Interchange

[Publishing](publishing.md) preserves the same geometry in PDF, SVG and
the page preview. PDF and SVG embed full-color images, preserve alpha and
use grayscale in monochrome mode. They draw solid fills and traces as vector
shapes, keeping the result sharp at print resolution. Filled contours
use the even-odd rule. PDF and SVG place fills behind the circuit and
omit text box backgrounds in monochrome mode. KiCad export uses
native graphic lines, polylines, rectangles, circles, arcs, text, text
boxes, tables, rule areas, directive labels and images. An exported image has
its rotation and reflection applied to the pixels. Arrowheads and bitmap
runs become separate polylines. Keep the native sheet to retain editable
arrow and trace objects.
