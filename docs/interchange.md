# KiCad import, PCB review and cross-probing

RookCAD reads modern KiCad schematic and board files directly. Keep the
originals. The file writers in this guide create new outputs and refuse
existing paths. The independent verification steps use KiCad CLI. The
import and review commands run directly in RookCAD.

## Try a complete review

The [divider](../examples/exchange/divider.kicad_sch) and its
[board](../examples/exchange/divider.kicad_pcb) intentionally disagree. Run
these commands from the repository root with a built `rookcad` executable.

```sh
sample=examples/exchange/divider
work=$(mktemp -d)
./rookcad --import-kicad "$sample.kicad_sch" "$work/divider.rooksch"
./rookcad --eco "$work/divider.rooksch" "$sample.kicad_pcb"
./rookcad --cross-probe "$work/divider.rooksch" "$sample.kicad_pcb" R17.1
```

All three packages match. The engineering change order (ECO) has four rows.

| Row | Target | Schematic | Board |
| --- | --- | --- | --- |
| 1 | Net at R1.2 | /SENSE | /TAP |
| 2 | R1 value | 10k | 12k |
| 3 | Reference on the second resistor | R2 | R17 |
| 4 | Do not populate (DNP) on that resistor | No | Yes |

The PCB path still points to the second resistor's symbol UUID. Probing
`R17.1` therefore locates schematic pin `R2.1` and the pad at 103.8, 50 mm
on the board. The command also accepts the schematic reference, footprint
UUID, linked symbol UUID or full KiCad sheet and symbol path, with an
optional pad suffix. A symbol shared by two imported channels needs the full
path or a unique reference. Sheet positions
are in the native coordinate system. Board coordinates use the PCB origin.

Write one copy with all four schematic changes and another with just the
new value. Running the comparison against the first copy should show zero
changes.

```sh
./rookcad --apply-eco "$work/divider.rooksch" "$sample.kicad_pcb" "$work/divider.kicad_pcb"
./rookcad --eco "$work/divider.rooksch" "$work/divider.kicad_pcb"
./rookcad --apply-eco "$work/divider.rooksch" "$sample.kicad_pcb" "$work/value.kicad_pcb" --only 2
```

To take the board's values instead, back-annotate the original schematic
and write the result into a copy of the original KiCad source.

```sh
./rookcad --back-annotate "$work/divider.rooksch" "$sample.kicad_pcb" "$work/from-board.rooksch"
./rookcad --update-kicad "$work/from-board.rooksch" "$sample.kicad_sch" "$work/from-board.kicad_sch"
./rookcad --eco "$work/from-board.kicad_sch" "$sample.kicad_pcb"
```

`--only 1,4` selects distinct one-based review rows in either direction.
Review the same files immediately before applying. Row numbers belong to
that comparison. A new comparison can assign different numbers after an
edit. The CLI blocks an unqualified apply when a row needs manual review.
A reviewed subset can proceed if the combination passes validation.
No applicable changes means success with no output file.

## Use the editor

1. Drag a `.kicad_sch` onto the editor or choose **KiCad → Import
   Schematic…** on macOS. Review import warnings, then save an editable `.rooksch`
   document. A single-sheet import opens untitled.
2. Select a symbol if you want to start there. Drag a `.kicad_pcb` onto the
   sheet or choose **PCB → Review and Sync Changes…** on macOS. Choose
   **Update PCB** or **Update schematic**. The target column is green.
3. Type to filter. Use Up, Down, Page Up, Page Down, Home and End to navigate.
   Click a row or press Enter to toggle it. A dash means the change is
   unavailable in this direction. **Clear all** and **Select all** affect
   every applicable row, including those hidden by a filter. Check the
   selected count before continuing. Choose **Details** or press F1 to
   inspect the full values, including long custom properties. Esc returns
   to the list.
4. Press Tab or choose **Cross-probe**. Select a footprint or click a pad
   on the board. Matching tracks, vias and pads light up. Use **Fit
   footprint** for dense packages, then Left and Right to cycle pads.
   Search by PCB or schematic reference, footprint, PCB net or footprint
   UUID. **Locate schematic** centres the corresponding unit and highlights
   its terminal. Unlinked board objects have no schematic target.
5. Tab returns to the changes. **Save PCB copy** writes a new board.
   **Apply to sheet** changes the open schematic in one undo step. Save
   the native sheet separately.

The map shows the loaded board's outline, front and back traces, vias,
package geometry and pads. Read it as a locator. It omits zone fills,
3D models and some drawing details and approximates custom pad outlines.
The board writer preserves the original geometry. A fresh board starts as
a placement draft. The review rechecks the schematic revision, board and
library inputs before applying.

## What the two directions can change

| Difference | Schematic to PCB | PCB to schematic |
| --- | --- | --- |
| Reference, value, DNP, BOM exclusion | Update linked package | Update unlocked units together |
| Manufacturer part number | Transfer a nonempty MPN | Import an existing PCB MPN |
| Custom property already present on both sides | Update value | Update unlocked gates if all share the source value |
| Component class | Add or remove a static class on a footprint | Edit the source field or rule area |
| One-to-one net rename | Rename all references including tracks, vias and zones together | Rename editable labels if scope and pin connectivity stay intact |
| Changed pad assignment | Update unrouted pads when safe | Review manually |
| Unlinked matching reference | Attach the schematic UUID | Review manually |
| Missing board footprint | Stage a real library footprint with checked pads | Review manually |
| Changed footprint ID | Replace geometry in the board editor | Accept a compatible assignment |
| Extra footprint, wrong UUID link, incompatible pads, routed split or ambiguous net | Review manually | Review manually |

A link by UUID takes priority over a matching reference. An explicit link
to a different symbol blocks automatic relinking. Reference swaps must
leave every package uniquely named. Net changes must preserve stacked pads
and avoid new shorts. Hidden power-input names stay global and read-only.
Board-only objects, unshared custom properties, track coordinates, locks and
placement remain in the board source. Moving a footprint never moves its
schematic symbol.

A [rule area](drawing.md#set-assembly-rules-for-an-area) may force DNP
or BOM exclusion. These changes are forward-only until the area stops
applying. A **No PCB** area skips new placements. Existing footprints
left without a matching symbol require review. Back-annotation stops if
changing a displayed field would cross a boundary and change an assembly
setting, simulation exclusion or assigned component class.

## Start a board

Choose **PCB → Create Layout…** on macOS to review the current sheet or
project. Save the draft to open it in the [PCB editor](pcb.md). For a
standalone sheet you can also run the following command.

```sh
./rookcad --create-pcb "$sample.kicad_sch" "$work/staged.kicad_pcb"
```

The example includes local symbol and footprint libraries. RookCAD checks
the actual pad numbers, copies the assigned footprints, gives each new
placement its own UUID, links it to the schematic and assigns its pad nets.
A new board requires every footprint and every conflict to be resolved.
For a `.rooksch` or `.rookpro` input, new footprints include the hidden
library ID and MPN fields used by the matching RookCAD schematic export.
Creating a board directly from a KiCad schematic keeps its property set.
The KiCad 10 draft uses a two-layer, 1.6 mm board setup. In RookCAD, use
**O** to draw the outline, **R** to set local rules and **X** to route.
The [layout guide](pcb.md) covers layer changes and copper pours. Refill
zones and run the complete design checks in KiCad before manufacturing.

On a new board, unlabeled connections receive KiCad-style names based on
pin functions and pad numbers. Isolated pins get individual `unconnected-`
nets. During reannotation, RookCAD reconstructs each affected generated
name using the old PCB references. When the original name matches exactly
and the pin groups agree, the ECO offers **Rename net** rows for the new
references. Select those rows together with the corresponding **Reference**
changes. Custom board names, intentionally unassigned pads and explicitly
labeled nets keep their existing behavior. To try this on a larger design, follow
the [STM32F405 example](../examples/controller/README.md) with the KiCad
footprint libraries installed.

The [footprint search paths](footprints.md#library-search-paths) also apply
here. Board updates consult the PCB directory and its `fp-lib-table`.
Creation consults the schematic or project directory. A project bundle
includes assigned local footprints. Keep external libraries beside a moved
sheet or set `ROOKCAD_FOOTPRINT_PATH`.

## Review a complete project against its PCB

Open a saved `.rookpro` file and choose **Create KiCad PCB from project**
or **Review project PCB changes and cross-probe**. You can also drop a PCB
on an open project. Save any edits to the active drawing first. Tab switches
between the change list and the PCB map. **Locate schematic** opens the
source sheet and the specific instance that owns the pad.

For example, try the [two-channel filter](../examples/hierarchy/blocks.rookpro)
with the standard KiCad footprint libraries installed.

```sh
design=examples/hierarchy/blocks.rookpro
./rookcad --project-bundle "$design" "$work/filters"
board="$work/filters/RookCAD.kicad_pcb"
./rookcad --create-pcb "$design" "$board"
./rookcad --eco "$design" "$board"
./rookcad --cross-probe "$design" "$board" R201.1
kicad-cli pcb drc --schematic-parity -o "$work/placement.rpt" "$board"
```

All eight footprints should match. `R201.1` belongs to the second channel
on `/IN2`. `R101.1` opens the same drawing in the first channel on `/IN1`.
Use the project as the input for both commands so KiCad sees the same
sheet paths and net names. The draft still needs an outline and routing.

**Update PCB** and `--apply-eco` write a new PCB. **Update project** →
**Save project copy** and `--back-annotate` write a new `.rookpro` with
instance-specific reference, value, footprint, DNP, BOM and property
overrides. This leaves shared drawings and sibling instances alone.
Change port connections or net names in the schematic. A changed project,
drawing, library or board can invalidate a pending review.

## Verify physical continuity through reannotation

With a built RookCAD executable, Python 3, KiCad 10 and its footprint
libraries installed, run the following command from the repository root.

```sh
python3 tools/check-kicad-pcb.py
```

Add `--keep build/pcb-check` to retain the projects, board copies, KiCad
position files and JSON reports in a new directory. The tool copies the
examples before editing and lets KiCad save the first board in each pair.
It exercises both ways to start layout.

- The two-channel filter starts from a blank board saved by KiCad. An ECO
  adds eight footprints. Resetting the project annotation changes four
  references, including R201 to R2 in the second filter.
- The STM32F405 project starts with **Create KiCad PCB**. Replacing U1
  with U91 in the project changes the generated names on its anonymous
  connections and isolated pads. The tool checks all 35 placements.

For both projects the check requires an empty ECO and zero KiCad schematic
parity issues before and after the edit, including warnings. It compares
KiCad's placement exports, cross-probes a renamed pad by its new reference
and checks its package UUID, instance, position and net. Applying the
original references must recover KiCad's saved board byte for byte.

Both checks passed with KiCad CLI 10.0.9. The example boards are unrouted
and have no outline. Their reports still list unconnected items and an
outline error. This check covers the command-line handoff and does not
exercise KiCad's graphical **Update PCB from Schematic** dialog or
establish manufacturing readiness.

## Import an entire schematic hierarchy

Choose **Import KiCad project**, or drag the `.kicad_pro` onto the editor.
Select an unused destination directory. The project file identifies a
sibling root schematic with the same base name. A root `.kicad_sch` is
also accepted directly.

```sh
./rookcad --import-kicad-project examples/exchange/channels/main.kicad_pro "$work/channels"
./rookcad --project-check "$work/channels/project.rookpro"
./rookcad --project-probe "$work/channels/project.rookpro" R2.1
```

The [two-channel example](../examples/exchange/channels/main.kicad_sch)
creates a native project and two distinct drawing files. Each instance
of the reused channel has its own annotation. J1.1 reaches R1.1 on SENSOR_A,
J1.2 reaches R2.1 on SENSOR_B, and the other resistor pins share ground.
Parent sheet pins become [project bindings](hierarchy.md). The editor
reconstructs the sheet outline and terminal positions where possible.
If a block layout cannot be reconstructed, the import reports it and
keeps the pin anchors and their electrical bindings. An anonymous parent
conductor receives a stable local contact. That generated name is omitted
on export when the original sheet pin can carry the wire. The child signal
retains its own name and sheet path. Inspect the project diagnostics after
import.

The importer retains the KiCad document UUID, child sheet-symbol paths,
sheet pin UUIDs and component UUIDs. A board can be compared against the imported project using
the same links even after reannotation. A duplicate child UUID within the
same parent is rejected.

Instance records matching the full sheet path supply the active reference
and unit, even if a different project last wrote the visible Reference
property. The first instance supplies the base annotation for a shared file.
Further instances store reference overrides in the project manifest. A
conflicting annotation on the same path or a unit that changes between
instances stops the import. Updating a standalone source keeps other
projects' path annotations intact.

Child paths resolve relative to their parent file or to `${KIPRJMOD}`.
Recursive links, missing files, paths outside the source project folder and
unresolved port bindings stop conversion. To preserve the original KiCad
files when editing a hierarchy, use a [project update](#update-a-kicad-project-in-a-copy).

When a sibling `.kicad_pro` is available, import reads the net classes and
their dimensions. Wire and bus widths are converted from mils, board
dimensions from millimetres. A class can also specify a line style, PCB
and schematic colors, or a tuning profile name. The profile definition
stays in the original board project. Check import warnings about unresolved
names and malformed dimensions before layout.

A net can belong to several classes. An imported project sets
`priority_classes` to true. Each setting comes from the first class in
priority order that specifies it, including an explicit zero. The project
report records the class list and effective dimensions. Rule areas and
flags remain editable, and patterns match complete board net names.
Export writes explicit members and pair gaps as exact-name patterns too,
so rebuilding the KiCad assignment cache preserves them.

[Net class flags](hierarchy.md#place-a-net-class-flag) preserve their
attachment, shape, length, class name and field visibility. A `Netclass`
property on a label becomes a flag at that label. In a KiCad bundle the
flags remain graphical directives, including flags on a bus. A missing
class definition creates a named class with unspecified dimensions and
a warning. A source update can edit a standalone flag in place. Export
a fresh bundle to edit flags derived from label properties.

[Component classes](hierarchy.md#component-classes) remain editable as
`Component Class` fields or directives. A mixed directive becomes a separate
flag for each assignment. A source update preserves unchanged mixed markers.
Use a fresh export after editing a mixed marker. PCB creation writes the
resolved set on each footprint. Each static class addition or removal has
its own ECO row. Uncheck any board-specific class you want to keep. Dynamic
assignment rules stay in the original project. Boards that predate
[KiCad's 20240928 file revision](https://docs.kicad.org/doxygen/pcb__io__kicad__sexpr_8h_source.html)
require an upgrade in KiCad before assigning classes.

A RookCAD project bundle includes a `.net.json` with the root document UUID.
When that UUID matches, import can recover aliases, pair polarity, skew,
impedance and maximum lengths. A pair with a KiCad gap class must still
have exactly the two expected members. Changes to the gap in KiCad take
precedence. Board-specific rules and other project settings remain in
the original KiCad project.

When the source has local footprint libraries, import copies the referenced
modules and writes a matching `fp-lib-table`. Check the import warnings if
an assigned local module is malformed. The example hierarchy uses an
external library one directory above its project. Supply its table when
exporting, then copy that library alongside the new project.

```sh
ROOKCAD_FOOTPRINT_PATH="$PWD/examples/exchange/fp-lib-table" \
  ./rookcad --project-bundle "$work/channels/project.rookpro" "$work/rebuilt"
cp -R examples/exchange/Example.pretty examples/exchange/fp-lib-table "$work/rebuilt/"
kicad-cli sch erc -o "$work/channels.rpt" "$work/rebuilt/RookCAD.kicad_sch"
```

## Update a KiCad project in a copy

Open the imported `.rookpro`, save the active sheet, then choose **Actions →
Update KiCad project in a copy** on any navigator tab. The same action is
in the command palette and can be assigned a keyboard shortcut. Select the
original `.kicad_pro` or root `.kicad_sch`, then name an unused directory.

Try a per-channel value change in the [two-channel example](../examples/exchange/channels).
The right channel's drawing reference is `R1`. Its original project reference
is `R2`. The example below also gives both sensor nets a shared class and
a differential pair gap to demonstrate how the settings travel with the copy.

```sh
work=$(mktemp -d)
original=examples/exchange/channels/main.kicad_pro
./rookcad --import-kicad-project "$original" "$work/native"
design="$work/native/project.rookpro"
./rookcad --project-field "$design" root/Right R1 Value 22k
./rookcad --project-ref "$design" root/Right R1 R35
./rookcad --project-class "$design" Sensor 'pattern /SENSOR_?' 180000 150000
./rookcad --project-pair "$design" Inputs root:SENSOR_A root:SENSOR_B 170000
./rookcad --update-kicad-project "$design" "$original" "$work/updated"
./rookcad --import-kicad-project "$work/updated/main.kicad_pro" "$work/reopened"
./rookcad --project-probe "$work/reopened/project.rookpro" R35.1
```

Open `updated/main.kicad_sch` in KiCad. The left resistor remains R1 at
10k. R35 is 22k and its first pin connects to J1.2 on SENSOR_B. The probe
shows the Sensor class with a 180000 nm width and 150000 nm clearance, plus
a 170000 nm gap for the Inputs pair. To check the board against these
changes, use the edited native project for the ECO.

- A reference edit changes the annotation on its instance path. The file
  stays shared. A channel-specific value, custom field, footprint or
  assembly override needs its own file. The updater writes a sibling such
  as `channel.rookcad-1.kicad_sch` and redirects the affected parent.
  Nested channels also split any shared parent that needs a different link.
- The copy keeps the folder layout and untouched KiCad records. Portable
  child paths retain their original spelling. Absolute or
  redirected links are made relative to the copied drawing. An intact
  imported sheet rectangle can move with its title, pins and wiring.
- The manifest keeps a `kicad_revision` for each imported drawing and
  `kicad_settings_revision` and `kicad_netlist_revision` for the project.
  If a source has changed since import, select the original files or import
  the new revision. Older manifests can check only the revisions they
  recorded. Missing drawing revisions produce a warning. A failed update
  removes only files and folders it created.
- RookCAD reopens the saved drawings and compares pin identities, net
  membership, labels, wire geometry, component values and assembly flags.
  It can update a project with existing electrical findings. Run
  `--project-check` before release. Read `update-report.json` when present.
- With no rule edits the project settings file stays byte-for-byte identical.
  A rule edit merges changes into `.kicad_pro`, keeping unrelated settings.
  KiCad applies the root sheet's grid and electrical policy project-wide.
  Native exclusions stay in RookCAD. Review differences in the update report.
- Changes to class dimensions, priorities, assignments and patterns preserve
  unmatched board nets. An update stops if a removed class still has a
  board-only assignment. Reopening checks class membership and effective
  dimensions, including explicit zero values.
- The updater writes a new `.net.json` companion for differential pairs,
  impedance or maximum length targets, or when the source had a matching
  companion. Reopening checks pair polarity, gap, skew and these targets.
  Keep the companion with the project when working in both programs.
- The copy includes available referenced local footprints. Board layout,
  unrelated files and external libraries remain with the source. Use a fresh project export for changed
  sheet structure, port definitions, bus groups, or library geometry.
  Use `--update-kicad` for a standalone sheet.

## Inspect the import report

A project import with warnings writes `import-report.json` next to
`project.rookpro`. To request that report for a single sheet, supply
a new JSON filename as the last argument.

```sh
./rookcad --import-kicad "$sample.kicad_sch" "$work/review.rooksch" "$work/import.json"
```

The report lists each issue with a category, message and, where available,
the affected item UUID and a sample such as the field or net name.
`instance` is the one-based sheet index in the manifest. Zero denotes the
project as a whole. A shared sheet can appear once for each use.
`source-only` marks data that remains in KiCad. `simplified` means the
native representation differs. An `advisory` calls for a review, for
example if a symbol needed a reference or a footprint could not be copied.
The summary counts all warnings. Up to 65,536 details are included and
`unlisted` counts the remainder. These import warnings are separate from
electrical rule checks.

## Import and round-trip boundaries

- The reader accepts modern S-expression files and was exercised with KiCad
  9 and 10 formats, including both numbered and named PCB net records.
  Legacy `.sch` files need conversion in KiCad. Input files are limited to
  128 MiB apiece.
- Embedded symbols retain their library identity, unit, pin numbers, roles,
  chosen alternate functions, orientation, pin-name spacing and no-connect
  markers. Standard and custom fields retain per-unit visibility, position,
  alignment, orientation, emphasis, dimensions, color, typeface, name
  display and automatic placement protection. A source update patches
  changed settings and retains unrelated field metadata. A fresh export
  expresses the current page orientation in KiCad's local symbol axes.
  Reopened fields follow that symbol's subsequent rotations. See
  [field appearance](productivity.md#placing-component-fields). An
  unannotated reference such as `R?` receives a number with a warning.
  Check package assignments for unannotated multi-unit parts. Some older
  projects have a separate cache ID for each gate of the same chip. The
  importer groups those gates only when the embedded definitions match,
  including the pins and drawings for units outside the current view.
- Standalone schematics retain local, global and hierarchical labels, their
  orientation and the five [KiCad label and pin shapes](https://dev-docs.kicad.org/en/file-formats/sexpr-schematic/#label-and-pin-shapes).
  A project bundle emits the interface defined by each port binding and
  gives local labels their normal per-sheet scope. Project global names
  still apply to all occurrences explicitly declared in the manifest.
- A component can carry up to 256 single-line custom properties with names
  up to 64 UTF-8 bytes and values up to 512 bytes. A value padded with tabs
  or newlines is trimmed if it then fits a single line. This appears in the
  import report. A source update leaves the original whitespace intact
  until that field changes. Oversized or unsupported
  fields are reported and stay in the original source.
- Straight wires at any angle split at pins, endpoints, labels and explicit
  junctions. A point must fall exactly on a segment at nanometre resolution.
  An ordinary crossover stays separate. Coincident and overlapping wire
  segments share their common conductor and retain the original identities
  for source updates. Ambiguous intersections and unsupported electrical
  items stop import. Bus taps and net class flags follow the same geometry.
- The importer recognizes linear bus breakouts generated by the project
  exporter, including rotated groups and either side of the spine. It
  checks each bus entry, connecting wire and scalar label before rebuilding
  the group. A feeder with another electrical contact stays a real wire.
  Branches, bends, entries, junctions and bus labels keep their positions.
  The wires in a bus are separate nets identified by their scalar labels.
  An entry terminates a named wire only when its other end touches the bus.
  Ambiguous crossings, unattached entries and conflicting bus names stop import.
  An unchanged group stays intact in a source update. Export a fresh project
  after editing a bus.
- Hierarchical buses retain the original sheet rectangle, aggregate pins,
  aliases and directions where the layout can be recovered. The manifest
  lists each signal separately and records the shared pin name and UUID.
  Vector indices count up even when written in descending order. Group
  members match by name after removing each side's prefix. Unused members
  and feed-through signals get independent electrical nodes without adding
  off-page labels. A parent bus label establishes the bus name. Breakouts
  from an unnamed bus inherit the declaring child's path. Export restores
  the aggregate pin on an intact block. A block that cannot be reconstructed
  uses separate labelled connections.
- [No-connection flags](https://docs.kicad.org/10.0/en/eeschema/eeschema.html#no-connection-flag)
  on wire ends, sheet entries and labels remain editable. Source updates
  retain the marker UUID across moves. An unattached marker with a UUID
  appears in electrical checks. A mark with neither an anchor nor a UUID
  stops the import.
- Overlapping parts of collinear wires are a single editable conductor.
  The importer reports this simplification. A source update preserves
  the original records if unchanged. When a shared section moves or
  is removed, it updates every overlapping record. A genuine crossing
  with ambiguous contacts still requires an explicit junction. Coincident graphical bus
  entries remain separate. Empty net class markers stay in the source.
- Net labels and sheet pins resolve printable KiCad escapes such as
  `GPIO{slash}AD0` to the same electrical name as `GPIO/AD0`. Updating
  an unedited label in a source copy preserves its original spelling.
  Formatting braces in `I2C_{SYS}{SDA SCL}` and `SWD{~{RESET} CLK}`
  stay with the subscript or overbar. The groups expand to two members
  apiece. A scalar sheet pin such as `D[0]` stays one literal name.
- [KiCad bus aliases](https://docs.kicad.org/10.0/en/eeschema/eeschema.html#bus-aliases)
  are available across the whole hierarchy. A group such as
  `PORT{USB}` uses the alias named `USB` and prefixes each expanded
  member with `PORT.`. Each alias definition can hold 4096 bytes. A long
  definition keeps its compact caption on the page. A class flag on the
  bus applies to the expanded signals. Conflicting definitions stop the import.
  A standalone source update verifies unused bus members against their
  original declaration and leaves them out of the explicit label list.
  Project bundles put compatible aliases in the root KiCad schematic.
  The companion netlist preserves nested expressions and any native names
  that could change the meaning of a literal bus member in KiCad.
- Graphic lines, polylines, rectangles, circles, arcs, text and text boxes
  become [editable drawings](drawing.md) where representable. Formatted
  text keeps its alignment, margins, font name, dimensions, emphasis,
  simulation exclusion and independent text color. A multiline annotation
  stays one object with the original UUID. Plain single-line notes can use
  the simpler note tool. Oversized text may split into single-line notes.
  Source updates preserve unknown font fields and links during edits.
  Some fills are simplified. Unsupported artwork stays in the source.
- [Drawing tables](drawing.md#drawing-tables) keep cell UUIDs, dimensions,
  merges, text styles, separators and fills. Updating a copy carries
  unknown cell metadata along when inserting or moving rows. Older tables
  without an identifier receive one when edited. A rotated or mirrored
  table exports in page coordinates. This resolves local table references
  to their displayed values and omits the header rule when its position
  can no longer be expressed as a line under the first row. Use the native
  sheet to keep the original formulas and transform.
- [Embedded images](drawing.md#place-an-image) keep their center, scale and
  pixels. Native image copies share storage until edited. Updating the source
  keeps untouched PNG bytes, unknown attributes and original formatting.
  When a legacy image has no UUID, deleting an earlier image adds a stable
  identifier to any later image whose ordinal would change.
- **Update original KiCad schematic in a copy** requires the original sheet
  UUID. Keep the exact source used for import. The native document supplies
  the desired edits, so a separate edit made to the original after import
  could otherwise be overwritten in the copy. A source update keeps untouched
  definitions and unfamiliar records in place, then reimports the candidate
  and checks its objects, wires and terminals. If a library definition changed
  or a compound drawing needs several shapes, use a fresh KiCad export.
- PCB commands accept a `.rookpro`, a native sheet, a single `.kicad_sch` or `--demo`.
  Run electrical checks, inspect board changes and rerun KiCad DRC after
  synchronization.

## Compare imported connectivity

With Python 3 and `kicad-cli` available, compare a root schematic, a
project file or a directory of KiCad projects. The second example uses
the example library shared between the two supplied projects.

```sh
python3 tools/check-kicad.py /path/to/kicad/demos --review-copy \
    --names --classes --attributes --reimport --keep build/import-check
ROOKCAD_FOOTPRINT_PATH="$PWD/examples/exchange/fp-lib-table" \
    python3 tools/check-kicad.py examples/exchange --round-trip --names --classes --attributes --reimport
```

The checker runs KiCad's netlist export on temporary copies so KiCad
can write local preferences without changing the source project. It
compares each set of connected reference and pad-number pairs against
`--project-report`. Stack duplicates count once on their common net.
A missing pad, an extra pad, a split net or an accidental join fails
the command. Net numbers and ordering can differ.

- `--names` checks the native report's KiCad path for each named net.
  Native anonymous nets use stable internal identifiers. KiCad's generated
  names are compared when KiCad reads the exported design.
- `--classes` checks the ordered list of classes on each net with physical
  pins. It also checks the set of component classes on every classified
  package. Every gate must have the complete set, even when the gates are
  on separate sheets. Check actual rule values separately.
- `--attributes` compares DNP, BOM exclusion and board exclusion against
  KiCad's XML, including packages without pins. KiCad omits schematic-only
  symbols such as logo references beginning with `#` from its package list.
  With `--reimport`, the checker also compares all units in both native
  reports for simulation exclusion and which settings came from areas.
  These last two details are absent from KiCad's XML.
- `--reimport` reads the exported project into a second native directory
  and compares the new report with the original KiCad XML. Combine it with
  `--review-copy`, `--round-trip` or `--source-update`.
- `--source-update` checks that all linked drawings and the project settings
  match byte for byte without edits, then adds a text note to every distinct
  native drawing and updates the KiCad project again. The checker verifies
  that each updated drawing has exactly one new note and asks KiCad to
  export the resulting connectivity. Use portable relative source paths
  for the byte comparison. Unlinked sheets are outside this check.
- `python3 -B tools/test_check_kicad.py` tests the comparator with
  deliberately changed pin sets, names, class priorities, units and assembly flags.

The optional `--keep` directory must be new. It contains KiCad XML,
the native projects, diagnostic snapshots, command logs and a JSON summary.
Supply `--rookcad PATH` and `--kicad-cli PATH` to choose binaries.

The default mode prints the native electrical check counts even for
projects with findings. `--review-copy` also asks KiCad to reopen the new
schematics written by `--project-schematic`. Use `--round-trip` to require
the production handoff and have KiCad open the full bundle. This checks
electrical connectivity. Review artwork, warnings, footprint choices,
constraints and library mappings separately.

The [KiCad 10.0.0 demo tree](https://gitlab.com/kicad/code/kicad/-/tree/10.0.0/demos)
was checked with KiCad CLI 10.0.9. All 35 projects with a matching root
schematic matched on import, on reopening the review export in KiCad,
and on importing that export back into RookCAD. This covers 18,777
physical pins on 5,360 nets across 153 sheet instances. All 2,766 named
nets and the ordered class lists matched. The comparison also matched
KiCad's generated names on the remaining 2,594 nets after export.
The source update check also preserved every byte of the 112 linked
schematics and 35 settings files on the first pass. All 112 drawings then
received a note, and the edited projects matched the same connectivity,
class and assembly checks after reopening in both editors.
The microwave example is board-only. The two supplied exchange projects
passed the same checks with full bundles. The demo files are external and
are not needed to build RookCAD.

## Independent check with KiCad

The corrected divider PCB and the original schematic should agree. Give
the pair the same base name and copy the example libraries into the
temporary directory before running the checks. The deliberately unrouted
`staged.kicad_pcb` has no outline and will need layout work.

```sh
cp "$sample.kicad_sch" "$sample.kicad_pro" "$work/"
cp -R examples/exchange/*.pretty examples/exchange/*.kicad_sym "$work/"
cp examples/exchange/fp-lib-table examples/exchange/sym-lib-table "$work/"
kicad-cli sch erc -o "$work/sheet.rpt" "$work/divider.kicad_sch"
kicad-cli pcb drc --schematic-parity -o "$work/board.rpt" "$work/divider.kicad_pcb"
```
