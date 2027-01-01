# Independent manufacturing checks

Use this check after [fabrication export](fabrication.md) to review what a
CAM system will read. The checker uses Gerbonara to decode the Gerber and
Excellon files and Shapely to measure the resulting geometry. It can compare
the plotted copper with the net assignments in the saved layout. The editor
and the native exporter still work without Python.

## Check a package

Run these commands from the repository root with a built RookCAD executable
and `uv`. Choose new output paths. The script specifies its own dependencies.
On the first run, `uv` may download Python and packages. Board files stay local.

```sh
./rookcad --fabricate examples/layout/advanced.rookpcb advanced-fab --preset assembly
uv run --python 3.12 tools/check-manufacturing.py advanced-fab \
  --source examples/layout/advanced.rookpcb --report advanced-check.json
```

The [example](../examples/layout/advanced.rookpcb) has three internal cuts,
seven plated drills, four placements, ten copper pads and five named nets.
It passes the sample limits. Keep the report with the checked revision.
It includes the effective limits, measurements, finding locations and SHA-256
digests of production files and the supplied source.

- A folder check verifies that loose plots, drills, job file and placement CSV
  match the archive byte for byte. It checks the board count, stack and
  completion status in `drc.json`.
- Pass `advanced-fab/fabrication.zip` instead to read the archive by itself.
  Other ZIP layouts and nested packages are unsupported.
- Use `--source` with the exact `.rookpcb` or `.kicad_pcb` that was exported.
  Omitting this option skips source comparisons, including the electrical
  open and short checks.
- Without `--report` the script prints JSON. A report path must be new.

| Exit | Status | Action |
| --- | --- | --- |
| 0 | pass | Continue to process and assembly review. |
| 1 | fail | Inspect each error in a CAM viewer, correct the source and export again. |
| 1 | review | Resolve the flagged manufacturing decisions with the fabricator or assembler. |
| 2 | incomplete | Check the files, parser error or settings. The check did not finish. |

Coordinates use the Gerber origin, in millimetres with positive Y upwards.
Negate Y when looking up a point in the editor. Each check records up to
25 example locations per severity. Totals count checks that reported a
finding. Some checks compare whole layers and report one affected point.

Repeat the commands with the [35-part controller](../examples/controller/f405.rookpcb)
to check a denser board with plated slots. Its C10 reference has been
shifted clear of the ground via at Gerber X 115, Y −71.45. The regression
test adds ink over that via and expects `review.silk_over_drill`. If this
appears on your board, move the ink or confirm the tenting and printing
process with the fabricator.

## What the check measures

1. **File identity and registration.** It checks layer order, expected
   names, X2 functions, file polarities, metric units and drill spans.
   Only the dark artwork emitted by RookCAD is supported. Dark geometry on
   a negative mask file represents openings.
2. **Profile and clearances.** It assembles closed contours from lines and
   arcs, subtracts internal cuts and checks the panel size. It measures
   copper, holes, ink and paste against the routed substrate. It checks
   drill separation on common layers, annular copper on every plated span,
   unplated drill clearance and the through-hole aspect ratio. G85 slots
   use their full swept area.
3. **Mask and assembly.** It checks mask webs between distinct openings,
   ink width, ink on openings and drills, stencil registration to both
   copper and mask, paste over holes, and placement anchors. Paste on a
   DNP component and placement origins outside the board need review.
4. **Source comparison.** The checker reconstructs the layout profile
   separately and compares it with each plotted copy. It checks hole
   positions, diameters, plating, spans and slots, component references,
   values, package, angle, side and position, and copper, mask and paste
   at pad centres. It unions touching copper into islands and joins them
   through plated drills across the actual layer span. Named pads and vias
   on a net must belong to one connected component. Different named nets
   must remain separate. Each panel copy gets independent nets.

The plot reader approximates curves with chords using 0.00005 mm maximum
deviation. Gap tests allow 0.0002 mm for geometric roundoff. Profile
comparison samples source and plot paths with a 0.0005 mm tolerance.
Check borderline measurements with the fabricator. Separate-island spacing
cannot detect every narrow neck, slit or merged mask dam within one island.
Pad-centre tests cannot verify every aperture shape or catch all damaged
traces on a redundant path. Unassigned pads have no named-net reference.
Always compare the board's intended connections with the schematic.

## Set process limits

Use only dimensions agreed with the chosen process for production. The
defaults below are sample values. A JSON profile overrides individual
entries. Values must be positive finite numbers. Distances are in mm.

```json
{
  "copper_gap": 0.10,
  "copper_to_edge": 0.15,
  "drill_to_edge": 0.20,
  "drill_width": 0.20,
  "drill_gap": 0.20,
  "annular_ring": 0.10,
  "npth_to_copper": 0.15,
  "mask_web": 0.075,
  "silk_to_mask": 0.10,
  "silk_to_edge": 0.10,
  "paste_to_edge": 0.10,
  "paste_overhang": 0.025,
  "silk_width": 0.10,
  "max_through_aspect": 10
}
```

All limits are minima except `paste_overhang`, the maximum extension past
the exposed land, and `max_through_aspect`, the maximum ratio of substrate
thickness to plated through-hole tool diameter. For example, save a profile
as `process.json` and run the following command.

```sh
uv run --python 3.12 tools/check-manufacturing.py advanced-fab \
  --profile process.json --source examples/layout/advanced.rookpcb
```

## Physical validation

A digital pass covers the checks above. Record the board revision and
fabrication package digest before reviewing a real build.

- Agree on material, finish, copper weights, stack, impedance coupons,
  finished hole tolerances, drill compensation, blind and buried via
  sequence, routed openings and panel tooling with the manufacturer.
- Compare the supplier's returned CAM preview and drill table with the
  checked files. Review each face at actual size, including pin 1, mirrored
  lettering, mask webs, tenting, fiducials, paste, component rotations and
  any DNP choices. Repeat the check on a new export after corrections.
- On the first articles, record board dimensions, bores, slots and mating
  clearances against the mechanical drawing. Keep the supplier's electrical
  test and inspection results, verify the assembly against the BOM and
  perform the design's own functional acceptance tests before release.

To reproduce the positive, review and deliberately damaged package tests,
run `python3 tools/test_check_manufacturing.py`. Set `ROOKCAD_TEST_BIN` to
choose a different built executable.
