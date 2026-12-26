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
manufacturer, MPN, description, value, footprint, approval state and lifecycle.
It shows each ID's newest revision first.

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
