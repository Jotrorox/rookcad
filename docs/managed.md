# Component catalog and supplier feeds

The catalog is a local, versioned JSON file. You can keep it with a project
or share it across projects using version control. The bundled
[example](../examples/managed/catalog.json) uses fictional manufacturers,
inventory and prices. These examples create new files and leave the input
catalog unchanged.

```sh
./rookcad --catalog examples/managed/catalog.json
./rookcad --catalog examples/managed/catalog.json "approved 1k"
./rookcad --revise examples/managed/catalog.json examples/managed/approval.json approved.json
./rookcad --quotes approved.json examples/managed/quotes.csv priced.json
```

Search checks every space-separated word, ignoring ASCII case, across ID,
manufacturer, MPN, description, value, footprint, approval state, lifecycle,
supplier and SKU. Supplier terms must match the same offer. Search shows
each ID's newest revision first.

## Component revisions

A catalog needs `version` 1, a single three-letter uppercase `currency`, a
`components` array and optionally an `offers` array. The component ID stays
constant across revisions. Each component requires the following fields.

| Field | Meaning |
| --- | --- |
| `id`, `revision` | Internal part ID and positive integer revision |
| `state` | `draft`, `approved` or `retired` |
| `lifecycle` | `active`, `nrnd`, `eol`, `obsolete` or `unknown` |
| `manufacturer`, `mpn` | Manufacturer name and exact ordering code |
| `prefix`, `value`, `footprint` | Reference prefix, schematic value and library-qualified footprint |

Optional fields are `description`, `datasheet`, `author`, `reason` and
`alternatives` (up to eight other managed IDs). The
[revision command](../examples/managed/approval.json) accepts a complete
component record with an author and reason. Use revision 1 for a new ID and
increment the latest revision by one for every subsequent change, including
an approval or retirement. A draft leaves the previous release available.
Retirement blocks fallback to an older release. Approval records are for
review within your team. File access and reviewer authorization are managed
by your version control system.

## Import supplier quotes

Export your supplier data to [the CSV layout](../examples/managed/quotes.csv).
All twelve columns are required but their order can vary. Use UTF-8, comma
separation, decimal points and ISO dates. Represent each price break with
one row. The `Minimum` column is the start of the price break, `MOQ` the
smallest order and `Multiple` the package increment. Unit prices allow up to
six fractional digits. Stock, MOQ, multiples, price thresholds and lead days
are integers. All rows for a supplier SKU must agree on part, stock, date,
lead time and order constraints.

An import replaces every old price break for each supplied SKU. Other
offers remain unchanged. A change of SKU identity, older quote date, unknown
part or currency mismatch rejects the entire file. Stock and prices are
snapshots. Refresh them by importing a newer feed. No provider account or
network connection is required.

## Source an assembly

```sh
./rookcad --source examples/supply.rooksch priced.json sample.csv 10 examples/managed/population.json sample
./rookcad --source examples/supply.rooksch priced.json alternate.csv 10 examples/managed/population.json alternate
```

After the output path you may provide the number of boards (default 1),
a publishing settings file and a named assembly variant. The sample recipe
deliberately leaves U1 and J1 without ordering codes so you can see how
missing quotes affect the subtotal. If you skip the settings, sourcing uses
the values and MPNs saved in the schematic.

One physical package contributes one part, regardless of how many units
it spans. Do-not-populate and BOM-excluded parts are omitted. An inconsistent
multi-unit assignment or duplicate reference rejects the report. References
are grouped by purchasing metadata and ordered naturally within each line.
A manual MPN can match a unique catalog entry. Use a `Manufacturer` field
when vendors share an ordering code. Assigning a managed component also
stores its `ManagedID` and `ManagedRevision` fields. A changed value, prefix,
MPN or footprint that disagrees with this revision is marked for review.
An approved older revision stays visible when a newer one is available.

The report chooses the cheapest in-stock extended cost for a line using a
single supplier SKU, including MOQ, pack rounding and optional extra units
at a cheaper price break. Ties favor fewer parts, then shorter lead time.
The total excludes shipping and taxes. The report lists each quote date
and reserves available stock for earlier lines. It neither splits orders
across suppliers nor optimizes a whole purchase order. When any line lacks
a price the summary is labeled **Quoted subtotal**. Check lifecycle and
catalog status even when a price is available.

An explicitly listed alternative can appear if its current approved record
is active, matches prefix, footprint and value, and can supply the line
from remaining stock. Alternatives are independent suggestions and never
change the design or total. Verify electrical equivalence before substitution.

## Repeat a batch of edits

```sh
./rookcad --apply --demo examples/managed/assign.json assigned.rooksch priced.json
./rookcad --source assigned.rooksch priced.json assembly.csv 100
```

A [script](../examples/managed/assign.json) contains `version` 1, an optional
decimal project ID string and up to 4096 `steps`. Steps run in order against
an independent copy. Any failed step cancels the whole script. The CLI
creates a new sheet only after the final validation. Scripts contain data
only, with no executable code, external commands or file access.

Each step uses `select` with exact matches. Combine any of the following
selectors to narrow the match.

* `kind` defaults to `part`. Use `note` or `label` for text or named nets.
  Use `drawing` or `flag` to count or move artwork or power flags.
* `id` is the permanent decimal object ID as a string. `ref` is the full
  reference, for example `R1`. `prefix`, `unit`, `value`, `mpn`, `footprint`
  and `dnp` match their corresponding properties.
* `field` and `equals` together match a custom property. Only property
  names ignore ASCII case.
* Use `{"all":true}` alone to select every physical part.

Set `expect` to the required number of matching packages (default 1).
Omit the operation for a count assertion. Otherwise specify one operation.

* `assign` requires a catalog, an `id` and an explicit current, approved
  `revision`. The reference prefix must match. Existing nonempty values
  and footprints must match. All units get the same assignment.
* `set` accepts `value`, numeric `number`, `mpn`, `footprint`, `dnp`,
  `exclude_bom`, `exclude_board`, `exclude_sim` and `fields`. Use null to remove an existing
  property inside `fields`. Each instance can hold up to 256 named fields.
  A name can use 64 UTF-8 bytes and a value can use 512 UTF-8 bytes. See
  [component properties](editor-guide.md#component-properties) for reserved
  names and editing controls. Write `"unlink":true` before changing a managed
  value, footprint, MPN or manufacturer. It removes the managed ID and
  revision. Notes and labels allow only a value edit.
* `appearance` edits the position and lettering of one named field on each
  matching unit. For this operation `expect` counts units, including each
  gate of a multi-unit device.
* `move` requires exactly one matching object or symbol unit. Set relative `dx_nm`
  and `dy_nm` offsets, absolute quarter-turn `turn` (0–3) or `mirror`.
  Wiring follows the symbol. Edits that change pin connectivity fail.

An independent assertion step takes the form `{"assert":"clean"}`.
Use `erc` for zero electrical errors, `clean` for zero warnings and errors,
or `approved` to check all fitted BOM entries against the supplied catalog.
Unknown keys, duplicate keys, invalid references, edits to locked parts and
inconsistent packages fail the transaction.

## Field appearance in a script

The [fields example](../examples/managed/fields.json) adds a tolerance,
places it next to R1 and emphasizes both capacitor references.

```sh
./rookcad --check-script --demo examples/managed/fields.json
./rookcad --apply --demo examples/managed/fields.json labelled.rooksch
./rookcad --capture "$PWD/fields.png" sheet labelled.rooksch R1 fields Tolerance
./rookcad --diff --demo labelled.rooksch fields.html
```

Set `appearance.field` to `Reference`, `Value`, `Footprint`, `MPN` or an
existing custom property name. All other keys are optional. A missing
field or invalid setting on any unit cancels the script.

| Setting | Meaning |
| --- | --- |
| `reset` | `true` starts with this field's defaults before applying the other settings. |
| `visible`, `show_name`, `bold`, `italic`, `vertical` | Boolean display settings. |
| `align`, `valign` | Page alignment. Use `left`, `center`, `right` and `top`, `center`, `bottom` respectively. |
| `follow`, `manual` | Follow future symbol rotations or protect the placement from Arrange. |
| `x_nm`, `y_nm` | Both offsets from the symbol origin, positive right and down. Use `"auto":true` instead to clear the position. |
| `height_nm`, `width_nm`, `stroke_nm` | Integer dimensions up to 20,000,000 nm. Height must be positive. Width and stroke accept zero for automatic sizing. |
| `color`, `face` | Six RGB digits with optional `#`, and the KiCad font name. Empty strings restore the defaults. |

## Check an assembly before release

```sh
./rookcad --check-script --demo examples/managed/preflight.json priced.json examples/managed/population.json passives
./rookcad --source --demo priced.json passives.csv 10 examples/managed/population.json passives
```

`--check-script` runs an entire script on an in-memory copy, including
any proposed edits. A failure reports the step number and returns a
nonzero exit status. It writes no files. The catalog is optional. Supply
a catalog, settings file and variant name to check a particular assembly.

The [preflight example](../examples/managed/preflight.json) checks the
fictional passives-only variant of the sample board. The order costs
EUR 1.515000 for ten boards and must stay within the EUR 1.60 budget.
An object-valued `assert` needs a positive `boards` count. It requires a
nonempty assembly with available stock and active, current approvals.
It can also set a minimum quote date (`quoted_since`), a lead-time limit
(`max_lead_days`) and a `budget` string paired with the catalog `currency`.
The limits check the offers selected by the same cost calculation as
`--source`. A stale quote fails even when a more expensive, more recent
offer exists.

## Discuss a sheet

```sh
./rookcad --annotate --demo - examples/managed/note.json discussion.json
./rookcad --annotate --demo discussion.json examples/managed/resolve.json resolved.json
```

A [review](../examples/managed/review.json) is a versioned JSON sidecar,
so discussion can evolve independently of the design. Supply `-` to begin
a new one. Each command appends one event and writes a new file.
Every [event](../examples/managed/note.json) needs `action`, `author` and
`text`. An RFC 3339 `at` timestamp is optional for a new event and defaults
to the current UTC time. Imported histories require timestamps.

* `open` needs the decimal string `object` ID of a symbol, text object,
  label or wire in the current sheet. Include a string `pin` to anchor the
  comment to a numbered terminal. The anchor must be unambiguous.
* `reply` and `resolve` take a numeric `thread`. Threads are numbered from
  1 in the order they were opened. Use `reopen` to resume a resolved thread.

Anchors follow object IDs and pin numbers through movement and reannotation.
Removing a target leaves its discussion visible as an orphan. Opening a
review checks the sheet project ID and its KiCad UUID if supplied.

## Use the editor

Open **Commands** and search for **catalog**. Choose the example catalog
JSON or your own file. Search by typing, then use the arrow keys to browse
revisions. To assign a component, select its schematic symbol before
opening the catalog. **Fits selection** filters to current approved
revisions with compatible value, prefix and footprint. **Alternatives**
shows the selected part’s explicitly listed compatible active replacements,
including options that may be out of stock. Review the MPN, lifecycle,
stock and electrical suitability before choosing **Assign to part**.

The quantity field calculates an offer for that many units. Use the
**tiers** button to inspect individual supplier price breaks and cycle
back to the recommended offer. **Import quotes** accepts the supplier CSV
format. **Import revision** accepts the complete JSON component record.
Both operations require a fresh output filename and load the resulting
catalog into the panel. **Source CSV** uses the quantity as a board count
for the whole fitted assembly. To price a named variant in the editor,
choose it under **Publish drawings and variants** and apply your overrides
before opening the catalog. The catalog shows the selected CSV variant.
Assignments and batch edits always affect the base sheet.

**Run batch edit script** applies an entire JSON script as one undo step.
Load the catalog first if the script uses managed assignments. Neither
assignment nor batch editing saves your sheet automatically.

Select a symbol, text object, label or wire and choose **Review sheet and
add comments**. Use **Open review** to continue an existing JSON discussion.
Choose **New comment on selection** to start a thread, optionally on a
specific pin number. Type an author and a message. **Save comment**,
**Save reply**, **Resolve** and **Reopen** each ask for a new filename.
Canceling the file dialog leaves the discussion unchanged. Use **Show
target** to select a comment's anchor on the sheet. Up and Down move
between threads. Left and Right step through the messages of a thread.
Use Page Up and Page Down to read long messages, or cycle through pages
with the page counter. **Copy message** includes every page.

Tab moves between text fields. Use Command or Control with A, C, X or V
for whole-field selection, copy, cut and paste. Escape closes the panel
and discards an unsaved message. Dropping a catalog or discussion JSON
onto its panel loads the dropped file.

## Compare revisions and publish a review

```sh
./rookcad --diff --demo assigned.rooksch changes.html
./rookcad --review --demo examples/managed/review.json review.html
```

Open the HTML file in a browser. Each file embeds the drawing and its
viewer, with no external assets or network access. Select an entry to zoom
to the affected geometry or a marker to find its discussion. Drag to pan,
scroll to zoom and press **F** to fit the sheet. Use **/** to search by
reference, MPN, author or text. The comparison offers **Before**,
**Overlay** and **After** views. Dashed geometry marks earlier positions.

The comparator requires two versions of the same native sheet. It matches
permanent object IDs so reference changes and moves remain edits. It treats
reordered objects, reordered custom fields and reversed wire endpoints as
equivalent. It compares placed symbol graphics and metadata, terminal names,
roles, alternate functions, no-connect marks, instance fields, flags,
package membership and grid settings. Field changes include position,
visibility and lettering. Area changes list inherited assembly settings on
affected components. The drawing uses comparison colors, with authored
field colors in the change details. Drawing entries also detail changed
text, geometry, color and line styles. A sheet settings entry details changes
to electrical rule levels, pin pair overrides and the reasons for individual
exclusions. A separate connectivity comparison matches
physical terminals by object ID and pin number, so changes in net membership
or net labels can flag parts that did not move. A deleted and newly drawn
object has a different identity and appears as a removal and an addition.

In the editor, **Compare sheet revisions** compares an earlier native file
with the current sheet, including unsaved edits. In the review panel,
**Export HTML** includes the current drawing and saved messages. The
export is a read-only review aid. Use the JSON discussion to continue
editing. The comparison covers one sheet at a time. It omits unplaced
library records and separate settings files.

## Keep and recover sheet versions

```sh
./rookcad --snapshot assigned.rooksch assembly-01 "Added manufacturer assignments"
./rookcad --history .
./rookcad --restore assembly-01 recovered.rooksch
./rookcad --diff assembly-01/sheet.rooksch recovered.rooksch recovery-check.html
```

**Save version snapshot** writes a new folder containing the complete
current native sheet, including unsaved edits, as `sheet.rooksch`.
`revision.json` records the UTC timestamp, project ID, object counts,
descriptive message and SHA-256 checksum. The editor uses the folder
name as its message. The CLI accepts an optional single-line message
of up to 512 UTF-8 bytes.

**Restore snapshot to a new sheet** asks you to choose `revision.json`
and a fresh output filename. Restore checks the stored bytes against
the manifest and validates the sheet before writing an exact copy.
This also works on the CLI with the snapshot folder as input. Use
`--history` on the parent directory to list snapshots newest first and
check each checksum. It returns a nonzero exit code for damaged sheets
and skips directories without a valid manifest.

A snapshot covers one native sheet and its embedded definitions. Keep
the catalog, reviews, variants, other sheets and project settings in
version control alongside it. The checksum detects accidental damage.
Access control and protection against deliberate changes are handled
by your storage or version control system.

## Combine offline review branches

Two reviewers can start from the same discussion file, save independently
and combine their comments without sharing a network service.

```sh
./rookcad --annotate --demo discussion.json examples/managed/reply.json left.json
./rookcad --annotate --demo discussion.json examples/managed/note.json right.json
./rookcad --merge-review --demo discussion.json left.json right.json combined.json
./rookcad --review --demo combined.json combined.html
```

The merge verifies that both branches preserve every event in the base.
Use `-` for the base when both reviews began empty. Identical initial
events appear once. New threads on the right receive fresh numbers, with
all their replies and state changes remapped. Concurrent replies on the
same open thread are retained in branch order. A resolution or reopening
that overlaps an edit on the other branch stops the merge and identifies
the thread. Inspect both histories before reconciling that decision.
