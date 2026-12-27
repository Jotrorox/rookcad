# Editing a sheet

Open **Commands** with **Mod+K** and start typing an action name. Mod means Command on macOS or Control. The palette shows current shortcut assignments. A opens the quick symbol list and Shift+A opens the library browser. Use the arrow keys to choose a row, Enter to invoke the command and Escape to return to the canvas.

## Finding and navigating

- **Find and replace** (Mod+F) searches the active sheet as you type. Click **Search in** to cycle between all text, references, values, net labels, notes, footprints, manufacturer part numbers and custom field values. **Whole field** requires an exact match. **Case** enables case-sensitive comparison. The default comparison folds ASCII letters and preserves UTF-8.
- **Notes** includes drawing text and text boxes. Whole-field matching on multiline drawings compares each line separately. Generated sheet and bus captions and contacts remain searchable. Edit those labels in the hierarchy. A locked drawing that needs a text change blocks the batch until you unlock it.
- Enter or double-click jumps to the selected object. F3 and Shift+F3 continue the last search on the canvas. **Select matches** respects selection filters.
- Tab moves to **Replace with**. Enter replaces matches in the current item and its package, and Mod+Enter replaces across the sheet. All-text replacements leave designators intact. Choose **Reference** explicitly to edit them. A replacement that would create a duplicate reference, an empty label or an oversized field fails as a whole.
- **Net navigator** (Mod+Shift+F) lists pin connections grouped by electrical net, including unnamed and wire-only nets. Search by label, reference, pin name or reference with a pin number such as `C1.1`. Highlight centers the selected pin. Use F6 and Shift+F6 on the canvas to step through terminals. **Select net wires** selects wire segments on the same electrical net. The navigator waits for the current connectivity analysis before showing results.
- Alt+Left and Alt+Right move through jump history. Mod+Shift+1 through Mod+Shift+4 store four views of this sheet. Mod+1 through Mod+4 return to those views. Views survive zoom and window size changes. Opening a different sheet clears the bookmarks.

**Project navigator** (Mod+Shift+P) opens the hierarchy. Mod+Shift+H probes a highlighted net across the open project. Use H on a pin or wire to highlight before probing.

## Editing the component table

For properties across a multi-sheet design, open the [project component table](hierarchy.md#project-component-table) from the project navigator. The drawing table below edits the source shared by every instance.

**Edit component properties table** (Mod+T) shows one row per physical package. All units of that package receive the same edit. **Selected only** includes packages with at least one selected unit. Filter packages by their text fields and click column headers to sort.

1. Click a cell or use the arrow keys. Type to replace its contents, or press F2 to edit the current value. The editor below the grid shows the entire value. Escape discards an unfinished cell.
2. Enter applies one cell. Tab applies it and moves across columns. **Fill column** or Mod+Enter writes that value to every row in the current filtered list. Clearing a named custom field removes it. To change the custom column, edit **Custom field name** above the grid or choose **Fields…**. The picker searches names used by the filtered packages, shows usage counts and a sample value, and preserves the current row. **Use typed name** selects a new column. No property is added until a value is entered. The editor supports 256 fields per component, with names up to 64 bytes and values up to 512 bytes. Search and paste include all stored fields.
3. Click the checkboxes to control DNP, exclusion from the bill of materials, exclusion from the PCB or exclusion from simulation. **No sim** is the last column after the named field so previous eight-column pastes still work. An amber underline marks a [rule area](drawing.md#set-assembly-rules-for-an-area) assignment. The checkbox, copy and paste use the direct setting. For pasted flags use `Yes`, `No`, `1`, `0`, `true` or `false`.
4. Mod+C copies one cell. **Copy rows** or Mod+Shift+C copies the visible result set in display order, with tabs between columns and no header row. Paste a rectangular block with Mod+V starting in the selected cell. LF and CRLF rows are accepted. Clipboard matrices are limited to 8 MiB and cells must be single-line text.

Each paste, fill or replacement is one undo step. Invalid data, a duplicate reference or a paste that overflows the table leaves the sheet unchanged. A reference can be a number or a full designator with the existing prefix. Swapping two references in a single paste is valid.

**Annotate and renumber references** previews only the references that would change. Pick a starting number for each prefix and a reading order. Left to right visits rows from top to bottom. Top to bottom visits columns from left to right. Locked packages and packages outside a selected-only operation reserve their numbers. Apply numbering commits the preview in one undo step.

## Selection and arrangement

Point at a component to highlight its body. At overview zoom a callout
shows the reference and value. Zoom in and point at a field to underline
the text that a drag or double-click will target.

Right-click a symbol, a wire or empty space for actions at that location. Use the arrow keys and Enter to choose an action, or Escape to dismiss the menu. Drag with the right button to pan. During wiring or a move, right-click still cancels the gesture.

Corner marks show the selected component. Rings mark a selected wire's endpoints. The floating toolbar at the bottom of the canvas changes with the selection. For multiple symbols, **Align X** puts centers in one column and **Align Y** puts them in one row. Dashed guides show exact alignment with nearby component centers while placing or dragging. They leave the snap grid and grab point unchanged.

Choose **Edit** or double-click the component to change its value. Use **Apply** or Enter to save the edit and **Cancel** or Escape to discard it. An invalid entry stays open for correction. Tab applies the current field and moves to the next.

**Selection filters** controls components, wires, labels and ports, power symbols, notes, drawings and locked items. Click a category or press Space on its row. The filter applies to clicks, cycling, box selection, lasso and Mod+A. Electrical snapping remains available on filtered objects. **Lasso selection** uses a freehand loop. Hold Shift to extend the current selection.

**Select similar symbols or net wires** matches a symbol's kind, reference prefix and library ID. On drawings it matches the shape type. On a wire it selects the wires of that net. **Select matching value and footprint** also checks those two properties. Mod+G groups selected symbols. Mod+Shift+G ungroups them. Mod+L locks or unlocks positions. Locked symbols can still have their properties edited.

R rotates selected symbols and wires around the active symbol or a selected wire end. **Mirror** flips left to right and **Mirror vertically** flips top to bottom. Wires between moving anchors follow the selection. In a saved group, bends along the paths between members rotate and mirror with them. Connections to stationary branches get new leads.

Use the alignment commands on two or more symbols and distribution on three or more. Attached wires follow the symbols. Mod+D duplicates a selection. **Create rectangular array** (Mod+Shift+D) uses signed offsets in snap-grid steps. Counts include the source cell. Each copy receives new component identities, references and group identities. Copies of the same label name remain electrically connected. Use a different label name if the circuits must be independent.

## Wiring and connected moves

Press **W** to draw a wire and **Shift+Space** to change its angle. The status bar shows **Wire 90°**, **Wire 45°** or **Wire free**. Space swaps the order of the two legs of a bend. In free mode each click adds one straight segment. A route can mix all three modes. Backspace removes the last click and Enter finishes the route as a single undo step. **Cycle wire routing angle** also appears in Commands and can be bound to a shortcut. Save preferences to keep the current mode for future sessions.

In 90° mode the preview tries both elbows, short detours and then a path between multiple obstacles. A near-horizontal or near-vertical wire snaps to its starting axis within six logical pixels. A red preview means you should add a waypoint or change the angle. Backspace removes the entire last section, including automatic turns. The 45° and free modes follow your explicit geometry.

Before adding a segment, press **Tab** to cycle between a single wire, a parallel pair, a bus trunk and a bus entry. **Shift+Tab** flips the side of a pair. Each pair, trunk or entry takes two clicks and one undo step. See [Routing wires and buses](routing.md) for examples and limits.

- End a wire on a single conductor to make a T. The green dot previews the contact. Crossing two interiors keeps them insulated. At a red crossing, right-click to cancel wiring, then right-click the crossing and choose **Join crossing**. Use **Separate crossing** to reverse it.
- Place a two-pin symbol with both terminals on one continuous wire to insert it in series. Both pins can snap to a straight off-grid wire up to six logical pixels away, limited to half a grid step. Two green rings preview the cut. The editor leaves the conductor intact and rejects insertion across an intervening branch or label. Undo restores the original wire in one step.
- A red ring during a connected drag warns about possible pin contact with another net. The full connectivity check runs on drop. Moving several components together carries unbranched wire runs between their pins, including bends.

Drag a wire segment to slide it perpendicular to its direction. Drag near a free end or a bend to reposition it. **Add wire jog** and **Add opposite wire jog** offset a section of a selected wire by two grid steps in either direction. An angled jog needs two distinct interior points on the nanometre grid. Choose the middle segment and run **Remove wire jog** to restore a straight path. **Flip wire bend** switches an isolated elbow to the opposite corner. Pins and branches constrain which bends can move. Connected moves are checked against the original pin connectivity. Escape cancels an active drag or pending check. F4 repeats the most recent repeatable tool, arrangement or duplicate operation. This includes drawing lines, arrows, shapes, text and text boxes.

When you drag a single component, the nearest free right-angle bend on each lead slides with its pin. The wire straightens when the pin lines up again. A detour that matches the automatic route can straighten once the obstacle clears. Bends at labels, other pins and branches stay fixed.

## Placing component fields

The placement preview tries to keep the new reference and value together
in clear space around the symbol. It checks nearby components, captions
and wires. Existing parts and manually positioned fields stay in place.
If every position is blocked, the original field positions are retained.
Repeat placement calculates the spacing again for each new component.

New net labels prefer horizontal text and try other directions to avoid
nearby objects. The first value edit checks the new text's width. Press
**R** while placing to choose a direction and keep it through that edit.

At a readable zoom, drag any visible field separately from its component.
The initial grab point stays under the pointer. Double-click to edit the
text, including custom fields on later inspector pages. Moving a field
affects only that symbol unit. Escape cancels a drag.

Select a component and open **Field appearance** in the inspector or the
command palette. The same button appears under **Fields** on the custom
properties page. Each unit can have its own layout for Reference, Value,
Footprint, MPN and every named custom field.

1. Find a property by name or value. Use the arrows to browse and Space
   to toggle visibility when the list has focus. Hiding a property keeps
   its value in the parts list and netlist.
2. Choose **Show name** to include the field name. Set emphasis, lettering
   dimensions, RGB color and alignment. The preview marks the alignment
   anchor with a circle. **Rotate with symbol** preserves the current
   appearance and follows later symbol rotations and mirrors. Vertical
   text reads from bottom to top.
3. For precise placement enter both offsets in mm, measured right and down
   from the symbol origin. **Auto** clears both. **Keep position on Arrange**
   protects a reference or value from automatic rearrangement.
4. **Apply** or Enter commits all edited rows in one undo step. **Apply and
   move** also starts placement at the next canvas click. Placing a hidden
   field makes it visible. **Reset field** restores that row's defaults.
   Escape dismisses an invalid input first, then closes without applying.

The inspector's **Move** and **Hide** shortcuts still work on the reference
and value. **Reset** there restores their default positions and visibility.
**Auto arrange component fields** moves visible references and values near
their components while avoiding surrounding text, wires and shapes where
possible. Extra properties, protected fields and locked components stay
in place. With no selection the command arranges the whole sheet.

For a new copy with arranged positions, use

```sh
./rookcad --arrange-fields examples/supply.rooksch arranged.rooksch
./rookcad --capture "$PWD/pin.png" sheet examples/controller/f405.rooksch U1.44
```

The optional capture target is a component reference or a reference and pad number. Omitting it fits the sheet. Append `fields` and an optional property name after a reference to inspect its field appearance. The [example batch edit](managed.md#field-appearance-in-a-script) exercises the same settings.

## Transferring a selection

Mod+C copies the current selection to the system clipboard as a marked native sheet. Mod+V pastes a copied selection into the current sheet, including library definitions and pin overrides. The upper-left anchor moves to the cursor. Copies get fresh references, package IDs and group IDs. Mod+X verifies the complete clipboard write before removing the copied items.

A group copy includes the wire paths between its members. Use Mod+Shift+C to include connecting wires between ungrouped symbols too. Dangling branches stay behind unless explicitly selected. A shared net name alone never pulls in a distant wire.

The system clipboard accepts marked selections up to 32 MiB. Mod+Shift+V pastes the editor's last local copy even if the system clipboard has changed or the selection was too large. Clipboard copies are single sheets. To move a multi-sheet design use project export.

## Preferences

Open **Keyboard shortcuts and preferences**. Search by command name or key, select a row and press Enter. Available actions include symbol and footprint tools, drawing, project navigation, ERC review, simulation and publishing. Press a letter, digit or F1 through F12, optionally with Mod and Shift. Choosing a key already assigned swaps the bindings. File, clipboard, history and command-palette shortcuts are reserved.

**Canvas theme and grid preferences** (F8) offers Min Dark, Blueprint, High contrast and Paper themes. Choose dots, lines, crosses or a hidden grid. The major grid cycles through 2, 5 and 10 steps. Stroke weight changes the display of symbols and wires. Drawing objects retain their own stroke colors and widths. The panel and inspector chrome keep their dark background.

Enter a snap spacing in millimetres, precise to one nanometre, or cycle through presets with **Next preset**. Apply changes the current sheet's grid and the session's display settings. Existing objects stay in place. Undo restores the previous sheet grid. Save defaults also records the chosen spacing for new sheets. Escape discards unapplied changes.

Keyboard and filter changes take effect immediately. **Save preferences** writes shortcuts, selection filters, canvas settings and the default grid together to `~/.rookcad/editor.json`. Interactive launches read that file. **Reset shortcuts** restores the built-in keys, and **Enable all** restores the default selection filters. Save again to persist a reset.
