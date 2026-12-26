# Multi-sheet projects

A RookCAD project is a versioned JSON file with the extension `.rookpro`.
It links ordinary editable `.rooksch` files. One drawing can have several
instances, each with its own local nets, component references and assembly
parameters.

## Try a two-channel design

Open the [RC filter example](../examples/hierarchy/filters.rookpro) from
**Commands → Open multi-sheet project**, drop it on the editor or run

```sh
./rookcad examples/hierarchy/filters.rookpro
```

Open **Commands → Project navigator**. In **Components**, type `R201`.
The second channel uses a 2 kΩ resistor. Open the result to edit its source,
where that resistor is named `R1`. The first channel uses the same drawing
with a 1 kΩ resistor. Edits to the drawing affect both channels. Change a
single channel through **Components → Actions → Override instance field**.

In **Nets**, select `headers:IN2`. Open either end of the connection to
inspect `J2.1` or `R201.1`. The navigator also shows label locations.
The **Checks** tab evaluates the project with unsaved edits from the
current drawing. Saved siblings supply the rest of the circuit.

The footer shows **Sheet** and **Project** results separately. Click each
to inspect that scope. Project checks run in the background after a short
pause in editing. The checker uses the last committed edit, skips transient
drag previews and watches the manifest and sibling files for changes.
If the project becomes unavailable, click its status to see the error.
The active drawing stays in memory until you explicitly reload it.

The equivalent terminal workflow is

```sh
design=examples/hierarchy/filters.rookpro
./rookcad --project-check "$design"
./rookcad --project-probe "$design" headers/filter2:INPUT
./rookcad --project-probe "$design" R201.1
./rookcad --project-netlist "$design" filter-netlist.json
./rookcad --project-report "$design" filter-review.json
./rookcad --project-schematic "$design" filter-review
./rookcad --project-bundle "$design" filter-board
```

This example has three sheet instances, eight physical components, five
nets, sixteen pins and four connections between sheets. Inspect
`filter-board/RookCAD.kicad_pro` in KiCad. The root drawing contains
hierarchical sheet symbols with input and output pins for each filter.
The bundle includes the local symbol library, symbol table, BOM and
`RookCAD.net.json` with expanded port connections and constraints.

The [canvas example](../examples/hierarchy/blocks.rookpro) adds an
`@IO` bus and two linked sheet blocks to the same circuit. Open it and
double-click **filter2** to edit the shared channel drawing. Use the
navigator to return to **headers**.

## Using the navigator

| Task | Control |
| --- | --- |
| Open commands | Cmd/Ctrl+K |
| Project navigator | Cmd/Ctrl+Shift+P |
| Probe the highlighted net across sheets | Cmd/Ctrl+Shift+H |
| Change navigator tab | Tab, Shift+Tab or Left/Right |
| Filter by name, sheet or details | Type text, Backspace to remove a character |
| Move through results | Up/Down, Page Up/Down, Home/End |
| Open a sheet, net, component, port or check | Click a result or press Enter |
| Open actions for the selected row | Click **…**, click **Actions** or press Cmd/Ctrl+E |
| Copy the selected name or form field | Cmd/Ctrl+C |
| Refresh other files from disk | Cmd/Ctrl+R |
| Edit form values | Tab or Shift+Tab between fields, Left/Right and Home/End within a field |
| Select, cut and paste | Shift+arrows, Cmd/Ctrl+A, Cmd/Ctrl+X, Cmd/Ctrl+V |
| Apply a form | Enter |
| Return from net endpoints or a form | Esc |

**Probe highlighted net across project** uses a highlighted point, a
selected wire or an electrical label on the current drawing. The navigator
opens the matching endpoints. When choosing a result in another file,
the usual unsaved-changes prompt applies. Switching channels that share
the same file keeps the current drawing and its undo history.

## Building a project

1. Save a native root drawing. Choose **Create project from current sheet**.
2. In **Sheets**, use **New sheet** for a blank drawing or **Add existing**
   for a saved one. Enter a path such as `root/clock` for a child or
   `connectors` for a second top-level page. The parent must exist.
3. Draw a hierarchical port or net label on the child and a named net on
   the parent. Select the child in **Sheets** and use **Connect**. Enter the
   local and parent names and choose the direction from the child's side.
4. To reuse a drawing and its descendants, select it in **Sheets** and use
   **Actions → Reuse sheet as a channel**. Enter a new path and reference
   increment. The copy keeps the original port bindings. Change any signals
   that should be separate with **Ports → Actions → Connect or update ports**.
5. Check the results in **Checks**. Save the drawing before exporting.

Use **Sheets → Actions → Rename or move sheet branch** to change a path
and its descendants together. Scoped class and pair assignments follow
the branch. Moving a branch under another parent reuses its port names
there. Disconnect its parent bindings before making it a top-level page.
After moving a branch, update any placed sheet blocks that refer to its
previous name.

**Detach sheet branch** removes the selected instance, its descendants,
their bindings, overrides and scoped constraints from the manifest. The
source drawings stay on disk. A branch shared by other instances remains
available to those instances. Keep at least one top-level page.

The manifest records paths relative to its directory whenever possible.
Move the directory together with its drawings to retain those links.
Project actions save the manifest separately from drawing edits. Saving
normalizes a compact repeated declaration into explicit instances and
preserves the channel index. Keep a copy of template text if you need to
edit the original shorthand later.

## Move a selection into a child sheet

Select a circuit on the canvas and save the drawing. Choose **Move selection
to child sheet** in the command palette or under **Sheets → Actions**. The
parent is the instance open on the canvas, even when another navigator row
is highlighted. A standalone drawing becomes the root of a new project.

1. Review the parent name, symbol and wire counts and proposed sheet pins.
   Enter a short child name without a slash.
2. Choose **Save copy** and give the project a new directory. RookCAD
   opens the parent in the copy and places a sheet block beside the drawing.
   Double-click it to open the child.
3. Review the passive ports in **Ports**. Assign more specific directions
   such as input or output where appropriate. Check the project and review
   PCB changes before applying any updated sheet paths to an existing board.

All units of a package on the source drawing and all members of a
persistent group move together. Units on other sheets keep their pages.
Unlock them first. Select wires explicitly to control where a boundary
falls. Wires and labels connected only to moved parts follow automatically.
Local nets crossing the boundary get a port. Unnamed connections get unused
names such as `LINK_1`. Supplies retain global scope. Existing child sheet
blocks have their own branch actions.

RookCAD reads the written sheets back and checks the original pin and wire
connections, class and pair assignments, assembly flags and electrical
errors before writing `Project.rookpro`. It copies the referenced local
footprints. Only the selected channel is split. Other instances keep their
shared source in the new directory. The old project stays unchanged.

In the terminal, specify a parent instance, a child name, a comma-separated
list of project references and an unused directory.

```sh
./rookcad --project-extract examples/hierarchy/blocks.rookpro headers/filter2 Series R201 filter-split
./rookcad --project-check filter-split/Project.rookpro
./rookcad --project-extract examples/controller/f405.rookpro controller Flash U3,R11,R12 controller-split
```

## Scope and connections

- A regular label is local to one instance, including on flat projects.
  A second instance of the same file starts with independent local nets.
- Power, ground and global-label objects connect to other globally scoped
  occurrences of the same spelling. Hidden power-input pins with a
  supply name also participate as global contacts. A regular label in another instance
  stays local. A name in `globals` makes every occurrence global.
- Each child port binds one local scalar signal or ordered group to its
  immediate parent's labelled signals. Ordinary child net labels may also
  be bound explicitly. A dedicated child port without a binding produces
  an error. Parent and child spellings may differ.
- Set `"allow_unused": true` on a port to carry spare signals through
  a bus. The KiCad importer sets this for expanded bus members. Both
  endpoints must exist. Once a member has a physical pin, normal direction
  and drive checks apply. Scalar ports warn about missing pins by default.
- The directions are `in`, `out`, `inout`, `tristate` and `passive`. The
  default is `passive`. A direction describes the child's interface. A
  tri-state port is checked for an internal source like an output, and
  keeps its tri-state shape in KiCad. Electrical drive comes from the
  actual connected pins and power flags.
- The same label can appear at multiple locations in one drawing.
  Bind a signal once. Use a scoped selector such as `headers/filter2:INPUT`
  for ambiguous labels. `R201.1` addresses a project reference and
  `headers/filter2:R1.1` addresses the original drawing reference.
- Sheet paths are case-sensitive, use `/` between nonempty segments and
  reserve `:` for selectors. Paths may contain up to 256 UTF-8 bytes.
  Absolute sheet filenames and project paths support up to 2048 bytes.

### Buses, groups and harnesses

Use **Place signal bus or harness** to place a bus on any drawing. Enter
an expression, choose the breakout side and a spacing of 4 to 40 grid
steps, then choose local, global or port labels. Click the canvas to
place the complete group. Use Esc to cancel or undo the placement in
one step. The same expressions work in port bindings and class assignments.

| Expression | Expanded order |
| --- | --- |
| `D[3..0]` | `D3 D2 D1 D0` |
| `{CLK D[0..1] EN}` | `CLK D0 D1 EN` |
| `ADC{CLK D[0..1]}` | `ADC.CLK ADC.D0 ADC.D1` |
| `LINK{A{P N} B{P N}}` | `LINK.A.P LINK.A.N LINK.B.P LINK.B.N` |
| `@SPI` | Members of the project alias named `SPI` |

For example, connecting `D[0..3]` to `BUS[3..0]` maps `D0` to `BUS3`.
Quote a literal signal containing grouping punctuation with backticks.
Spaces and commas separate group members. Empty groups, duplicate scalar
members, alias cycles, malformed ranges and unequal widths are rejected.
An expression is limited to 512 bytes, 4096 members and 16 nested levels.
A scalar name can contain up to 192 bytes.

To show an existing child on the canvas, open its parent drawing and
choose **Place hierarchical sheet block**. Each pin shows its direction
and child signal. The contact outside the box uses its parent name.
Double-click the block to enter the child sheet. A repeated parent resolves
the relative child name inside the selected channel.

Wire to the snaps at the named contacts. The spine, diagonals and pin
strokes are grouped graphics. Touching a stroke with a wire does not make
a connection. The contacts are ordinary electrical labels, so each bus
member remains a separate net. Move the whole group to keep these together.
Double-click a bus to edit its expression, side, spacing or label scope.
To update either kind of group, select it on the canvas and choose
**Project navigator → Sheets → Actions → Edit selected bus or block**.
If an alias or binding has changed, **Checks** identifies a stale group.
Apply the form again to refresh it from the current definition. Existing
wired contacts must keep their name, location and label scope. Disconnect
any that need to move before applying the change. Undo restores the whole
previous layout in one step.

Imported KiCad sheet symbols can also be linked blocks. The importer keeps
their original rectangle and pin anchors, including different sides and
irregular spacing. An aggregate bus pin carries all its members on one
anchor. The manifest records `bus_pin` and `kicad_uuid` on each member
binding. A member can pass through a parent with no individual label or
wire. The report marks these entries with `virtual` and includes the
KiCad signal path in `kicad_name` for named nets. Double-click a block
to enter its child. Imported layouts retain their original spacing.

## Manifest example

```json
{
  "version": 1,
  "sheets": [
    { "id": "headers", "file": "headers.rooksch" },
    {
      "id": "headers/filter",
      "file": "filter.rooksch",
      "repeat": 2,
      "offset": 100,
      "ports": [
        { "local": "INPUT", "parent": "IN${i}", "direction": "in" },
        { "local": "OUTPUT", "parent": "OUT${i}", "direction": "out" }
      ],
      "overrides": [
        { "reference": "R1", "field": "Value", "value": "${i}k" }
      ]
    }
  ],
  "aliases": [
    { "name": "IO", "members": "{IN[1..2] OUT[1..2]}" }
  ],
  "classes": [
    { "name": "Signal", "nets": ["headers:@IO"], "width_nm": 250000 }
  ]
}
```

`repeat` expands instances in one-based order. `${i}` substitutes the
channel number in IDs, binding names, reference destinations and override
values. Without a placeholder, a repeated ID gets the channel number
appended. A repeated `offset` multiplies by the channel number.
An imported instance can also store `kicad_uuid`. On the root this is the
original document ID. On a child it identifies the sheet symbol within its
parent and keeps the PCB path stable across reference edits. A single
instance uses the given offset directly.

The optional per-instance `refs` array maps original drawing references to
unique project references. For example, `[{"from":"R1","to":"R220"}]`
takes precedence over the offset. A mapping must retain the reference
prefix. Multi-unit packages get one reference and their fields are updated
together. `overrides` supports `Value`, `Footprint`, `MPN`, `DNP`,
`ExcludeBOM`, `ExcludeBoard`, `ExcludeSim` and custom field names. Boolean values use
strings such as `"true"` or `"false"`. Each part can carry up to 256 custom
fields with names up to 64 bytes and values up to 512 bytes. The JSON
netlist records the resolved properties for each instance.

For a simulation exclusion in a hand-written manifest, use
`{"reference":"R1","field":"ExcludeSim","custom":false,"value":"true"}`.
Earlier projects could use `ExcludeSim` as a custom property. Omitting
`custom` on this key preserves that meaning.

Use `"remove":true` with `"value":""` to omit a custom field from an
instance. Without `remove`, the empty value leaves the field present.
An override with `"literal":true` keeps `${i}` in its value even when
the instance has a channel number. When a custom field has the same
name as an assembly flag, use `"custom":true` to address the property.

### Split packages

Place different units of the same library symbol on different pages.
Give them the same project reference, using `refs` when their drawing
numbers differ. The library ID, total unit count, value, footprint, MPN
and assembly flags must agree. Distinct unit numbers group together.
Repeated units, conflicting definitions and common pads assigned to
different nets are errors. An incomplete package is checked once across
all sheets. A single drawing can still report omitted units when opened
separately.

Project annotation gives every unit one shared number. Locking any unit
reserves that number. The navigator shows unit letters. Probe `J7` for
all occurrences, `J7A` for its first unit, or `J7.2` for pad 2. A scoped
probe such as `main/logic:J22B` uses that drawing's local reference.
The JSON netlist keeps the source page of each unit and identifies the
first page of its package with `package_sheet`. KiCad handoff embeds the
same complete symbol definition on every page that uses the package. The
BOM and PCB use one physical part. Probing a pad returns to its unit on
the correct drawing. Changing a project reference or field through the
navigator, `--project-ref` or `--project-field` updates every unit together,
using each sheet’s original reference. PCB back-annotation applies to all
units too. A custom property can be brought back from the board only
when all units already share its original value.

## Project component table

Save the active drawing. In **Project navigator → Components → Actions**,
choose **Edit project component table**. Pressing Mod+T inside the navigator
also opens it. Mod means Command on macOS and Control on other platforms.

Each row represents one physical package. A channel has its own row for
each package in the reused drawing. A package split across drawings has
one row for all its placed units. A dash in a custom column means absent.
A blank cell means an empty string. **Varies by unit** preserves distinct
values until you explicitly set or remove that property on the package.

1. Filter by text, sheet path or reference with Mod+F. Click headings to
   sort. Double-click a sheet name or press Mod+Enter to jump to the first
   placed unit of a saved package.
2. Select a cell and type, double-click or press F2. Enter stages a change.
   Escape abandons the current input. Click the DNP, Skip BOM, Skip PCB or Skip sim
   checkbox to toggle it. Type a custom field name and press **Add field**
   to jump to that column or prepare a new one. The field is written only
   on packages where you give it a value.
3. Drag or Shift-select a rectangle. Mod+A selects a column across visible
   rows. Mod+Shift+A selects the entire visible table. Copy and paste
   tab-separated text, including a single row to repeat across a selection.
   **Fill down** or Mod+D copies the first row into the others. Delete clears
   a value or removes a custom property. Mod+Z and Mod+Shift+Z undo and redo
   a batch.
4. **Changed** shows only edited packages. Amber marks staged changes.
   An amber line below a checkbox marks an assembly or simulation setting
   inherited from a [rule area](drawing.md#set-assembly-rules-for-an-area)
   on any gate in the saved project. Checkboxes and CSV entries show the
   direct settings. Saving recompiles the areas, including the effect of
   any changes to displayed values and references.
   A blue dot marks a saved override. **Revert** restores the last saved
   project value. **Use source** removes the override and restores each
   drawing's values, including differences between gates. A split package
   must retain a single reference. Locked units prevent renumbering.
5. **Apply** or Mod+S writes the manifest and returns to the navigator.
   **Save copy** or Mod+Shift+S writes a new manifest and keeps the edits
   staged in the original window. Both paths recompile the design and
   check the manifest and source drawings for external changes. The table
   never rewrites a drawing. Its undo history lasts until the table closes.

### Exchange package edits with a spreadsheet

**Export CSV** writes all fields for the visible rows, including staged
changes. **Import CSV** or dropping a CSV onto the open table stages all
valid edits as one undo step. The same operations work from the terminal.

```sh
design=examples/hierarchy/filters.rookpro
./rookcad --project-table "$design" parts.csv "Supplier code"
# Edit a copy called reviewed.csv in a spreadsheet, keeping IDs as text.
./rookcad --project-apply-table "$design" reviewed.csv revised.rookpro
./rookcad --project-check revised.rookpro
```

The optional names after the output path add custom columns. Use UTF-8
comma-separated text. Keep **Sheet**, **UID**, **Local** and **Revision**
unchanged. You can reorder the rows and columns, remove rows or leave out
any editable columns. Add new property columns with a `Field:` prefix,
such as `Field:Supplier code`. The UID and revision carry text prefixes
to prevent spreadsheet rounding. A changed gate, unknown row, duplicate
identity, invalid field or conflicting reference rejects the import.
Rename packages together to swap numbers.

| CSV value | Meaning |
| --- | --- |
| Empty custom cell | Remove the property |
| `<empty>` | Keep a property with an empty value |
| `<source>` | Remove the override and inherit from the source |
| `<varies>` | Restore the saved differences between units |
| `<keep>` | Leave this cell untouched |
| `true`, `yes`, `1` or `false`, `no`, `0` | Set an assembly flag |

Use a leading apostrophe for literal marker strings. Export also escapes
leading apostrophes and formula prefixes. Import removes that one escape.
Set spreadsheet columns to text to preserve leading zeroes, dates and
part numbers. The table supports up to 4,096 columns. A paste is limited
to 8 MiB and a CSV to 128 MiB. The manifest limits still apply when saving.

## Rules and checks

Open **Project navigator → Rules**. For example, in the
[controller project](../examples/controller/f405.rookpro), select
**USB** and choose **Show nets** to see both data signals. Press **Esc**
to return. Selecting the **USB_D+** assignment instead shows only that
signal. A pattern can match a signal even when a higher-priority class
supplies its width.

- Use **Add class** or select a class and choose **Edit**. Switch between
  **Routing**, **Pairs and targets** and **Appearance** with the section
  buttons or Page Up and Page Down. Dimensions default to millimetres.
  You can also enter `6 mil`, `150 um` or `180000 nm`. Leave a setting
  empty to inherit it. Appearance settings are saved for KiCad exchange.
  The native canvas and published drawings still use their own wire styles.
- Choose **Assign** to select a class and match a net, bus or pattern.
  **Actions → Class precedence** changes how overlapping assignments
  combine. **Add pair** records positive and negative nets and lets you
  swap their polarity.
- **Apply** checks the saved project and any unsaved active drawing
  before writing the project manifest. Existing electrical errors can
  remain, but a new error blocks the edit. **Esc** cancels the form.
  **Remove** asks for confirmation before deleting a rule.

Use **Nets → Actions** to assign classes, define differential pairs, add
global names or author bus aliases. A class has a unique `name`, a list
of `nets`, optional `patterns` and the optional nonnegative integer settings
below. In the editor or with `--project-class`, enter `pattern /USB*` to
apply a class to matching local nets. Patterns use KiCad board names such
as `/input/CLK` for local nets and `GND` for globals. Matching is case
sensitive. `*` matches any number of bytes, `?` one byte and square brackets
are literal. An explicit assignment wins. Among matching patterns the
earliest class in the manifest wins, with `Default` last. KiCad export
keeps patterns so newly named nets can match them later.

Set the top-level `priority_classes` Boolean to `true` for KiCad ordering.
KiCad imports already have it enabled. Explicit assignments, flags and
pattern matches all contribute in manifest order, with `Default` last.
Each setting takes the first specified value. Omit a dimension to inherit
it and supply a zero to request zero. Patterns also accept full-name
regular expressions in this mode. A matched class appears once even when
several selectors apply. Project checks catch inherited via drills that no
longer fit the diameter.

Inspect a net with `--project-probe` to see its classes and effective
dimensions. The JSON project report includes the primary `class`, ordered
`classes` and the `effective` values available from the project. KiCad
can supply additional built-in defaults for unspecified values.

| Setting | Meaning |
| --- | --- |
| `width_nm`, `clearance_nm` | Trace width and spacing |
| `via_diameter_nm`, `via_drill_nm` | Via and drill diameters. Drill must be smaller than via. |
| `microvia_diameter_nm`, `microvia_drill_nm` | Microvia and drill diameters |
| `diff_pair_width_nm`, `diff_pair_gap_nm` | Pair trace width and copper gap |
| `diff_pair_via_gap_nm` | Gap between vias in a differential pair |
| `impedance_ohms`, `max_length_nm` | Design targets for board layout |
| `wire_width_nm`, `bus_width_nm` | Schematic stroke widths |
| `line_style`, `schematic_color`, `pcb_color` | KiCad line style number from 0 to 4, and RGB or RGBA color strings |
| `tuning_profile` | Name of the profile in the board project |

### Place a net class flag

1. Open **Nets → Actions → Assign net class** in the project navigator.
   Set a class name, width and clearance. Leave the target empty to define
   dimensions without permanently assigning any signal.
2. Run **Place net or component class flag** from Commands. Choose
   **Nets** and enter the same class name,
   pick a shape and choose **Place on sheet**. Place its stem on a wire,
   label, pin, an imported bus or the border of a rule area. Rotate the
   flag with **R**.
3. Save the sheet and run **Project electrical checks**. Moving the flag
   to another wire transfers the assignment. An unconnected flag, a
   crossing with two possible nets or an unknown name produces a
   diagnostic. A flag never joins crossing wires.

A flag on a bus applies to the labelled members on that sheet. Each
instance of a shared sheet resolves its own nets. A hidden name still
applies its class. To change it, select the flag and open **Edit drawing
properties**. The project keeps the graphical assignment in the drawing
so that deleting the flag releases its target. A matching pattern can
then take effect.

Use **Draw rule area** to assign many signals at once. Choose a rectangle
or toggle **Shape** for a polygon. Attach the net class flag to the
border. The project includes wires and buses crossing the area, pins and
label attachment points on or inside it. A caption drawn across the
border has no effect on its own. Rule areas preserve their vertices
independently of dash style, rotation and reflection. Group an area with
its flag to move them together. A flag left behind with no other
attachment raises a project error. A flagged area without nets raises a
warning.

### Component classes

To group packages for placement or PCB rules, add a `Component Class`
property on a symbol or choose **Components** in the **Class flag** tool.
Place the flag's stem on a rule area border. The project includes symbols
whose bounds touch or overlap the area, including pins and visible reference
and value fields. Caption widths are estimated, so check the membership
when a field just grazes a border. A detached flag raises an error and an
empty area raises a warning.

Every gate of one package shares its classes. Multiple flags, overlapping
areas and explicit fields contribute to one set. A flag can apply several
times to a repeated drawing without joining those instances electrically.
Use the **Components** tab to search by class. The sheet netlist, project
netlist and check report list the resolved names in `component_classes`.
Names come from the sheet after instance overrides. Editing a flag or
moving a part recomputes membership without writing new symbol fields.

See the [divider example](drawing.md#add-a-set-of-graphics-from-json) and
[KiCad's component class documentation](https://docs.kicad.org/10.0/en/eeschema/eeschema.html#component-classes).

### Differential pairs

The optional top-level `pairs` array accepts objects like
`{"name":"USB","positive":"root:D+","negative":"root:D-","gap_nm":160000,"skew_nm":500000}`.
Pair members must resolve to different nets. A net can belong to one pair.
The KiCad project carries width, clearance, via geometry and differential
gap assignments. The JSON netlist also records impedance, maximum length
and skew targets. Board geometry is needed to verify those targets.
Keep the `.net.json` beside the KiCad project when reimporting a bundle.
The importer checks the root ID and resolves pair members against the
current schematic. See [KiCad project import](interchange.md#import-an-entire-schematic-hierarchy).

Project ERC checks reference collisions, missing or repeated port bindings,
shorted top-level signals, conflicting globals, drive conflicts,
power sources, input drive, ambiguous class selectors, conflicting rules
and invalid pairs. Checks on each drawing still cover wiring, symbols,
footprints and no-connect markers. A warning can identify an interface
whose declared direction lacks a corresponding source. Run
`--project-check` again after changing a binding.

`--project-report DESIGN.rookpro NEW.json` captures the compiled netlist
and diagnostics together, even with electrical errors. This is a review
snapshot. For instance, compare the `nets[].pins` groups against another
editor after importing a design with missing footprints. Each issue records
its severity, message, drawing coordinates in nanometres and, when available,
sheet instance, object ID, reference, unit, rule, pad or wire end. The
`target` field identifies a reviewable issue. The `exclusions` array
includes the reason and whether the target still exists.
`errors` and `warnings` count all findings.
`truncated` indicates that the list omits some findings. The command succeeds
when it can compile the project and create a fresh file. Use
`--project-check` for a failing exit status on electrical errors.
`--project-netlist` still requires a clean error count.

Choose **Actions → Export schematic for review** on any project tab or run
`--project-schematic DESIGN.rookpro NEW_DIRECTORY`. This writes a KiCad
project, its drawings and local symbol library, plus the same diagnostic
snapshot in `RookCAD.net.json`. Save open sheets first. Review copies can
contain electrical errors and unresolved footprint links. They omit the
BOM and footprint libraries. Use `--project-bundle` for the checked handoff.

For a project imported from KiCad, **Actions → Update KiCad project in a copy**
keeps source records and the original file layout. [Project updates](interchange.md#update-a-kicad-project-in-a-copy)
can keep repeated channels shared or split out a channel with different
component values. Select the same source revision used for import.

Driver conflicts, pin compatibility, input drive and power checks use the
complete project net. Each diagnostic follows the rule severity, pin-pair
matrix and exclusions on the drawing that owns the reported terminal.
Conflicting pairs are checked in manifest order and then in drawing order.
The later terminal receives the most severe applicable conflict. Power
flags count as sources in that same order. Repeated instances inherit the
drawing's exclusions by persistent component ID and pad number. You can
also [exclude a finding on one instance](electrical-rules.md#review-one-project-instance)
from **Checks** and restore it from **Exclusions**.

Each project net gets at most one undriven input and one missing power
source result. These point to the first unwaived terminal with the highest
severity. Excluding that terminal leaves the others checked. A local alias
uses the drawing's conflicting-label policy. When a port itself joins two
separate global rails, the stricter policy of its two sheets applies.
Accidental bridges between distinct top-level nets are always errors.

## Terminal authoring

These commands create a fresh project that reuses the example drawings.
Run them from the repository root with a new manifest path.

```sh
project=board.rookpro
./rookcad --project-init "$project" examples/hierarchy/headers.rooksch
./rookcad --project-add "$project" root/left examples/hierarchy/filter.rooksch 100
./rookcad --project-connect "$project" root/left INPUT IN1 in
./rookcad --project-connect "$project" root/left OUTPUT OUT1 out
./rookcad --project-duplicate "$project" root/left root/right 100
./rookcad --project-connect "$project" root/right INPUT IN2 in
./rookcad --project-connect "$project" root/right OUTPUT OUT2 out
./rookcad --project-field "$project" root/right R1 Value 2k
./rookcad --project-ref "$project" root/right R1 R220
./rookcad --project-alias "$project" INPUTS 'IN[1..2]'
./rookcad --project-class "$project" Signal 'root:@INPUTS' 250000 200000
./rookcad --project-check "$project"
```

The first drawing passed to `--project-init` becomes `root`. Additional
filenames create independent top-level sheets named after their file stems.
The commands below edit the specified manifest in place. The complete
argument list is available with `--help`.

| Command after `./rookcad` | Effect |
| --- | --- |
| `--project-blank DESIGN ID NEW.rooksch [OFFSET]` | Create an empty source and attach it |
| `--project-offset DESIGN ID OFFSET` | Change the offset of one instance |
| `--project-rename DESIGN ID NEW_ID` | Rename a branch or move it to a new parent |
| `--project-detach DESIGN ID` | Detach a branch while keeping its source files |
| `--project-disconnect DESIGN CHILD LOCAL` | Remove a binding by its full local expression |
| `--project-global DESIGN SIGNAL` | Make every occurrence global |
| `--project-pair DESIGN PAIR POSITIVE NEGATIVE GAP_NM` | Create or update a pair |

## Copies and exports

Every command below requires a new output file or directory.

```sh
./rookcad --project-annotate board.rookpro unique.rookpro
./rookcad --project-annotate board.rookpro sequential.rookpro --reset
./rookcad --project-replace board.rookpro revised value 2k 2k2
./rookcad --project-replace board.rookpro renamed label IN1 LEFT_INPUT
./rookcad --project-flatten board.rookpro combined.rooksch
./rookcad --project-bundle board.rookpro board-output
```

- **Annotation** preserves locked packages. By default it keeps unique
  references and repairs collisions. `--reset` numbers unlocked packages
  sequentially by prefix. The new manifest still points at the original
  drawings.
- **Replace** creates a portable directory containing `Project.rookpro` and
  one drawing per distinct source. Choose `value`, `label`, `footprint`,
  `mpn`, `note`, `custom` or `all`. Matching is exact and case-sensitive
  unless `--contains` requests substring replacement. Reference numbers
  have separate commands. A label change updates bindings and selectors.
  If connectivity changes, the copy is discarded.
- **Flatten** packs drawings on one canvas with qualified local net names.
  It verifies a one-to-one mapping between the original and flattened
  connections. A qualified name must fit a 192-byte label. Name collisions,
  coordinate overflow and excess single-sheet geometry fail the export.
  The combined drawing uses the first top-level drawing's grid and ERC
  settings. The exporter remaps exclusions to each instance, warns about
  differing rule settings and skips stale exclusions with a warning.
- **KiCad bundle** uses a new directory, includes each instance as a distinct
  downstream sheet, and checks the combined circuit and footprints first.
  The combined model must fit single-sheet limits. A flat design with
  multiple top-level sheets gets a generated root page. Native project
  port groups become ordered scalar sheet pins. Complete placed blocks
  keep their locations. Compatible bus groups become KiCad buses and
  entries. Modified layouts, complex literal names and wiring collisions
  retain separate scalar contacts and graphical strokes. Any child without
  a compatible placed block receives a generated sheet symbol. Shared
  native drawings remain separate downstream pages so each can carry its
  own values.
- **Project PDF** uses `--project-pdf DESIGN.rookpro NEW.pdf` to print all
  instances with their resolved references and values.

The project format supports 4096 sheet instances, 65536 physical symbol
units and up to one million expanded port bindings. The navigator displays
up to 65536 rows per tab. Headless checks count all issues and print the
first 100000 diagnostics. Project files have a 16 MiB limit. Unknown schema
fields are rejected to protect settings written by newer versions.
