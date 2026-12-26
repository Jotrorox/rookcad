# Editing a sheet

Open **Commands** with **Mod+K** and start typing an action name. Mod means Command on macOS or Control. The palette shows current shortcut assignments. A opens the quick symbol list and Shift+A opens the library browser. Use the arrow keys to choose a row, Enter to invoke the command and Escape to return to the canvas.

## Finding and navigating

- **Find and replace** (Mod+F) searches the active sheet as you type. Click **Search in** to cycle between all text, references, values, net labels, notes, footprints, manufacturer part numbers and custom field values. **Whole field** requires an exact match. **Case** enables case-sensitive comparison. The default comparison folds ASCII letters and preserves UTF-8.
- Enter or double-click jumps to the selected object. F3 and Shift+F3 continue the last search on the canvas. **Select matches** respects selection filters.
- Tab moves to **Replace with**. Enter replaces matches in the current item and its package, and Mod+Enter replaces across the sheet. All-text replacements leave designators intact. Choose **Reference** explicitly to edit them. A replacement that would create a duplicate reference, an empty label or an oversized field fails as a whole.
- **Net navigator** (Mod+Shift+F) lists pin connections grouped by electrical net, including unnamed and wire-only nets. Search by label, reference, pin name or reference with a pin number such as `C1.1`. Highlight centers the selected pin. Use F6 and Shift+F6 on the canvas to step through terminals. **Select net wires** selects wire segments on the same electrical net. The navigator waits for the current connectivity analysis before showing results.
- Alt+Left and Alt+Right move through jump history. Mod+Shift+1 through Mod+Shift+4 store four views of this sheet. Mod+1 through Mod+4 return to those views. Views survive zoom and window size changes. Opening a different sheet clears the bookmarks.

## Editing the component table

**Edit component properties table** (Mod+T) shows one row per physical package. All units of that package receive the same edit. **Selected only** includes packages with at least one selected unit. Filter packages by their text fields and click column headers to sort.

1. Click a cell or use the arrow keys. Type to replace its contents, or press F2 to edit the current value. The editor below the grid shows the entire value. Escape discards an unfinished cell.
2. Enter applies one cell. Tab applies it and moves across columns. **Fill column** or Mod+Enter writes that value to every row in the current filtered list. Clearing a named custom field removes it. To change the custom column, edit **Custom field name** above the grid.
3. Click the checkboxes to control DNP, exclusion from the bill of materials, or exclusion from the PCB. For pasted flags use `Yes`, `No`, `1`, `0`, `true` or `false`.
4. Mod+C copies one cell. **Copy rows** or Mod+Shift+C copies the visible result set in display order, with tabs between columns and no header row. Paste a rectangular block with Mod+V starting in the selected cell. LF and CRLF rows are accepted. Clipboard matrices are limited to 8 MiB and cells must be single-line text.

Each paste, fill or replacement is one undo step. Invalid data, a duplicate reference or a paste that overflows the table leaves the sheet unchanged. A reference can be a number or a full designator with the existing prefix. Swapping two references in a single paste is valid.

**Annotate and renumber references** previews only the references that would change. Pick a starting number for each prefix and a reading order. Left to right visits rows from top to bottom. Top to bottom visits columns from left to right. Locked packages and packages outside a selected-only operation reserve their numbers. Apply numbering commits the preview in one undo step.

## Selection and arrangement

**Selection filters** controls components, wires, labels and ports, power symbols, notes and locked items. Click a category or press Space on its row. The filter applies to clicks, cycling, box selection, lasso and Mod+A. Electrical snapping remains available on filtered objects. **Lasso selection** uses a freehand loop. Hold Shift to extend the current selection.

**Select similar symbols or net wires** matches a symbol's kind and reference prefix or selects the wires of a net. **Select matching value and footprint** also checks those two properties. Mod+G groups selected symbols. Mod+Shift+G ungroups them. Mod+L locks or unlocks positions. Locked symbols can still have their properties edited.

R rotates selected symbols and wires around the active symbol or a selected wire end. **Mirror** flips left to right and **Mirror vertically** flips top to bottom. Wires between moving anchors follow the selection, and connections to stationary branches get new leads.

Use the alignment commands on two or more symbols and distribution on three or more. Attached wires follow the symbols. Mod+D duplicates a selection. **Create rectangular array** (Mod+Shift+D) uses signed offsets in snap-grid steps. Counts include the source cell. Each copy receives new component identities, references and group identities. Copies of the same label name remain electrically connected. Use a different label name if the circuits must be independent.

Drag a wire segment to slide it perpendicular to its direction. Drag near a free end or a bend to reposition it. **Add wire jog** and **Add opposite wire jog** offset a section of a selected wire by two grid steps in either direction. Choose the middle segment and run **Remove wire jog** to restore a straight path. **Flip wire bend** switches an isolated elbow to the opposite corner. Pins and branches constrain which bends can move. Connected moves are checked against the original pin connectivity. Escape cancels an active drag or pending check. F4 repeats the most recent repeatable tool, arrangement or duplicate operation.

## Preferences

Open **Keyboard shortcuts and preferences**. Search by command name or key, select a row and press Enter. Press a letter, digit or F1 through F12, optionally with Mod and Shift. Choosing a key already assigned swaps the bindings. File, clipboard, history and command-palette shortcuts are reserved.

Changes take effect in the running editor immediately. **Save preferences** writes shortcuts and selection filters together to `~/.rookcad/editor.json`. Interactive launches read that file. **Reset shortcuts** restores the built-in keys, and **Enable all** restores the default selection filters. Save again to persist a reset.
