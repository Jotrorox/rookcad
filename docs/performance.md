# RookCAD verification

The schematic measurements record the single-sheet baseline on Apple M5,
macOS arm64, 26 December 2026. See the [build instructions](../README.md)
for the current compiler and test commands. The native editor, its
shaders and benchmark drivers use Gyr. The
[specification](schematic-editor.md) sets a 120 Hz goal. Window presentation,
offscreen completion and GPU execution are timed separately.

The [fullscreen replay](#native-presentation) averaged **120.00 presents/s**
at 2560 × 1440. Of 7,200 intervals, 47 (0.65%) exceeded 12.5 ms. Long
pauses remain possible. The [release replay](#sustained-replay) missed
2.55% of strict offscreen deadlines and the [profiling run](#gpu-timestamps)
missed 0.84%.

## PCB interaction

Build and run the [PCB replay](../tools/bench-pcb.gyr) from the project root.

```sh
.gyr/compiler/build/gyr build tools/bench-pcb.gyr --host native --locked --release -o .gyr/bench-pcb
.gyr/bench-pcb
```

The replay lays out 3,072 eight-pad packages on a 640 × 384 mm board.
Its 24,576 pads, 49,136 trace segments, 12,288 body lines, four edges and
21,504 airwires exercise imported and newly drawn geometry. It checks that
the initial DRC finishes without skipped pairs or local violations and that
the ratsnest contains the expected seven connections per package.

The offscreen replay times opening this in-memory board, increasing its
clearance by 0.01 mm and undoing the rule edit. It reports the time spent
in each input operation, the slowest worker poll, the elapsed time until
publication and the number of records transferred. This probe waits 1 ms
between polls. The desktop requests a wakeup within 1 ms while feeding the
worker and within 8 ms during calculation. The check runs on a worker
thread. Both rule changes send only the request header.

Each phase warms up for 24 frames, then measures 240 at 2560 × 1440.
A pan shifts the camera one pixel per frame while moving the pointer.
The detail view uses 36 pixels/mm. The drag moves the central package and
its eight pads. The single-track preview starts on an actual pad. Both
gestures cancel after the last sample. The replay asserts that the canvas
stays complete and the interface drops no quads. Input includes picking.
CPU encoding includes input, route planning and drawing. Completion adds
a blocking GPU finish. The 8.33 ms threshold measures the time to process
one sample. Presentation, OS input dispatch, commits and post-edit checks
are outside those frame timings.

The optional window replay uses the same four gestures with vsync. Run
`.gyr/bench-pcb --window` or add `--fastest --fullscreen` for the fastest
screen on macOS and borderless fullscreen. The output includes drawable
size, scale, presents per second and gaps over 8.33 and 12.5 ms. Resizing
the window, closing it or pressing Escape ends the replay. The intervals
measure successive returns from presentation. Measuring scanout and
physical input-to-pixel latency requires external capture.

### Latest release replay

The [27 December release replay](measurements/pcb-release-replay.txt)
used Metal on an Apple M5. It included the background checker and
footprint courtyard checks. The one-minute load averages at launch
were 38.86 offscreen and 37.43 with a window. Other builds were active.
The fastest display reported 144 Hz. Vsync was on at 2560 × 1382, 1×.

| Phase | Presents/s | p95 interval, ms | Worst interval, ms | Over 8.33 ms |
| --- | ---: | ---: | ---: | ---: |
| Overview pan | 140.47 | 7.685 | 41.727 | 5 / 240 |
| Detail pan | 144.02 | 7.395 | 7.765 | 0 / 240 |
| Detail drag | 144.01 | 7.360 | 8.329 | 0 / 240 |
| Route preview | 144.02 | 7.442 | 7.772 | 0 / 240 |

955 of 960 presentation intervals met the 8.33 ms budget. Two exceeded
12.5 ms. Overview panning still needs work for sustained 120 Hz.
Offscreen, all 960 inputs took 0.320 ms or less. Through CPU encoding,
16 samples exceeded 8.33 ms. Through blocking GPU completion, 83
exceeded that limit. The initial board check completed in 89.261 ms.
Updating clearance took 0.008 ms on the input thread and the result
arrived in 54.083 ms without retransmitting board geometry.

### Earlier PCB diagnostic under load

The [offscreen release replay](measurements/pcb-async.txt) on 27 December
2026 used Metal on an Apple M5, macOS arm64. The one-minute load average
was 73.61 at launch. Other builds and tests were active. The run is a
diagnostic under contention. Differences in host load prevent a controlled
comparison with earlier builds.

All 960 pointer events took less than 8.33 ms. The longest took 6.799 ms.
Of those same samples, 87 ran over budget through CPU encoding and **179
ran over budget through blocking GPU completion**. The counts are
cumulative. The UI dropped no quads. This replay missed the sustained
120 Hz target.

| Phase | Input p95, ms | Completion p50, ms | p95, ms | p99, ms | Max, ms | Over 8.33 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Overview pan | 0.056 | 6.034 | 42.714 | 83.251 | 114.165 | 80 / 240 |
| Detail pan | 0.245 | 5.428 | 34.360 | 92.327 | 127.380 | 65 / 240 |
| Detail drag | 0.003 | 3.397 | 14.653 | 27.531 | 47.247 | 23 / 240 |
| Route preview | 0.007 | 3.844 | 7.658 | 24.532 | 34.665 | 11 / 240 |

The worker completed all three checks with zero local violations and
the expected airwires. Input times exclude file loading. Elapsed times
include scheduling, transfer, calculation and publication.

| Operation | Input, ms | Slowest poll, ms | Elapsed, ms | Records sent |
| --- | ---: | ---: | ---: | ---: |
| Open generated board | 4.360 | 1.290 | 410.771 | 89,076 |
| Increase clearance | 0.006 | 0.221 | 577.664 | 0 |
| Undo | 1.090 | 0.122 | 309.372 | 0 |

### Earlier window presentation under load

The [two window replays](measurements/pcb-window.txt) used the same
release benchmark with vsync. The default 2560 × 1440 drawable at 2× scale
ran at 59.50 to 60.01 presents per second. The fastest connected screen
reported a 144 Hz maximum. With `--window --fastest`, the 2560 × 1382
drawable at 1× scale produced these results.

| Phase | Presents/s | p95 interval, ms | Over 8.33 ms | Over 12.5 ms |
| --- | ---: | ---: | ---: | ---: |
| Overview pan | 139.70 | 8.843 | 26 / 240 | 3 / 240 |
| Detail pan | 143.77 | 9.093 | 26 / 240 | 2 / 240 |
| Detail drag | 142.89 | 8.851 | 22 / 240 | 3 / 240 |
| Route preview | 144.08 | 9.078 | 17 / 240 | 2 / 240 |

Each phase averaged over 120 presents per second on the faster display.
91 of 960 intervals exceeded 8.33 ms, including 10 above 12.5 ms.
This run does not establish a steady 120 Hz cadence. The one-minute load
averages were 250.22 and 197.24 at launch. Repeat both runs on an idle
system before using them to compare changes.

### Prior PCB measurements

These logs predate the background checker and GPU grid. They are retained
for comparison. Current offscreen and presentation timings need separate
runs on a quiet machine.

On 27 December 2026 the [release replay](measurements/pcb.txt) on an
Apple M5 running macOS arm64 used Metal and the same interactive priority
as the desktop app. All 960 measured frames finished within the 8.33 ms
budget for 120 Hz. The slowest frame took 6.127 ms. Initial analysis
took 44.256 ms on the input thread. The one-minute load average at
launch was 10.81, with tests and a compiler check running.

| Phase | Input p95, ms | CPU encode p50, ms | Completion p50, ms | Completion p95, ms | Over 8.33 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Overview pan | 0.023 | 0.902 | 2.189 | 3.519 | 0 / 240 |
| Detail pan | 0.027 | 1.102 | 2.196 | 3.803 | 0 / 240 |
| Detail drag | 0.002 | 0.957 | 1.975 | 3.708 | 0 / 240 |
| Route preview | 0.011 | 1.103 | 2.284 | 3.933 | 0 / 240 |

An [earlier run under heavier load](measurements/pcb-loaded.txt) on the
same machine missed 520 of 960 frame deadlines. The one-minute load
average was 21.60 at launch. Initial analysis took 589 ms. All pointer
samples were processed within 8.33 ms.

| Phase | Input p95, ms | CPU encode p50, ms | Completion p50, ms | Completion p95, ms | Over 8.33 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Overview pan | 0.053 | 2.501 | 8.675 | 32.989 | 122 / 240 |
| Detail pan | 0.419 | 11.171 | 22.493 | 67.924 | 181 / 240 |
| Detail drag | 0.011 | 2.730 | 9.165 | 39.452 | 124 / 240 |
| Route preview | 0.037 | 1.696 | 5.612 | 35.023 | 93 / 240 |

After the RookCAD builds and tests finished, [three consecutive release
replays](measurements/pcb-repeat.txt) missed 318, 177 and 25 deadlines
respectively. Across those 2,880 frames, one input sample exceeded
8.33 ms, 14 exceeded the budget through CPU encoding and 520 exceeded
it through GPU completion. These cumulative counts include earlier
stages. The worst frame took 42.32 ms. Other system activity continued
during these runs. Sustained 120 Hz remains unverified, particularly
under load. Display presentation requires a separate measurement.

### Current PCB implementation

The [PCB renderer](../src/ui/board_gpu.gyr) keeps imported and edited
strokes, pads and drills on the GPU. Airwires use a separate buffer so
a completed check can refresh the overlay independently. The grid draws
in a single instanced pass. Pan, zoom and net highlighting change camera
uniforms. During placement the shader shifts the moving footprint and
the CPU updates its airwire endpoints. When pin numbers become legible the editor draws contacts and
labels together in source order. The selected pad gets a separate halo at
overview zoom. A small board, a board beyond the buffer limit or a failed
allocation uses immediate drawing with clipping.

The [block index](../src/interchange/preview/blocks.gyr) uses groups of 32
records. It keeps pick order stable, including a tie between coincident
pads. Single-track previews use the index to reject distant pads and tracks.
An outline test still includes edges to the right of the route, and route
commits always validate directly against the latest geometry. Dragged
geometry bypasses its previous bounds. The index updates before the
next pick, including on undo and redo. Single-footprint moves and copper
edits update the affected blocks, including the tail of a truncated array.

The desktop [layout checker](../src/pcb/check_worker.gyr) runs the full
clearance, fill and connectivity passes on a worker for boards with a
pour or at least 1,024 footprints, pads and strokes combined. It receives
bounded pages from the committed board. A consecutive history step can
send just the changed records. A new board, multiple intervening changes,
an interrupted transfer, a group move or an outline edit starts a fresh
copy. Drag previews pause the transfer and publication. While new checks
are pending, the UI hides old issues, airwires and fill runs. The input
thread discards stale results, including those from a closed board.
Smaller boards, command-line checks and the fallback if a worker cannot
start still run synchronously. [Worker tests](../src/pcb/tests/check_worker.gyr)
compare the immediate picking index and eventual report against a fresh
analysis after edits, history changes, cancellation and reload.

The [DRC sweep](../src/pcb/drc.gyr) sorts large boards into strips of 256 shapes and checks overlapping strips
on the perpendicular axis. The [scale tests](../src/pcb/tests/board_scale.gyr)
compare overlapping pairs with exhaustive checks and exercise one column
of 6,000 pads. Run `./rookcad --gpu-test` to compare retained and immediate
pixels through a net highlight, a ratsnest toggle, a track deletion and
the removal and return of airwires while the worker checks an edit.

## Offscreen measurements

The [working sheet](../src/benchmark.gyr) has 2,000 eight-pin ICs, 4,000
labels, 20,000 orthogonal segments and 2,000 junctions. All ICs share VCC.
The stress sheet repeats this ten times, then adds a supply label, a long
bridge and 32 branches for a total of 60,001 symbols and labels and 200,065
segments. The generators assign deterministic identities.

The original camera measurements below used the default development build.
Each camera pass warms 20 frames and measures 120 on a 2560 × 1440 texture.
The overview starts at fit-to-sheet. Detail uses 12 pixels per grid interval
with labels and pin legends. The table shows p95 milliseconds from the
[Metal](measurements/metal.txt), [SPIR-V via MoltenVK](measurements/moltenvk.txt)
and [Metal stress](measurements/stress.txt) logs.

| Work measured | Metal | MoltenVK | Stress |
| --- | ---: | ---: | ---: |
| Pick, overview | 0.003 | 0.008 | 0.029 |
| Pan and CPU encoding, overview | 0.123 | 0.273 | 0.324 |
| Pan through completion, overview | 1.575 | 2.776 | 11.492 |
| Pick, detail | 0.010 | 0.012 | 0.003 |
| Pan and CPU encoding, detail | 1.010 | 0.998 | 0.443 |
| Pan through completion, detail | 2.164 | 2.790 | 1.225 |
| Connected drag, CPU | 1.051 | 1.364 | 0.438 |
| Connected drag through completion | 1.992 | 3.633 | 1.215 |
| Undo/redo application | 0.001 | 0.001 | 0.001 |
| Edit, spatial index | 0.008 | 0.015 | 0.017 |
| Edit, connectivity | 1.216 | 2.890 | 15.800 |
| Edit, electrical checks | 1.611 | 3.366 | 18.451 |
| Edit, geometry preparation | 0.011 | 0.015 | 0.012 |
| Edit through CPU encoding | 3.167 | 7.006 | 34.775 |
| Edit through completion | 5.126 | 12.040 | 36.892 |

At the final detail position the stress view submitted 8,192 of
1,120,320 retained records. Its two GPU geometry slots used 128.3 MiB.
The stress process peaked at 1,316.9 MiB resident across all phases,
including serialization, live worker checks and the 115.6 MiB schematic
export. One native save took 298.42 ms, including 6.08 ms to hand off the
initial snapshot. One load took 473.33 ms. The save includes worker startup
and shutdown. The load excludes first display.

The background worker initially checked 140,001 nets. Removing a bridge and
renaming a label each required checks on two nets. Wall times through
publication were 74.48 ms and 36.43 ms respectively, including the edit,
model transfer, polling, graph maintenance and diagnostic collection.

Camera motion rewrites the camera and a directory of visible 64-record
blocks. The benchmark asserts zero stroke rewrites and zero dropped quads
during warm pans. A full pack checks the CPU mirrors of both writable
slots and verifies coverage and order in the visible directory. A block can
include off-screen records. Each wire reserves a record for each endpoint,
including a suppressed marker when its degree is two.

The drag pass uses the editor's press, motion and release functions. It
shifts a connected IC, previews its eight leads and finishes with a straight
stretch. The commit changes nine records. The release time is one sample.
The following undo/redo test measures applying the journal to the current
and committed sheets. The separate edit pass moves an IC, both labels and
ten wires directly to isolate spatial indexing, connectivity, rule checks,
packing, encoding and completion. That pass runs graph and rule work
synchronously to measure each cost. Its checks column includes publishing
the results. The window and the sustained replay use a worker.

Completion includes a blocking GPU finish. CPU and GPU execution overlap.
The tests exclude window creation, physical input and presentation. Mapped
bytes count application writes. Bus traffic depends on the driver.
Percentiles for different phases are independent.

## Native presentation

The [native replay](../src/trace.gyr) runs the working sheet through the
window's event pump, scene, UI and GPU fence waiter. It generates five
seconds of warmup and 7,200 timed inputs over a minute. It keeps display
sync enabled. The intervals measure successive returns from
`await dev.present()`, which waits for a preceding frame. An interval over
12.5 ms exceeds 1.5 times the nominal 120 Hz interval. A delayed frame can
be followed by a short catch-up interval. Always read the tail as well as
the average.

The [fullscreen release run](measurements/window-full.txt) used the
144 Hz external display. The Metal drawable and window both measured
2560 × 1440 at 1×. Display sync was enabled. No queued input events or
UI quads were dropped. The settled net partition matched the fixture.

| Gesture | Intervals over 12.5 ms | Median, ms | p95, ms | p99, ms | Worst, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pan | 0 | 8.327 | 8.579 | 8.651 | 9.144 |
| Zoom | 0 | 8.331 | 8.552 | 8.662 | 8.820 |
| Pick | 10 | 8.324 | 8.636 | 11.879 | 16.185 |
| Drag | 16 | 8.312 | 9.123 | 13.759 | 56.793 |
| Wire | 21 | 8.323 | 9.485 | 14.819 | 32.105 |
| Undo and redo | 0 | 8.332 | 8.523 | 8.630 | 8.785 |
| All | 47 | 8.325 | 8.612 | 10.739 | 56.793 |

Across all gestures the host interval count fell below 1%. Drag and
wire exceeded 1% individually. The longest drag interval spent 49.16 ms
inside present. The longest wire interval spent 23.85 ms acquiring and
drawing the scene. The test preserves the full input sequence even after
long waits.

The built-in display delivered 59.87 presents/s in a short probe. The
macOS `--fastest` option selected the 144 Hz Odyssey G5. Its usable
window area was 2560 × 1382, 1×. This option moves the replay window
without changing display settings. Actual scanout on a 120 Hz panel and physical
input-to-pixel response still require hardware measurement.

The [intermediate trials](measurements/window-trials.txt) recorded
117, 124, 8 and 80 intervals above 12.5 ms out of 7,200 each. One trial
had a 540 ms pause during window drawing. Another put 77 long intervals
in the first ten seconds of panning. In that run the longest pan interval
spent 12.67 ms acquiring and drawing the scene, 0.25 ms encoding UI and
8.01 ms in present. The editor now requests display-only Metal drawables
after the sRGB swapchain is set up. PNG capture keeps readback enabled.

A [subsequent window trial](measurements/window-display.txt) had five
intervals over 12.5 ms, with 118.92 presents/s. The longest interval
was 546.38 ms. It spent 538.29 ms acquiring and drawing the scene,
0.56 ms encoding UI and 0.18 ms in present. The timing cannot isolate
acquisition from the first draw. These intermediate trials logged window
dimensions. The final replay also records the Metal drawable size after
the first presentation.

## Sustained replay

[Trace source](../src/trace.gyr) · [Raw replay](measurements/trace.txt)

The paced measurements use an optimized release build. After five seconds
of warmup, five passes each schedule 7,200 input samples
at 120 Hz. Each phase has ten seconds of input. The driver preserves every
sample, including when a frame is late. A miss means completion exceeded
the sample's scheduled start by more than 8.33 ms. This includes scheduling
delay and can count consecutive misses after one expensive frame. Actual
display timing requires separate measurement.

The replay clock sleeps in shorter intervals near the next target on macOS
to reduce timer coalescing. It never advances an input early or skips a late
sample. The interactive editor remains event-driven. The timing breakdown
includes wake-up delay, input and worker polling, scene preparation, UI and
the blocking submit. Scheduled-to-complete time includes late starts.
Percentiles use the nearest rank.

| Phase | Misses / 6,000 | CPU p95, ms | Completion p95, ms | Scheduled to complete p95, ms | Worst completion, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pan | 19 | 0.549–0.806 | 2.727–3.380 | 2.745–3.451 | 21.160 |
| Zoom | 30 | 0.458–1.229 | 2.689–3.580 | 2.705–4.235 | 35.319 |
| Pick | 4 | 0.327–1.240 | 2.606–3.969 | 2.615–4.014 | 17.239 |
| Drag | 349 | 0.744–2.327 | 3.194–16.543 | 3.238–804.842 | 130.872 |
| Wire | 83 | 0.337–1.214 | 2.508–5.990 | 2.519–10.124 | 22.220 |
| History | 434 | 0.460–1.321 | 2.725–14.064 | 2.739–1041.745 | 168.871 |

The five passes missed 34, 40, 110, 724 and 11 deadlines respectively.
In total **919 of 36,000 frames (2.55%)** finished late. During pass four
the submit and wait step peaked at 125.94 ms in drag and 133.70 ms in
history. The backlog reached 1.63 seconds. These two ten-second phases
accounted for 715 late frames. The measurement includes time waiting for
the host to resume after GPU completion. It cannot attribute the stalls
to a specific driver or process.

The ranges summarize five independent p95 values per phase. Timings
include release frames during dragging and repeated commits and undo
during wiring. The short unpaced benchmark times preview motion separately.

The replay polls the connectivity worker once per input sample and waits
for the latest revision at the end of each pass, outside the measured frames.
An on-time frame can still show pending nets. Each pass checks the sheet,
compares the settled retained drawing to a full pack
and verifies the partition of all 16,000 IC pins. It checks every supply
pin against a common net and every other pin against its wire endpoint and
all other nets. The idle probe uses GPU inspection around one second with
no input. It measures the replay driver only. A 30-second window idle test
is still needed.

The [previous development build](measurements/trace-before.txt) missed 1,241
of 36,000 deadlines (3.45%). A separate [contention run](measurements/trace-loaded.txt)
of the release build during concurrent compilations, before coalescing
obsolete requests, missed 2,459 (6.83%). One picking phase and one wiring
phase accounted for 1,231 of those misses. During the latter the replay
fell 776 ms behind the original schedule. System load and build options
differ between runs, so these numbers cannot isolate the effect of any
single optimization.

## GPU timestamps

In a separate [five-minute GPU profile](measurements/gpu-sustained.txt)
the GPU finished all 36,000 measured frames within 8.33 ms. The host
missed **302 scheduled deadlines (0.84%)**, including 245 during undo
and redo. The [short profile](measurements/gpu-profile.txt) missed 0 of
1,800. Both use the Gyr profiling build. The profiler's overall fps
includes warmup, verification and deliberate idle periods.

| Measured GPU time, ms | p50 | p95 | p99 | Worst |
| --- | ---: | ---: | ---: | ---: |
| Pan | 1.704 | 1.786 | 2.465 | 5.678 |
| Zoom | 1.663 | 1.935 | 2.713 | 6.557 |
| Pick | 1.700 | 1.862 | 2.906 | 5.757 |
| Drag | 1.760 | 1.861 | 2.516 | 4.627 |
| Wire | 1.700 | 1.715 | 2.257 | 3.725 |
| History | 1.686 | 1.726 | 2.003 | 3.740 |
| All | 1.700 | 1.832 | 2.466 | 6.557 |

To reproduce the table from the profiler's frame log, discard 600 warmup
frames and one verification frame. Each of five passes contains six blocks
of 1,200 samples in table order, followed by one verification frame. The
GPU timestamps cover a render pass. The name of its final draw in the
profile also covers earlier draws in that pass.

The [87 longest host intervals](measurements/gpu-outliers.tsv) exceeded
12.5 ms within a gesture. This calculation excludes the first interval of
each block to avoid timing reporting and idle pauses. In 85 of these 87
intervals the GPU ran for less than 4 ms. The longest interval between
host completions was 101.69 ms and that frame used 1.69 ms of GPU time.
The stricter deadline count includes wake-up delay and accumulated lateness.

## Incremental work

- The [connectivity worker](../src/circuit/worker.gyr) has its own sheet
  and graph. Transfers resume from the last fully queued ordinary edit,
  even when the editor has superseded its results. An interrupted page
  stream or guarded move falls back to the last published revision.
  Results carry a session and revision. Unpublished node changes and
  changed diagnostic rows accumulate until the editor accepts a reply.
  After supersession, the next quiet poll submits the latest revision.
  Under uninterrupted editing a 20 ms limit bounds the coalescing window.
  The initial request, new documents and guarded moves bypass this delay.
  This keeps rapid undo and redo from repeatedly copying the full sheet.
- [Electrical checks](../src/circuit/check.gyr) retain rule results per
  part, pin and electrical node. Both old and new net memberships contribute
  to invalidation. The worker still scans records to find changes and assemble
  the diagnostic list in sheet order. The worker transfers the range from
  the first changed diagnostic to the last and reports the new list length.
  A new document or rebuilt hash table
  requires fresh checks. Export independently checks the committed snapshot.
- [Spatial records](../src/editor/spatial.gyr) have reverse links. Moving
  inside the same cells requires no index writes. Each [geometry page](../src/scene/geometry.gyr)
  holds 64 owners. A change in stroke count repacks that page. Gaps in the
  edit log, a replacement document or exhausted page storage can require
  a full pack. While nets are pending, the renderer remembers which owners
  need new markers. They can be restored after a long gesture without
  replaying an expired edit journal.
- Short straight wires use the cell index to rule out pins, splits, overlaps
  and collinear merges. The general router handles ambiguous connections.
  The canvas and status bar share one snap calculation per frame.
- Each endpoint uses coordinates relative to a 64-step cell. The camera
  subtracts the cell origin in double precision before narrowing the
  offset for the shader. At overview zoom, fine symbol details disappear
  and the selected component gets a callout. A 4,096-entry [shaped text
  cache](../src/ui/runs.gyr) reuses glyph positions across zoom levels.
  The text renderer also caches the linear RGB palette.
- The [event loop](../src/main.gyr) drains queued input even when a worker
  poll is overdue. A timer that only advances a queue skips the drawable.
  The editor updates the OS cursor only when its shape changes.
  Three thread slots allow GPU fence waits, analysis and file operations
  to overlap. On macOS, input and rendering request interactive priority,
  while analysis and file work use user-initiated priority.

## Storage and handoff

The [history journal](../src/editor/history.gyr) stores one alternate
record per changed slot. Undo and redo exchange the alternate and active
versions. The editor keeps a separate committed copy for cancellation and
save snapshots. Each circular journal holds twice the sheet limit for its
record type. A transaction can always fit. Record pressure evicts complete
oldest transactions before the normal 31-step limit.

- [Worker tests](../src/circuit/tests/background.gyr) exercise obsolete
  replies, interrupted transfers, canceled moves and guarded commits.
  [Rule tests](../src/circuit/tests/erc.gyr) compare the ordered diagnostics
  with a fresh analysis. [File tests](../src/project/tests/file_jobs.gyr)
  cover edits during open, concurrent export and live analysis, and sparse
  save snapshots after grid changes, removals and undo.
- [Scale tests](../tests/scale.gyr) cover eviction with 45,000-item pastes,
  a paste requiring a split, private stretches and rejected shorts, straight
  wire normalization, negative cells and stale save results.
- The [seeded graph test](../tests/connectivity.gyr) compares 10,000 incremental
  edits with an independent breadth-first walk. Physical conductors and
  virtual name links are separate. A stress pass deletes the bridge and
  renames a supply label, checking each split and undo.
- [Persistence tests](../tests/workflow.gyr) exercise version 0 migration,
  deterministic save, duplicate ID rejection and recovery during shutdown.
  The [write interruption probe](../bench/replace/README.md) preserved the
  previous destination on a short write and process termination. The
  terminated process left a private temporary file. The guard checks size,
  mode and timestamp before rename. Another writer can still race the
  final metadata check and rename.
- The [KiCad 10.0.9 tests](../tests/handoff.gyr) run ERC, compare XML pin
  sets, net names and footprint IDs, then move and reannotate a resistor
  and check UUID continuity. A second fixture checks the supply, eight
  intentional opens on a mirrored and rotated IC, and stock footprint pad
  numbers. The large export benchmark verifies file generation only.

## Reproduce

Build the local compiler using the [setup instructions](../README.md).
From the repository root, run

```sh
mkdir -p build
gyr=.gyr/compiler/build/gyr
"$gyr" build tools/check-coordinates.gyr --locked --host native --release -o build/coordinates
build/coordinates
"$gyr" build --locked --release -o build/rookcad
ROOKCAD_TEST_BIN="$PWD/build/rookcad" "$gyr" test --locked --until 180s
"$gyr" run --gpu-debug . -- --smoke
"$gyr" run --gpu-debug --shader-engine spirv . -- --gpu-test
"$gyr" run . -- --benchmark
"$gyr" build --locked -o build/rookcad-dev
/usr/bin/time -l build/rookcad-dev --stress-benchmark
build/rookcad --trace-short
build/rookcad --trace
build/rookcad --trace-window
build/rookcad --trace-window --fastest
build/rookcad --trace-window --fastest --fullscreen
"$gyr" prof --gpu -o build/gpu-frames.txt . -- --trace-short
"$gyr" prof --gpu -o build/gpu-frames-sustained.txt . -- --trace
"$gyr" run --shader-engine spirv . -- --benchmark
"$gyr" check --locked --host linux-x86_64
"$gyr" check --locked --host windows-x86_64
```

The coordinate probe exercises optimized signed comparisons at each sheet
edge, on the axes and just beyond the allowed range. Keep KiCad and ngspice
on PATH for the external checks. The native smoke replay covers drag, undo, search,
mirror, pin checks, no-connect, redo, group selection, zoom, inline editing
and custom fields. The macOS window backend exposes Metal. The offscreen
tests run on Metal and MoltenVK and compare readback at the origin and
near opposite sheet edges.

## Remaining acceptance work

- Profile bulk routing, normalization and the first snapshot copy on the
  input thread. Measure worker latency separately from GPU frame time.
  The editor still copies a full snapshot on a journal gap. A file worker
  accepts one operation at a time.
- Verify display timing, physical input latency, idle window behavior,
  a readable 20 × 12 block view, first glyph costs, native Vulkan on Linux
  and Windows. MoltenVK ran on macOS.
- Repeat the [verified CLI reannotation workflow](interchange.md#verify-physical-continuity-through-reannotation)
  through the KiCad graphical project manager. The previous graphical
  automation timed out.
- Exercise actual full-volume failures, including failed sync and rename.
