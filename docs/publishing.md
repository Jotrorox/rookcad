# Publishing drawings, assembly variants and releases

Open **Commands → Publish drawings and variants**. For a first run, open the
[power supply](../examples/supply.rooksch), load
[supply.json](../examples/publishing/supply.json) and use the arrows beside
**Assembly variant** to choose **No indicator**. The preview crosses out
R1 and D1. Choose **Publish release package…** and select a new folder name.
The original sheet and its undo history stay unchanged.

## Configure output in the editor

- **Drawing** sets the title block, paper, orientation, page numbers, frame,
  color and pin legends. The preview uses the same fitted geometry as the
  drawing, including embedded images. It omits very small text. To keep the
  dialog responsive, a preview pauses above 2,048 placed objects, 4,096
  wires, 4,096 pins, 512 images or 32,768 strokes. Repeated symbols count
  each time they appear. These preview limits do not apply to exports.
- **Parts list** controls the CSV columns, grouping, sort, separator and
  inclusion of DNP (do not populate) parts. Separate column names with a
  vertical bar, for example `References | Quantity | Manufacturer | MPN`.
  Clear **Group by** to get one row per physical package.
- **Variants** changes a part for a particular assembly. Select a symbol
  before opening the dialog to prefill the reference. Enter an existing or
  new variant name, choose a reference, then set population, BOM inclusion
  or a substitute value, footprint or MPN. Choose **Apply override**.
  **Revert** restores the last applied version of that reference.
  **Use original** and blank alternative fields inherit the schematic.
- **Save a copy…** writes a reusable JSON file with all page options,
  variables, variants and the selected variant. Settings live in the editor
  session until you save them. Loading a new sheet resets them. Save a
  settings copy after 16 distinct unsaved part changes to continue adding
  overrides. The saved file can describe an entire assembly.
- **PDF**, **SVG**, **BOM CSV**, **Netlist** and **Pin CSV** use the current
  sheet. The file worker keeps the exact sheet revision and settings from
  when you started the export. If the source JSON changes before the worker
  reads it, reload the settings and retry.
- **Project PDF** uses the saved project, compiling each repeated channel
  with its own references, parameters and overrides. Save pending schematic
  changes first. With a project open, **Sheet release…** publishes just the
  active sheet and **Project release…** produces a complete set.

Enter applies a field, Tab or Shift+Tab moves through fields and Esc
cancels the field or closes the dialog. Shift-click cycles back through
paper sizes, assembly options and variants. Ctrl (Cmd on macOS) plus O loads
settings, Ctrl+S saves a settings copy and Ctrl+Enter publishes a sheet
release.

## Placed properties

The drawing includes [visible component fields](productivity.md#placing-component-fields)
with their positions, alignment, orientation, dimensions, emphasis and
color. Reference text can link to the datasheet, and visible custom fields
containing web URLs link to those addresses. The preview skips small type.
The screen, SVG and PDF use the editor's available fonts and line weights,
so glyphs and text extents can differ from KiCad. The KiCad file retains
the specified font and stroke width. Hidden fields remain available to
parts lists, assembly variants and netlists.

## Reproduce a build

Use a fresh destination for each command. The first examples accept
`--demo` or a path to a `.rooksch` file.

```sh
./rookcad --pdf --demo review.pdf
./rookcad --svg examples/supply.rooksch review.svg examples/publishing/supply.json
./rookcad --parts-list --demo parts.csv examples/publishing/supply.json "Alternate indicator"
./rookcad --netlist --demo nets.json
./rookcad --pin-list --demo pins.csv
./rookcad --release --demo release-dark examples/publishing/supply.json "No indicator"
```

The [three-sheet project](../examples/publishing/channels.rookpro) repeats
the same [indicator drawing](../examples/publishing/indicator.rooksch)
twice. The [project settings](../examples/publishing/channels.json) fit an
amber indicator on the first repeated channel and omit the second one.

```sh
./rookcad --project-pdf examples/publishing/channels.rookpro book.pdf examples/publishing/channels.json
./rookcad --project-release examples/publishing/channels.rookpro release-project examples/publishing/channels.json "Single indicator"
./rookcad --parts-list examples/publishing/channels.rookpro project.csv examples/publishing/channels.json "Single indicator"
```

`--pdf` and `--release` also recognize a `.rookpro` input. A project
parts list, pin list or netlist uses the combined design after checking
that the flattened net partition matches the original project. Use
`--project-netlist` for the hierarchy-specific netlist with routing constraints.
Use [supplier pricing](managed.md) with the same settings and variant to
cost the selected population.

All publishing commands accept an optional settings path after the
destination and a variant name after that. A command-line variant overrides
the saved choice. Pass an empty string as the last argument to export the
base population. An existing output is never overwritten. The CLI returns
zero on success and a nonzero status on invalid input or an export failure.

## Release contents

| File | Contents |
| --- | --- |
| `Schematic.pdf` | Searchable vector pages, bookmarks, clickable HTTP(S) datasheets on references, and links between labels of the same electrical net. |
| `Schematic.svg` | A single-sheet vector drawing with selectable text and links. Multi-page releases use `Sheet-001.svg`, `Sheet-002.svg` and so on. Keep these files together for cross-page links. |
| `BOM.csv` | Grouped package counts and selected fields for the chosen variant. A package with several symbol units counts once. |
| `Netlist.json` | Physical packages, fields, population, board and BOM flags, and each net's connected pin occurrences. |
| `Pins.csv` | One row per terminal with net ID, name, reference, unit, pin number, pin name, electrical type, no-connect and DNP state. |
| `Release.json` | Build metadata, variant, counts, DNP references, sheet names, file list and electrical warnings. Written last as a completion marker. |

Net IDs identify connected groups **within this export**. Distinct unnamed
nets have distinct IDs. Pin numbers remain strings, including values such
as `A1`. Unpopulated parts remain in the electrical drawing and connectivity.
A component excluded from the BOM is omitted even when DNP rows are enabled.
These checks include [rule areas](drawing.md#set-assembly-rules-for-an-area).
In the netlist, a nonzero `area_rules` records the combination of exclusions
as a sum of 1 for DNP, 2 for no BOM, 4 for no PCB and 8 for no simulation.
The per-package Boolean fields include both direct and area settings.

A drawing can be published for review with electrical issues. Production
netlists, pin lists and release packages require clean electrical checks.
When a [footprint library](footprints.md) is available, publishing verifies
pad numbers on the selected assembly. Without a configured library the
CLI reports that it skipped pad verification. A successful export alone
does not establish that the footprint geometry is suitable for manufacture.

The PDF writer uses standard Helvetica for printable ASCII. Unicode text
uses an embedded, searchable TrueType face from the host. If a glyph is
missing, set `ROOKCAD_PDF_FONT` to an embeddable, standalone, non-variable
TrueType font covering the text. One face must cover all Unicode runs.
Complex-script shaping and color emoji are unsupported. Each output file
is limited to 240 MiB.

## Settings reference

The JSON keys are optional and case sensitive. RookCAD rejects duplicate
or unknown settings, invalid pages, ambiguous designators and overrides
that do not match a package. Store a settings file alongside the design
to make repeated builds use the same metadata.

| Keys | Accepted values and defaults |
| --- | --- |
| `title`, `project`, `company`, `author`, `revision`, `date` | Text. The default title is `Circuit schematic`. Other fields start empty. |
| `paper`, `orientation` | `A0` through `A5`, `Letter`, `Legal` or `Tabloid`. Use `landscape` or `portrait`. Default is A4 landscape. |
| `page`, `pages` | Integers from 1 to 65535. Both default to 1. Projects automatically number pages in manifest order. |
| `frame`, `monochrome`, `pin_names`, `pin_numbers` | Booleans. All except monochrome default to true. A hidden library pin or disabled library legend stays hidden. |
| `columns` | Up to 32 unique column names. Defaults to References, Quantity, Value, Footprint and MPN. |
| `group_by`, `sort_by`, `descending` | The default group is Value, Footprint and MPN. References sort naturally in ascending order. `[]` disables grouping. |
| `separator`, `include_dnp` | Comma, semicolon or tab. Defaults to comma and fitted parts only. Including DNP parts adds a DNP column if needed and keeps their quantities separate. |
| `variables` | A map of names to text. Titles and note text support one pass of variable substitution. Unknown variables remain visible. |
| `variants`, `variant` | A map of variant names to reference overrides and an optional selected name. Empty selection uses the base design. |

Built-in variables are `${TITLE}`, `${PROJECT}`, `${SHEET}`, `${COMPANY}`,
`${AUTHOR}`, `${DATE}`, `${REVISION}`, `${PAGE}`, `${PAGES}` and
`${VARIANT}`. The sheet variable is the instance path in a project.
The variant variable is empty on a base build. Built-ins take precedence
over user variables.

Additional BOM columns can name a custom property, `Symbol`, `Datasheet`,
`Description`, `On board`, `Variant` or `DNP`. A placed field overrides a
library default. A grouped column containing different member values
prints `(varies)`. Add that field to the grouping to keep the rows separate.

Variant keys use the final reference after project numbering. RookCAD
applies a change to every unit of the same package. Overrides support
`value`, `footprint`, `mpn`, `dnp`, `exclude_bom` and `fields`. The last is
a map of custom field names to text, for example a substitute
`Manufacturer`. Each part can store 256 fields with names up to 64 bytes
and values up to 512 bytes. Keep settings files within 16 MiB and 1024
variants.
