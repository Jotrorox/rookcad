# Footprint editor

Open **Schematic → Footprint Editor…** on macOS, or search for **Footprint editor**
in **Commands**. The editor has a separate canvas, snap grid and undo history.
Your schematic and its selection stay open behind it.

Try the [HybridLink example](../examples/footprints/Workshop.pretty/HybridLink.kicad_mod)
with **Open**, by dropping the file into RookCAD or from the command line.

```sh
./rookcad examples/footprints/Workshop.pretty/HybridLink.kicad_mod
```

This example is a geometry exercise. The tapered front contact has no paste
opening. Select the plated hole on the right and click **Stack** to see a
2 mm circular front pad, a 1.5 mm inner pad and an oval back pad. The smaller
hole between them has no plating or contact number.

## Make and assign a two-pad package

1. Select the target resistor in your schematic and open the editor.
   Enter a new **Name**, for example `MyPair`. Use up to 128 ASCII letters,
   digits, underscores, dots, plus or minus signs. A dot cannot be the first
   or last character.
2. Press **P** and click to place the first SMD pad. Set **X** to `-1`,
   **Y** to `0`, **Width** to `1` and **Height** to `1.4`. Enter applies a
   field, Tab advances and Escape cancels the field. All dimensions use mm.
3. Click near X 1 and Y 0 to place the next pad, then adjust the coordinates
   in the inspector. It inherits the previous pad's geometry. RookCAD picks
   the first free positive number. Edit **Contact** for a name such as
   `A1` or to repeat a number on electrically common pads.
4. Press **B** for a box. Click **Drawing layer** to choose **F.Fab**, then
   click opposite corners of the component body. Click **V** and click empty
   space before changing the drawing layer for a new object. Add a larger box
   on **F.CrtYd** for the placement courtyard. Use lines on **F.SilkS** for
   polarity or assembly marks, keeping clear of mask openings.
5. Choose **Save + assign**, available with a schematic selection. RookCAD
   checks the saved file against the selected
   symbols and applies compatible assignments in one schematic undo step.
   A failed check leaves the library file in place. Correct the contact
   numbers or use the [footprint browser](footprints.md) to choose the part
   later. Create a [PCB](pcb.md) to place a copy of the saved geometry.

## Pad shapes and layer stacks

- **Shape** cycles through rectangle, circle, oval and rounded rectangle.
  Editing either dimension of a circle changes the diameter. For rounded
  rectangles the corner ratio multiplies the shorter pad dimension.
- On an **SMD** pad, **Side** switches between front and back. **Mask opening**
  and **Paste** independently enable those layers. Turn paste off for a probe
  contact that should stay bare.
- **Through** adds a plated pad. Change the drill width and height independently
  for a slot. The drill must fit within all copper layers. **Stack** cycles
  through front, inner and back. The inner and back layers inherit the front
  size and shape until edited. **Inherit** removes the active override.
  All inner layers share one setting. The default corner ratio for a rounded
  layer override is 0.25.
- **Hole** adds an unnumbered, non-plated round hole or slot. Its size follows
  the two drill dimensions.
- **Pad polygon** or **A** starts a custom outline on a selected electrical
  pad. Draw around its centre, then press Enter, double-click or click the
  first point again. Use Backspace to remove a corner. Crossing edges are
  rejected. The copper combines the filled polygon with a **rectangular
  anchor** of the pad's width and height. Make the anchor small enough to
  fit the intended shape and large enough for any drill. Drawing again
  replaces the polygon. Cycling **Shape** removes it. A custom polygon on a
  through pad applies to every layer that inherits the front shape.
  A footprint combining custom polygons and layer overrides on the same
  pad cannot currently be flipped on the PCB.

## Controls

| Action | Input |
| --- | --- |
| Place surface pads, plated pads or holes | P, T or H |
| Draw a line, box or circle | L, B or C, then click two points |
| Select and move | V, then click or drag |
| Nudge or move ten grid steps | Arrows or Shift+arrows |
| Edit the selected contact or footprint name | E or F2 |
| Duplicate, rotate 90° or remove | D, R or Delete |
| Cancel the current tool | Escape or right-click |
| Change grid | G |
| Fit, zoom and pan | F or Home, wheel or +/−, middle drag or trackpad scroll |
| Undo and redo | Cmd/Ctrl+Z and Cmd/Ctrl+Shift+Z |
| New, open, save or save as | Cmd/Ctrl+N, O, S or Shift+S |
| Return to the schematic | Done or Cmd/Ctrl+W |

The origin cross marks the footprint placement point. X increases to the
right, Y down. Positive angles rotate counterclockwise. Enter coordinates
with up to six decimal places for off-grid features.

## Files and compatibility

**Save** on a new footprint creates `RookCAD_Mapped:Name` in
`~/.rookcad/RookCAD_Mapped.pretty`. The same
`ROOKCAD_MAPPED_FOOTPRINT_DIR` setting and [search paths](footprints.md#library-search-paths)
apply as for mapped copies. **Save as** creates a new `.kicad_mod` file and
uses its filename as the package name. For a project-local library, save
into a folder such as `Parts.pretty` next to the schematic. Include the
library when sharing the project. Updating a library does not automatically
rewrite packages already embedded in a PCB.

Reopen files saved by this editor to update them in place. A file changed
on disk must be reopened or saved under a new name. **Edit copy** in the
browser works with every built-in footprint. Other compatible modules open
as geometry copies with regenerated reference and value properties.
Check the copied layers and dimensions before assigning. The editor does
not preserve arbitrary third-party metadata, models or manufacturing
settings. Unsupported objects such as net ties, multiple custom primitives,
offset drills or curved drawing paths can prevent opening a copy.

A design supports up to 4,096 pads and graphics, one simple polygon of up
to 128 corners per custom pad and 8,192 edit steps before reopening. Pad
widths and heights range from 0.001 to 500 mm. Drill dimensions range from
0.001 to 200 mm. Keep custom vertices within 500 mm of the pad centre. Check
pitch, pin numbering, paste, mask, drill clearances and the placement origin
against the manufacturer's drawing before fabrication.
