# PCB graphics

Open a [layout](pcb.md), then choose **Graphics** or press **A**. On macOS, **PCB → Board Graphics…** opens the same tools. The inspector switches to drawing controls. All distances are in millimetres.

Try the [Signal Link example](../examples/layout/board-graphics.rookpcb). Drag the middle handle of the 24 mm dimension to move its line. Select the rook below the resistors to edit individual corners. The blue arcs and mirrored revision label print on the back of the board.

## Place a graphic

Use **L** or the layer button to cycle through front silkscreen, back silkscreen and **Dwgs.User**. The layout is viewed from above. Back labels are mirrored so they read correctly from below. **G** changes the snap grid and **W** cycles stroke widths. Choose the fill button for a solid or hollow shape.

| Key | Tool | Placement |
| --- | --- | --- |
| 1 | Pick | Select existing board artwork. |
| 2 | Line | Click the two ends. |
| 3 | Box | Click opposite corners. |
| 4 | Circle | Click the centre, then the rim. |
| 5 | Polygon | Click 3 to 128 corners. Press Enter or click the first corner to close. |
| 6 | Text | Type the label, press Enter, then click its centre. |
| 7 | Dim | Click both points to measure, then click to position the dimension line. |
| 8 | Arc | Click the start, a point on the curve and the end. |
| 9 | Logo | Click opposite corners to size the rook or an imported SVG. |

Use **Backspace** to retract a point. **Escape** or right-click cancels the gesture. Each completed shape becomes selected and adds one undo step. Choose **Done** to return to the ordinary layout tools.

## Edit, duplicate and delete

Drag a selected graphic by a stroke or by its filled interior. Drag a square handle to move one point. The middle handle of a dimension moves its line, while changing either endpoint recalculates the measured distance. Dimensions always use **Dwgs.User** and display two decimal places. They measure their own endpoints and do not follow a moved footprint.

Use **T** to turn the selection by 90°, **Duplicate** to create an offset copy or **Delete** to remove it. Select a label and click its text field to replace the text. **Enter** applies it and **Escape** restores the original. The height and stroke buttons change lettering size. Labels support up to 96 letters, digits, spaces and the symbols `- _ + / . = ( ) :`. The built-in stroke font prints letters in uppercase.

## Use your own logo

Open the [two-sided example board](../examples/layout/compound-logo.rookpcb) to see a [wordmark](../examples/layout/compound-logo.svg) on the front and a [rook](../assets/rookcad.svg) on the back. The two letters O are hollow. The small dot in the tower is a separate island of ink.

1. Choose **Logo** or **Pick** with no selection, then **Import SVG…**. You can also paste SVG source as plain text with **Cmd+V** or **Ctrl+V** in Graphics. Pasting into an active label field inserts text instead.
2. Choose a layer. Click opposite corners to fit the visible artwork to a rectangle. Reverse the order along either axis to reflect it. For lettering on the back, click from right to left so the text reads correctly from below.
3. Click any filled part with **Pick**. Drag the selection to move it, pull a corner to resize it, or drag past the opposite corner to mirror it. **T**, **L**, **Duplicate**, **Delete** and undo operate on the whole mark. Simple filled outlines with up to 128 vertices stay editable point by point.

By default **All ink** includes visible fills and strokes, including white. To make a hole, use a mask, use a compound path with `fill-rule="evenodd"` or reverse the inner contour under the default nonzero rule. Try pasting this ring with a square island in the middle.

```svg
<svg>
  <path fill-rule="evenodd" d="M0 0H20V20H0Z M3 3H17V17H3Z"/>
  <rect x="8" y="8" width="4" height="4"/>
</svg>
```

### Select printable ink

After importing, click **All ink** before placing the first corner. Cycle through dark ink, light ink and up to eight sampled colours. The adjacent button changes the cutoff. Each resulting graphic goes to one board layer, so a Gerber silkscreen has a single printable ink. Import the same SVG again with the same corners to separate other colours onto another layer.

Try the [PULSE example](../examples/layout/ink-separation.svg). **All ink** prints the masked waveform and lettering together. At the default 50% tone threshold, **Dark ink** selects the word and **Light ink** selects the gradient tile.

| Selection | What becomes ink |
| --- | --- |
| All ink | Pixels at or above the alpha cutoff, initially 50% |
| Dark ink | Colours darker than the tone threshold |
| Light ink | Colours at or above the tone threshold |
| Colour swatch | Colours within the RGB tolerance of the swatch. 1% requests an exact match. |

Dark, light and colour modes ignore pixels below 50% opacity. A dark separation can turn a white background into an opening. A gradient can be sliced at different thresholds. The original source stays available while the graphics tool is open. The board stores the resulting polygons. Keep the SVG to change the source lettering or artwork later.

### Supported artwork

Simple paths, rectangles, ellipses, lines, polygons and groups are converted directly. The vector reader handles transforms, winding, dashed lines, dash offsets, caps, joins and non-scaling strokes. It fits the visible geometry to the two corners.

For static artwork with text, embedded CSS, symbols and local references, nested SVGs, gradients, patterns, clips, masks, embedded images or filter effects, RookCAD uses the bundled resvg helper. It renders locally using installed fonts, traces the selected ink and converts it to filled board polygons. These imports and colour separations retain the SVG viewport for registration. Use a `viewBox` and install the intended font before importing text. A substitute font can change letter shapes and spacing.

Artwork stays local. For pasted SVG, use internal `#id` references or embedded image data. When importing a file, you can also reference PNG, JPEG, GIF, WebP or SVG images and symbols from an SVG sheet in the same folder or a subfolder. For example, use `<use href="icons.svg#arrow" width="32" height="32"/>`. Keep these assets beside the SVG until import. Use relative paths without parent directories or symbolic links. Scripts, animations and network resources are excluded.

The renderer samples at 3,072 pixels on the longer side, so check fine features at the intended print size. The input limits are 8 MiB of SVG and 8 MiB of linked assets. One logo can contain up to 65,536 converted edges and 32,768 filled pieces. The board accepts 65,536 graphics in total. Dense textures or many intersections may exhaust the geometry budget sooner.

### Place artwork from the command line

The command takes a saved board, an SVG file, a new output board, then X, Y, width and height in millimetres. Use negative dimensions to mirror. The optional side is `front`, `back` or `drawing`. The selection is `all`, `dark`, `light` or a quoted hex colour. The last argument is a percentage from 1 to 99.

```sh
./rookcad --board-logo examples/layout/signal-link-routed.rookpcb examples/layout/compound-logo.svg brand.rookpcb 107 72 10 2 front all 50
```

## Save and manufacture

Native boards and KiCad copies preserve board-level objects, including circular arcs and aligned dimensions. Compound marks use standard filled polygons in a **RookCAD Logo** group. Keep that group intact to edit the mark as a unit after reopening. Locked objects and other imported groups stay fixed. Unsupported imported styles stay in the source and may have a limited preview.

Front and back silk appear in the assembly view and in the matching [Gerber layers](fabrication.md). The drawing layer is for annotation and stays out of the silk plots. Verify artwork against mask openings, holes and the cut profile in the production preview before ordering.
