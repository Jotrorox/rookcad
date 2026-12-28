# Synchronize a schematic and PCB

RookCAD reads a sheet (`.rooksch`) or project (`.rookpro`) and a board
(`.rookpcb`) directly. The built-in footprint catalog covers the supplied
examples. Project libraries take precedence for custom parts. KiCad is
optional for interchange.

## Create and inspect a layout

1. Assign a compatible footprint to each physical part. Save project edits
   so the review sees the current version of every instance.
2. On macOS choose **PCB → Create Layout…**. The command palette also
   offers **Create PCB from assigned footprints** and **Create PCB from
   project**. Review the placements and pad assignments. The first board
   needs all footprints selected and no unresolved conflicts.
3. Save a new `.rookpcb`. The layout opens with staged footprints and nets.
   Arrange the components, draw the board outline, route and run the board
   checks before fabrication.
4. To revise a saved layout, choose **PCB → Review and Sync Changes…**,
   or drop a PCB onto a populated schematic. Dropping it onto an empty
   sheet opens the board.

A new board inherits the project’s net classes, including assignments
through bus aliases, sheet markers and repeated sheet instances. An
explicit assignment takes precedence over a wildcard unless the project
uses class priority order. A pair stays linked even if it inherits its gap.
The router applies track width, pair width and pair gap subject to the
applicable minimums. For example, the controller’s 0.16 mm USB gap becomes 0.18 mm
to satisfy the USB class clearance. Later synchronization preserves the
board’s [design rules](pcb-rules.md). It does not reapply the original
project settings over local changes.

## Trace a selection

Select a symbol before opening its saved board with **File → Open PCB
Layout…**. RookCAD focuses the matching footprint. Where available, it
uses the symbol UUID and instance path, so renamed and repeated parts
remain distinguishable.

In **Cross-probe**, type a reference, footprint, PCB UUID or net to
filter the list. Click a pad or use **Left** and **Right** to cycle pads.
**Edit layout** opens that footprint and pad in the editor. **Locate
schematic** or **Enter** focuses the corresponding symbol and terminal.
**Tab** switches between the placement and related changes.

From a PCB opened over a schematic or project, select a footprint or pad
and choose **PCB → Show Selection in Schematic**. Use **Ctrl/Command +
Shift + F** to locate the selection or **Ctrl/Command + Shift + R** to
review changes. Save pending board edits before switching. Project navigation opens the correct instance of
a repeated sheet. Board-only footprints and unassigned mechanical pads
have no matching schematic terminal.

## Review and resolve differences

A native board with differences opens in **Resolve**. Every row starts
at **Skip**. The table shows the two actual values. Press **F1** for
full values and an explanation of any blocked change. In that view, click
an eligible value to use it and click again to clear the choice. A
**Repair?** row stays skipped until you explicitly select its repair.

| Choice | Result |
| --- | --- |
| **Use sheet** | Copies the schematic value to the new PCB. |
| **Use PCB** | Copies the PCB value into the open sheet or a new project manifest. |
| **Relink** | Replaces a stale symbol link at the same unique reference after verifying all numbered pads. |
| **Board only** | Keeps an extra footprint and its copper, clears the stale link and excludes the footprint from later matching. |
| **Skip** | Leaves both sides alone. |
| **Manual** | Requires an edit outside this review. Read **Details** for guidance. |

Click a row or press **Enter** to cycle through its allowed choices.
**Left** selects the schematic value and **Right** selects the PCB
value when available. **F2** returns to **Resolve** from a directional
review. Filtering keeps decisions on hidden rows. **Clear all** resets
every choice. Confirm the totals in **Apply choices** before saving.

**Update PCB** and **Update schematic** or **Update project** select
eligible changes in a single direction. Structural repairs are available
only through explicit choices. Review again after a repair to compare the
newly linked pads and properties.

The review checks for changed source data before applying the selection.
It blocks duplicate designators, incompatible assignments, ambiguous
connectivity, routed net splits and incomplete generated-net renames.
A PCB footprint change needs real matching pad geometry. A name change
alone cannot replace its shape.

Board updates create new files. A standalone schematic update makes one
undo step and leaves saving to the editor. Project updates write instance
overrides to a new manifest and keep the original sheets unchanged.
Mixed project updates verify both proposed edits before writing. If the
final PCB write fails after the manifest was created, the error identifies
the saved project copy. Open the resulting project and board together to
review remaining differences.

## Command line

These commands work with the bundled example and no external application.

```sh
rookcad --create-pcb examples/hierarchy/blocks.rookpro blocks.rookpcb
rookcad --cross-probe examples/hierarchy/blocks.rookpro blocks.rookpcb R201.1
rookcad --eco examples/hierarchy/blocks.rookpro blocks.rookpcb
```

After changing the sheet or board, use the row numbers from a fresh
`--eco` report. The following examples assume those rows are eligible.

```sh
rookcad --apply-eco design.rooksch layout.rookpcb updated.rookpcb --only 1,4
rookcad --back-annotate design.rooksch layout.rookpcb updated.rooksch --only 2
rookcad --resolve-pcb design.rooksch layout.rookpcb repaired.rookpcb --only 3
```

`--resolve-pcb` requires explicit **Relink** or **Board only** row numbers.
The other two commands can omit `--only` when the review has no conflicts.
Use a new `.rookpro` destination for project back-annotation. The commands
also accept a single `.kicad_sch` or a `.kicad_pcb` for interchange.
