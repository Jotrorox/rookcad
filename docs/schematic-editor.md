# RookCAD schematic editor

**Proposed first release · Native Gyr · Metal first, Vulkan from the same shaders**

This document describes the original design goals. For the current feature
set and file formats, see the [editor guide](editor-guide.md) and
[workflow guides](../README.md#guides).

Grab a connected part on a dense sheet, zoom under the pointer, drag it
across the page and drop it. The pins and
attached wires should follow every displayed frame. One undo should restore
the exact drawing and netlist.

The [current build](../README.md) includes a searchable symbol sidebar,
nanometre coordinates, configurable snapping, custom fields and inline text
editing. A worker updates connectivity and electrical checks, and another
handles opening, saving, recovery and export. The editor uses changed
records for undo, spatial indexing, retained GPU geometry and file snapshots.
The working and stress fixtures are available through
`--dense` and `--stress`. See the [verification report](performance.md)
for measurements, implementation limits and open acceptance work.

This proposal covers **schematic capture through handoff to a PCB layout
tool**. Start with one sheet, a small symbol library, electrical checks
and a verified KiCad export. Physical footprints on a board, copper routing,
pours, board design rules, simulation and hierarchical sheets are separate
work.

[Performance](#performance-contract) · [Workflow](#the-first-complete-workflow) ·
[Connectivity](#connectivity-rules) · [Gyr modules](#gyr-implementation) ·
[Renderer](#gpu-canvas) · [Files and export](#save-check-and-hand-off-to-pcb-layout) ·
[Milestones](#build-and-verification-order)

## Performance contract

Target **120 Hz at 2560 × 1440 physical pixels** on the development Apple M5
with Metal and a 120 Hz display. A refresh takes 8.33 ms. Keep spare time for
the compositor and variable driver costs. Support 60 Hz with a 16.67 ms
refresh budget on slower machines. Let faster displays drive the loop, with
240 Hz as a stretch test. Avoid a fixed animation timer.

These are proposed acceptance targets. The [wire benchmark](../bench/wires/README.md)
and [editor benchmark](../src/benchmark.gyr) measure offscreen rendering.
The interactive targets still need display and input measurements.

| Operation on the working sheet | Target | Measure |
| --- | ---: | --- |
| Pick and snap | p95 ≤ 0.25 ms | Query and exact hit tests, including ties |
| CPU frame | p95 ≤ 2.0 ms | First dequeued event through last encoded draw, including pick and UI |
| GPU frame | p95 ≤ 4.0 ms | GPU start to finish, excluding display wait |
| Visible response to input | p95 ≤ 16.7 ms | Physical input to first changed pixel at 120 Hz |
| Continuous pan, zoom, wire and drag | < 1% missed refreshes | Count display intervals over 1.5 × nominal during motion |
| Commit or undo one ordinary edit | p95 ≤ 2 ms | Apply up to 100 changed records and update local indexes |
| Open saved working sheet | p95 ≤ 500 ms | Warm process, open request to first editable frame |
| Idle after work settles | 0 submitted frames in 30 s | Unfocused caret, stationary pointer and no pending work |

Pick time is part of CPU time. CPU and GPU can overlap. Track actual frame
pacing separately. If only application timestamps are available, report
dequeue-to-submit and mark physical latency unmeasured.

### First editor measurement

The [current replay results](performance.md) include edits and a breakdown of CPU costs.
The numbers below describe the initial navigation-only build.

On the Apple M5, a Metal run of `--benchmark` at 2560 × 1440 measured
1.60 ms p95 through completion at fit-to-sheet and 1.39 ms p95 at 10 pixels
per grid step. The fixture has 2,000 eight-pin ICs, 20,000 segments and
2,000 junctions with part references and values. The test pans and picks
for 120 frames after 20 warmups per view. Geometry stayed resident throughout
the timed frames. This is a smaller workload than the proposed editor replay
below. It omits net labels, pin legends, edits and display timing.

### What the wire prototype establishes

On this M5 with Metal, a single draw of 50,000 visible orthogonal strokes took a median
1.489 ms using `gfx.line`, 0.458 ms with compact records copied each frame
and 0.457 ms with the same records retained. These include a blocking
offscreen finish. The compact shader and record layout together made the
largest difference. Retention cut median CPU encoding from 27 to 5 µs.

**Use `gpu` and Lane Gyr for the drawing, `gui` and `gfx` for the shell.**
The [executable experiment](../bench/wires/src/main.gyr) exercises both Metal
and Vulkan on macOS. The next performance risk is a sheet full of text and
live edits. Measure that before adding GPU culling or a texture cache for
the whole sheet.

## The first complete workflow

The canvas fills the window. Keep a searchable symbol picker on the left,
a collapsible inspector on the right, and the active tool, snap target, net
name and check status along the bottom. Let the user hide both panels.
Use the same command IDs for menus, shortcuts and a searchable command palette.

| Intent | Proposed interaction | Result |
| --- | --- | --- |
| Navigate | Middle drag or two-finger scroll, wheel to zoom, Home to fit, F to frame selection | Zoom holds the cursor's world point fixed. Navigation works mid-wire. |
| Place | A, search, Enter, R to rotate, X to mirror, click | Preview snaps by the symbol anchor. Repeat placement gets the next free reference. |
| Wire | W or start on a pin, click for a corner, Space to flip elbow, Backspace to retract | Show both the proposed connection and net name. Finish at a target or double-click for a free end. |
| Select | Click, Shift-click, drag a box, Tab to cycle overlaps | Left-to-right encloses, right-to-left intersects. Hover previews the candidate. |
| Move | Drag or G to keep connections, M to detach | Preview the rerouted wires or highlight the exact pins that will disconnect. |
| Annotate | L for label, J for junction, Q for no-connect, E for properties | Edit reference, value, footprint, fields and single-line text in place. |
| Inspect | H over a wire or pin, click a check result | Highlight the connected net or frame the offending object. |
| Correct | Escape, Delete, copy/paste, platform undo and redo | Escape discards the active preview. One completed gesture is one history entry. |

Use the platform shortcut modifier for file and clipboard actions. Text
inputs own typing, IME composition and local text undo while focused. Keep
the active tool and target visible through shape and text as well as color.

Ship resistor, capacitor, LED, connector and power symbols plus a rectangular
symbol builder from a pin table (number, name, side, electrical type).
Search by name, alias or value. A placed part embeds the exact definition
revision. Changing a library file cannot silently move pins in an existing
design. Paste assigns fresh IDs and references and warns about same-name
labels joining existing nets.

## One electrical model

The document stores the circuit. Rebuild rendering, spatial lookup,
connectivity and checks from any committed revision. The camera, selection,
drafts, GPU handles and undo cursor stay out of the design file.

| Stored record | Minimum contents |
| --- | --- |
| Project and sheet | Format version, stable IDs, grid, embedded definitions, next ID |
| Symbol definition | Graphics, local origin, default fields, pins with stable IDs, string numbers, names, types and local anchors |
| Placed symbol | ID, definition revision, position, quarter-turn, mirror flag, reference, value, footprint ID and field overrides |
| Wire | ID and two distinct endpoints on one axis. A polyline is a sequence of segments. |
| Junction, label, no-connect | ID and anchor, plus label text and scope or an explicit pin reference as appropriate |
| Graphic or note | ID, shape or text, position and style. Never contributes an electrical edge. |

Use signed `i64` nanometres for coordinates. Start at a 1,270,000 nm (50 mil)
grid. Snap changes affect new gestures only. Mirror about the local origin,
then rotate in 90° steps, then translate. Use checked integer operations for
pins, intersections, splits and merges. Keep the camera in `f64` and derive
the actual snap from the pointer on every event. Never infer a connection
from two objects being within a pixel of one another.

### Connectivity rules

| Case | Committed result |
| --- | --- |
| End meets end or an exact pin anchor | Share one electrical node. |
| End or pin lands on a wire interior | Split the segment and join. Show a dot at branches with three or more conducting arms. |
| Two interiors cross | Keep separate nets. J splits both at the crossing and creates a dot. Removing that four-way junction rejoins opposite arms independently. |
| Pin, label or wire end at an unjoined crossing | Block the ambiguous drop. Offer J to join all arms, or let the user move the attachment along one wire. |
| Collinear overlap | Normalize to non-overlapping intervals split at required anchors. Discard zero-length pieces. |
| Label or power symbol | Attach at its anchor. Equal, case-sensitive names on this sheet connect through a virtual name node. Two different names on a connected net are an error. |
| No-connect | Marks one otherwise isolated pin as intentional. A wire or label on that pin is an error. |

Follow the [KiCad schematic conventions for junctions and labels](https://docs.kicad.org/10.0/en/eeschema/eeschema.html)
for interoperability. An unsplit crossing has no shared endpoint. Reject an
ambiguous four-way removal if a pin, branch or label would lose its attachment.
Passing over a wire during drag cannot create a junction. On a committed
edit, merge collinear neighbors if the last branch or attached item is
removed. This prevents a leftover split from joining a later crossing.

Store adjacency by exact endpoint and pin ID, with a second index from label
name to anchors. For additions merge connected components by size. To delete
a wire, move a pin or rename a label, remove the old edges first, then walk
from affected endpoints through **both** physical and name edges. Reassign
only the affected components. A bridge removal can split a net. A loop can
keep the same pins connected despite the deletion.

Bound synchronous traversal by the edit budget. On overflow, mark affected
nets pending, hide their obsolete highlights and finish the traversal on a
worker. Keep geometry editable. Only publish results for the current document
and revision. Export waits for a consistent snapshot. Test incremental results
against an independent full graph walk after edits, undo and redo.

### Transactions and tools

Model tools as tagged Gyr states such as `Idle`, `Place`, `Wire`, `Drag`,
`Marquee` and `EditField`. A draft holds source IDs, initial anchors, the
latest pointer and proposed replacements. During connected drag, stretch each
incident wire to its nearest fixed bend or branch and insert an orthogonal
elbow when needed. Move internal wires of a group together. Flag unintended
net joins before commit. Losing focus cancels pointer capture safely.

On commit, validate and reserve storage, normalize affected geometry, then
publish one reversible patch with before/after records, affected anchors
and old/new bounds. On failure leave the previous revision intact. Use the
same patch path for undo and redo. Increase the revision on every application,
including undo. Detect the saved state by history identity. Keep a bounded
history by evicting whole oldest transactions and tell the user before an
oversized edit would become irreversible.

## Gyr implementation

Keep the native target in [gyr.toml](../gyr.toml). Use the bundled `gfx` and
`gui` libraries when adding the shell. Write every editor module, file adapter,
test, benchmark and `shader` block in Gyr. Compile the same shaders with
`msl` on macOS and `spirv` on Linux and Windows. Validate native Vulkan on
each target before claiming support. Gyr's `cpu_lanes` supports compute only.
If device creation fails, offer a diagnostic and preserve recovery files.
Keep validation and export usable headlessly.

| Proposed module under `src/` | Responsibility |
| --- | --- |
| `main.gyr`, `app` | Own `win.Window`, GPU lifetime, events, jobs, clock and dirty flags |
| `model`, `commands` | Typed storage, symbol transforms, validation, patches and history |
| `spatial`, `nets`, `erc` | Local queries, connectivity and electrical rules without a window |
| `tools`, `ui` | Tool transitions, inspector, palette and keyboard focus |
| `scene`, `render` | Pack changed records, cull, manage fonts, run shaders and present |
| `project`, `kicad`, `bom` | Native persistence, recovery, interchange and parts list |

### Memory and queries

- Keep per-kind dense arrays in `mem.Buffer<T>`. Map stable, never-reused
  `u64` document IDs to dense slots. On swap removal repair the moved slot's
  index. History and worker replies refer to IDs. Intern text in byte storage
  by offset and length. Reacquire slices after a buffer grows.
- Separate frequently read bounds and transforms from fields, history and
  descriptions. Pre-reserve normal interaction buffers. Reset a `mem.region`
  scratch arena after each frame. A warmed pan or drag must cause zero
  application buffer growth, font parsing or GPU resource creation.
- Start with a sparse grid of 64 × 64 default grid intervals per cell.
  Use floor division for negative coordinates. Index bounds in all touched
  cells, deduplicate results with a query stamp, and keep very long items in
  a secondary bounds index. Store a separate exact anchor map for wiring.
  For fit-to-sheet, traverse occupied cells instead of scanning empty space.
- Query within six logical pixels converted using backing scale and zoom.
  Rank candidates by tool, then screen distance, paint order and stable ID.
  The wire tool prefers pins, endpoints, junctions, projected points on a
  segment, then grid. Use exact point-to-segment and local symbol tests on
  survivors. Re-evaluate the release position before committing. GPU
  readback would put every click behind a frame fence.

### Frame loop

1. When clean, `await window.next()`. While a worker or timed UI action is
   pending, use `select` with a completion source or bounded timer so results
   appear even if the pointer stops. Stop the timer when the last job finishes.
2. Drain queued input with `window.poll()`. Collapse consecutive motion to
   the latest sample and accumulate scroll. Preserve ordering across presses,
   releases, key transitions and text. If `win.dropped` increases, abandon
   an uncertain drag and resynchronize input. Route modal and panel events first.
3. Apply commands, poll completed jobs, update the camera and evaluate one
   fresh preview. Skip drawing if nothing visible changed. On resize or scale
   change refresh framebuffer dimensions and text scale. Skip zero-size frames.
4. Query visible cells, patch dirty ranges, draw the canvas under a scissor,
   restore state and draw UI and popups. Call `await dev.present()` once.
   Drain new input before recording the next frame. Keep normal display sync
   enabled and never queue a separate backlog of rendered pointer positions.

Keep window, device and mutable document on the main thread. Use isolated
`#[thread]` workers for file I/O, large net rebuilds and checks. Send bounded
flat change batches with `thread.qoffer` and poll typed replies. Give large
jobs an owned snapshot via a dedicated queue with a free-slot handshake.
`qput` can block and `qpoll` cannot receive affine owners. Keep snapshot
construction incremental using a frozen revision and copy-on-write changed
pages. Coalesce obsolete checks under pressure and resync a lagging worker.
A requested save must finish or report an error. Drain owned buffers on exit.

## GPU canvas

Keep the document exact and the render data compact. Each committed edit
invalidates both its old and new cells. Each cell has spans in shared storage
buffers grouped by layer and primitive type. Build visible draw ranges on
the CPU. Start with one instanced draw per contiguous span. If encoding
dominates, batch spans by supplying a compact list of visible blocks with
their offsets. Measure before introducing another GPU pass.

| Draw order | Representation and update policy |
| --- | --- |
| Paper and grid | One procedural full-screen triangle clipped to the canvas. Compute grid phase near the camera. Thin minor dots below 8 px spacing without changing snap spacing. |
| Wires and symbols | Instance four-vertex strips from compact stroke records. Use analytic distance coverage in physical pixels for lines, circles, arcs and rounded shapes. Cache symbol strokes per definition and orientation. |
| Connections | Draw pins, junction dots, dangling ends and no-connect crosses over strokes. Maintain a distinct dot silhouette at editing zoom. |
| Text | Cache shaped runs and draw glyph quads from an R8 atlas. Keep references readable after rotation and mirroring. |
| Interaction | An overlay holds snap markers, preview wires, selection handles, net highlights and diagnostics. Mask originals during drag with a per-slot bitset. |
| Shell | Draw `gui` panels, text inputs, menus and modal layers via `gfx`. Restore the window scissor and pixel camera first. |

**Precision.** Subtract the camera origin from each cell origin in `f64` on
the CPU. Pass the resulting pixel offset, scale, viewport and base index as
draw constants. Store geometry as cell-local `f32` millimetres. Split long
render strokes at cell edges with continuous coverage and no end caps at
the seams. This creates no electrical nodes. Check subpixel alignment on
negative coordinates and far from the origin.

**Storage.** Start with 16-byte origin-and-delta records as in the benchmark, plus
a parallel style and object-slot table. Use a constant-size palette for
theme changes and a net membership table for highlights. A warm pan updates
only camera data and visible ranges. Edits rewrite changed spans. Compare
bulk repacking against many small updates on paste. Track bytes written
through `gpu.values_mut` directly, since upload counters alone miss mapped writes.
When the pointer moves without a camera change, update the overlay and
selection state only. Redraw visible retained geometry into each fresh
window image. Never assume a swapchain image preserved the preceding frame.

**Synchronization.** Alternate two frame slots for writable data. Each slot
tracks the last revision applied. Replay all missed dirty ranges when the
slot becomes safe after `present` waits for the preceding frame. Keep static
buffers shared and immutable until their last reader completes. Retire
replaced buffers with `gpu.retire`. Release the borrowing `gfx.Renderer`
before closing the device and window. Reserve `gpu.finish` and pixel
readback for offline tests.

**Text and detail.** Use `gfx.shape`, `gfx.raster` and `gfx.atlas` for canvas
text. Cache shaping by text, face and style. Rasterize at discrete pixel
sizes, rescale during continuous zoom and refine at rest. Use ordered
`gpu.upload_region` calls for new glyphs. Track atlas generations so a reused
slot never displays another label's lettering. Prewarm digits, common pin
names and units. Hide ordinary text below 6 px projected height and restore
it above 8 px. Keep selected labels visible in a screen-space callout.
At overview scale simplify symbol interiors while retaining wire paths and
branch markers. Picking and exports always use full data.

**Capacity.** `gfx` defaults to 65,536 quads per frame and counts excess
quads as dropped. Keep dense drawing out of this budget. Size the shell with
`gfx.with_capacity` and check `gfx.stats` after flushing. Extra draws alone
cannot lift a per-frame cap. For canvas storage, grow or split large spans
across buffers before recording. If a complete frame cannot be drawn, show
an explicit error and disable canvas edits until recovered.

## Save, check and hand off to PCB layout

**Native file.** Use one versioned UTF-8 JSON file (`.rooksch`) with
deterministic key order, arrays sorted by ID, decimal string IDs, integer
nanometres and embedded definitions. Keep names and pin numbers as strings.
Use `encoding.json` with checked integer conversions. Parse into a temporary
document and validate versions, ranges, references, unique IDs and geometry
before replacing the live model. Reject unknown required features. Identical
content must save byte-for-byte identically.

Save a revision through `os.file.write_atomic`. Serialize writes per path.
Mark only that history state saved when the write succeeds. Keep an independent
recovery snapshot after two idle seconds or every 30 seconds of continuous
edits. Offer recovery on reopen and test disk-full and interrupted writes.
Never overwrite a newer external file without asking.

**Electrical rule checking (ERC).** Check touched nets after commit and run
a complete check before handoff. Each issue contains severity, rule, revision,
involved IDs and a zoom target. Block board export on duplicate references
or pin numbers within a part, conflicting net names, connected no-connect
pins, conflicting push-pull outputs, unresolved symbols, or physical parts
without footprint assignments. Warn on dangling wires, unmarked open pins,
unpowered inputs and missing values. Permit native saves with diagnostics.
Footprint assignment alone cannot establish that the pad mapping is correct.

**Outputs.** Export a single-sheet [KiCad 10 schematic](https://dev-docs.kicad.org/en/file-formats/sexpr-schematic/)
with embedded symbols, stable UUIDs derived from project and object identity,
explicit junctions, fields, pin numbers and footprint links. Use a new
destination and report unsupported constructs before writing. Produce a
CSV bill of materials grouped by value, footprint and manufacturer part
number, with quantity and naturally sorted references. Omit schematic-only
power symbols. Defer arbitrary KiCad imports and round-trip editing.

Use the [KiCad CLI](https://docs.kicad.org/10.0/en/cli/cli.html) as an
independent reader in integration tests. The local CLI is 10.0.9. For a
generated clean fixture, run

```sh
kicad-cli sch export netlist --format kicadxml -o fixture.xml fixture.kicad_sch
kicad-cli sch erc --format json --exit-code-violations -o erc.json fixture.kicad_sch
```

Compare sorted sets of `(reference, pin number)` per net, explicit names,
unconnected pins and footprint IDs against the expected circuit. Ignore
generated net codes and anonymous names. Open the fixture with its test
footprint libraries in KiCad, update a blank PCB and verify pad-to-net
assignments. Repeat after moving a part and changing its reference. The same
footprint must update in place. Fail the release on any unintended change.

## Build and verification order

| Milestone | Exit test |
| --- | --- |
| 1. Interactive canvas | Replace the blank view with a generated sheet of real symbols, labels and wires. Pan, zoom, hover, resize, change display scale and idle. Record timings before adding editing. |
| 2. Editable circuit | Place a two-pin connector J1, resistor R1 and LED D1. Wire the three nets below, add labels and footprints, drag R1 around a branch, undo, redo, save and reopen. |
| 3. Reliable connectivity | Compare incremental and full net partitions after each of 10,000 seeded edits. Cover crossings, T joins, collinear overlap, bridge deletion, loops, label rename, rotation, mirroring, paste and stale worker results. |
| 4. PCB handoff | Round-trip the native file, compare exported KiCad connectivity, check the board update and BOM, inject save failures and verify recovery. |
| 5. Performance sign-off | Meet the working-sheet targets and publish traces, memory peaks and failure cases per tested platform. Verify mixed-scene images and input replay on Metal and native Vulkan. |

The three-net fixture expects `VIN = {J1.1, R1.1}`, `LED_A = {R1.2, D1.2}`
and `GND = {D1.1, J1.2}` with LED pin 2 as anode. Join the return with
two GND labels. Renaming one must split the return. Undo must restore all
three sets. For the branch test add a temporary test point to VIN, then
remove it and verify the original netlist.

### Reproducible editor benchmark

- **Working sheet.** Generate a 50 × 40 array of eight-pin blocks, 10 wire
  segments, two label runs and one junction per block, plus reference and
  value text. This gives 2,000 symbols, 16,000 pins, 20,000 segments, 8,000
  text runs before pin legends and 2,000 junctions. Include repeated definitions and unique
  references. Test fit-to-sheet and a readable view containing 20 × 12 blocks.
- **Stress sheet.** Repeat the working sheet ten times side by side. Connect
  a common power net across copies. Include a long wire, a dense local fan-out
  and a large paste. Test a bridge deletion and a label rename on the common
  net. Aim for 60 Hz navigation and responsive cancellation while checks run.
- **Replay.** Save the fixture seed, viewport, DPI and input trace. Warm up
  for five seconds. Run five 60-second traces with ten seconds each of pan,
  cursor zoom, picking, connected drag, wiring and repeated undo/redo. Test
  cold open and the first glyph misses separately. Include a stationary idle
  interval after each trace. Verify the final revision's net partition.
- **Report.** Record p50/p95/p99 per operation, worst frame, missed refreshes,
  candidate count, visible primitives, draw calls, mapped bytes, glyph misses,
  buffer growth, dropped events, dropped geometry, peak resident memory and
  GPU allocation bytes. Use `os.clock.monotonic_ns`, `gpu.inspect_begin`, `gpu.inspect_end`
  and separate `gyr prof --gpu` runs. Capture input-to-display latency with
  a high-speed camera. Keep GPU debug and image readback out of timing runs.

Any missing wire, incorrect join, stale pick or corrupted save fails the
test regardless of frame time. If timing misses, identify the slowest phase
in a trace and rerun the same input after changing it.
