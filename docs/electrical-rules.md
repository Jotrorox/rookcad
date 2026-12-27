# Electrical checks

Press **I** to see a list of results. Choose a result to center the sheet on
that object and highlight the net. **Review and configure** or **Tab** opens
the full panel. You can also search **Commands** for *electrical rules*,
*pin conflict matrix*, *review and exclude*, or *electrical exclusions*.

## Feedback on the sheet

Hover a wire, pin or signal label to highlight its net. A selected wire or
a net highlighted with **H** takes priority. Starting a wire on a conductor
keeps that net highlighted while you route. Crossing another conductor
does not join it.

Zoom in with the selection tool active to see red error badges and orange
warning badges. Hover **!** for the target, rule and suggested next step.
Click the badge to open **Issues** at that result. Nearby results share a
badge, with errors first. The canvas shows up to 128 badges at once and
hides them during edits and while analysis is pending. **I** lists all
active results, including those outside the current view.

Both result lists show a suggestion for the selected rule. In **Issues**,
choose the relevant button or press **F2** when offered to start a wire
at a flagged connection, edit a reference, value or signal name, or
choose a footprint. The editor focuses the exact target and opens its
normal tool. Finish the edit to apply it or press **Escape** to cancel.
Opening a tool leaves the issue active until the checks pass.

## Review a design

1. On **Issues**, select **All issues**, **Errors**, or **Warnings**. Select
   a row and choose **Show on sheet** to inspect the component or wire.
2. On **Rule severity**, select a row. The two right columns give the standard
   and effective severities. Choose **Default**, **Ignore**, **Warning**, or
   **Error**. A mint dot marks a local override.
3. On **Pin types**, choose the intersection of two electrical roles. Changing
   a cell changes both halves of the matrix. The two selected roles and the
   effective result appear below the grid. A pair override takes precedence
   over the general multiple-driver or pin-conflict setting. The **Pin
   conflict severity limit** caps all matrix results. Set it to **Warning**
   to demote errors, or **Ignore** to turn off pair checks while preserving
   the matrix. **Default** and **Error** remove the cap.
4. To record a specific exception, select an issue, choose **Exclude…**,
   and enter a reason. **Exclusions** shows the component or wire ID,
   the pad number or wire end, the rule and the reason. Choose **Restore
   check** to remove that exception.

Use the arrow keys to navigate, Enter to cycle a severity or apply the
selected action, Tab to change section and Escape to close. In the issue
list, **X** begins a new exclusion. All settings and exclusions are saved
with the sheet and participate in undo and redo. **Reset all rules** leaves
the exclusions intact. Import replaces both settings and exclusions.

An exclusion is tied to the object's persistent ID and, for pin diagnostics,
its physical pin number. Reannotation, movement and changing the order of
pins leave it attached. A replacement with a different ID starts without that
exception. Deleted objects may leave inactive exclusions in the list for
review. Reasons are single-line UTF-8 text up to 256 bytes.

## Defaults

| Level | Rules |
| --- | --- |
| Error | Duplicate reference or pad, conflicting labels, connected no-connect pin, multiple strong drivers, unresolved symbol, missing footprint, inconsistent package units |
| Warning | Dangling wire, open pin, unpowered supply, empty value, missing unit, undriven input, incompatible switched outputs, unattached power flag or no-connect marker |
| Ignored | Off-grid symbol origins or electrical endpoints, unattached labels, unspecified electrical types, isolated wire runs, four-way wire junctions and the signal-name checks below |

A lone input can have both an open-pin and an undriven-input result. Adding
a label can resolve the first while the net still lacks a driver. A power
flag declares an external power source at that connection. Separate flags
do not create a shared net. Legacy hidden power inputs with a nonempty pin
name other than `~` join the same named rail. The off-grid rule checks
the current snap grid and ignores drawing annotations.

The input check accepts a signal or power output, a bidirectional or
tri-state driver, or a passive bias. An open-collector output alone still
needs a source or pull-up. A supply symbol with **Require source** enabled
acts as a power input. The checker looks for a power output or a power flag
on the entire net, including connected sheets.

The pin matrix covers 12 types. The default checks strong outputs against
one another. It warns about a strong output paired with a switched output,
a power output driving a bidirectional pin and an open collector paired
with an open emitter. Independent checks still apply to
no-connect markers and power inputs. [Project checks](hierarchy.md) resolve
drivers across sheet boundaries. Run them before releasing a design with
sheet ports. A local sheet can legitimately depend on a source on another page.

## Wiring and signal names

Use **Configure electrical rules** to enable the following optional checks.
The table uses the same keys as `--set-rule` and JSON reports.

| Rule | What to inspect |
| --- | --- |
| `off_grid_endpoint` | Electrical pins, wire ends, bus segments and entry ends off the connection grid. A symbol reports its first unwaived contact. |
| `isolated_wire` | An unnamed run with no terminals, including a run made of several bends. |
| `four_way_junction` | A junction with four connected wire arms. A crossing without a junction is ignored. |
| `label_without_connection` | A free label anchor, a label on a net without terminals or a bus breakout without a local destination. A child sheet pin can be a destination. |
| `label_one_pin` | A single local label with one terminal and no intentional open mark. |
| `single_global_label` | A global label with just one occurrence. |
| `local_global_collision` | A local label using the same spelling as a global label or power net. |
| `similar_labels` | Signal names that differ only by ASCII case. |
| `similar_power` | Power names that differ only by ASCII case. |
| `similar_label_and_power` | A label and a power name that differ only by ASCII case. |

Name checks compare exact spellings without renaming or joining conductors.
Generated sheet contacts and unused synthetic bus entries do not count as
authored names. The project checker resolves names and terminal counts
across instances, so a sheet report can differ from the project report.

## Intentional open ends

Press **Q** and click a pin, wire end or label to toggle its no-connect
mark. When several pads of one symbol share a point, clicking it toggles
all of them together. An isolated stack exports as a single cross. A wire
or another symbol at the same point still counts as a connection.
A mark on a pin follows that pin. The cross at the far end of a stub
is independently selectable. Dragging it with the wire attached keeps the
stub connected. Erasing it leaves the wire in place. Undo restores its
original position and identity.

A detached cross triggers `detached_no_connect`. A wire ending in a
cross must not connect multiple component pins. The
`no_connect_used` check follows labels and project connections into
other sheets. For example, a marked parent sheet port can terminate a
single unused pin on the child. Connecting a second pin makes this an
error. The JSON netlist identifies the intentionally open pin and the
KiCad handoff preserves the cross at its drawing position.

## Reports and reusable settings

The **Report…** button writes the current issue list as JSON, with stable
object IDs, coordinates in nanometres, references, pad numbers, explicit
settings and exclusions. **Export…** includes every rule and matrix cell
as a reusable JSON template. **Import…** validates the level names,
rule IDs, roles, duplicate settings and exception targets before applying
the file. Keep the `exclusions` array empty for a settings template intended
for other designs.

The single-sheet commands below create new files and leave existing outputs untouched.

```sh
./rookcad --erc-report examples/supply.rooksch
./rookcad --erc-report examples/supply.rooksch results.json
./rookcad --export-rules examples/supply.rooksch rules.json
./rookcad --apply-rules examples/supply.rooksch rules.json configured.rooksch
./rookcad --set-rule configured.rooksch open_pin Error strict.rooksch
./rookcad --pin-rule strict.rooksch output tri_state Error reviewed.rooksch
```

With a sheet that has a reported issue, use the one-based issue number
from the current report. When restoring, use the one-based *exclusion*
number from the report on the modified sheet.

```sh
./rookcad --exclude-issue prototype.rooksch 1 "Powered by test fixture" fixture.rooksch
./rookcad --erc-report fixture.rooksch
./rookcad --restore-issue fixture.rooksch 1 restored.rooksch
```

Use `--check` as the pass/fail command in a build. It also checks assigned
[footprint pads](footprints.md) when a footprint library is available.
`--erc-report` succeeds when it can produce a report, even if the report
contains errors. Rule settings and exclusions affect RookCAD's checks.
KiCad runs its own checks on exported files.

## Review one project instance

Use the **Project** result in the footer to open **Checks**. Select a row
with the arrow keys or its **…** menu. Choose **Exclude…**, enter a reason
and press **Enter**. Save the active drawing first. The editor checks that
the result, location and project are still current. The exception is saved
in the project's instance record. Another channel using the same drawing
retains its checks. Project structure problems such as a missing port
binding have no exclusion action.

The **Exclusions** tab shows the rule, reason and instance. Click an entry
to locate the object. **Restore…** re-enables the check, including when a
target has been deleted. A source drawing's own exclusions continue to
apply to all its instances. Manage those in **Electrical exclusions** on
the drawing itself.

To do the same from the terminal, copy the exact target string from
`--project-check --targets` or the `target` field of a project report.
Quote the string so spaces in instance names or pad numbers are preserved.
The exclude and restore commands update the named manifest in place.

```sh
./rookcad --project-check board.rookpro --targets
./rookcad --project-report board.rookpro review.json
./rookcad --project-exclude board.rookpro "$target" "Test fixture supplies this rail"
./rookcad --project-exclusions board.rookpro
./rookcad --project-restore board.rookpro "$target"
```

The target includes the instance path, persistent object ID, rule and
applicable pin number or wire end. Row numbers and reference changes
do not affect it. Renaming a branch preserves existing decisions and
changes the target strings. A newly duplicated channel needs a fresh review.

## KiCad project rules

A project import reads the sibling `.kicad_pro` once. All sheet instances
start with the same imported electrical policy. RookCAD maps the settings
for duplicate references, conflicting net names, open pins, dangling
wire ends, undriven input and supply pins, missing units, connected
no-connect flags, detached no-connect flags and the optional wiring and
name checks above. Imported connection-grid spacing is retained. Other
KiCad checks, such
as library synchronization, have separate semantics. Foreign exclusions
trigger an import warning and must be reviewed before waiving issues.

KiCad's symmetric 12 by 12 pin map is translated by electrical role. Invalid
tables produce a warning and leave the default matrix intact. The KiCad
`pin_to_pin` setting of `ignore` disables the matrix while retaining all
of its entries.

Standalone and project bundles write the corresponding explicit settings
to `RookCAD.kicad_pro`. Changing a matrix entry or a pair rule exports
the effective pin matrix. Unmodified designs leave KiCad defaults in place.
When multiple native sheets have different policies the top sheet determines
the exported project policy. Native exceptions stay with the source
sheet or project instance. Use the independent ERC report from each editor before release.
