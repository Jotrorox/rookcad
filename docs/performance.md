# RookCAD verification

Measured on Apple M5, macOS arm64, 25 December 2026. All editor code,
shaders, tests and benchmark drivers are Gyr. The
[specification](schematic-editor.md) sets a 120 Hz goal. The sustained
run still misses its frame budget.

## Offscreen measurements

The [working sheet](../src/benchmark.gyr) has 2,000 eight-pin ICs, 4,000
labels, 20,000 orthogonal segments and 2,000 junctions. All ICs share VCC.
The stress sheet repeats this ten times, then adds a supply label, a long
bridge and 32 branches for a total of 60,001 symbols and labels and 200,065
segments. The generators assign deterministic identities.

Each camera pass warms 20 frames and measures 120 on a 2560 × 1440 texture.
The overview starts at fit-to-sheet. Detail uses 12 pixels per grid interval
with labels and pin legends. The table shows p95 milliseconds from the
[Metal](measurements/metal.txt), [SPIR-V via MoltenVK](measurements/moltenvk.txt)
and [Metal stress](measurements/stress.txt) logs.

| Work measured | Metal | MoltenVK | Stress |
| --- | ---: | ---: | ---: |
| Pick, overview | 0.003 | 0.003 | 0.010 |
| Pan and CPU encoding, overview | 0.470 | 0.458 | 1.189 |
| Pan through completion, overview | 1.390 | 2.345 | 7.525 |
| Pick, detail | 0.002 | 0.003 | 0.002 |
| Pan and CPU encoding, detail | 0.722 | 0.693 | 0.756 |
| Pan through completion, detail | 2.542 | 2.146 | 1.313 |
| Connected drag, CPU | 0.686 | 0.697 | 0.757 |
| Connected drag through completion | 1.418 | 2.189 | 1.336 |
| Undo/redo application | 0.001 | 0.001 | 0.001 |
| Edit, spatial index | 0.189 | 0.193 | 1.590 |
| Edit, connectivity | 0.655 | 0.733 | 9.928 |
| Edit, electrical checks | 0.601 | 0.681 | 10.932 |
| Edit, geometry preparation | 0.144 | 0.163 | 2.723 |
| Edit through CPU encoding | 2.201 | 2.458 | 26.065 |
| Edit through completion | 3.443 | 4.217 | 28.308 |

At the final detail position the stress view submitted 8,448 of
1,120,198 retained records. Its two GPU geometry slots used 128.3 MiB.
The stress process peaked at 821.9 MiB resident across all phases,
including serialization and the 108.0 MiB schematic export. One native
save took 235.57 ms, including 3.22 ms to hand off the snapshot. One
load took 307.96 ms. These include startup and shutdown of the writer
for the save and exclude first display for the load.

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
packing, encoding and completion.

Completion includes a blocking GPU finish. CPU and GPU execution overlap.
The tests exclude window creation, physical input and presentation. Mapped
bytes count application writes. Bus traffic depends on the driver.
Percentiles for different phases are independent.

## Sustained replay

[Trace source](../src/trace.gyr) · [Raw replay](measurements/trace.txt)

After five seconds of warmup, five passes each schedule 7,200 input samples
at 120 Hz. Each phase has ten seconds of input. The driver preserves every
sample, including when a frame is late. A miss means completion exceeded
the sample's scheduled start by more than 8.33 ms. This includes scheduling
delay and can count consecutive misses after one expensive frame. Actual
display refreshes and input queue drops require a windowed run.

| Phase | Misses / 6,000 | CPU p95 range, ms | Completion p95 range, ms | Worst completion, ms |
| --- | ---: | ---: | ---: | ---: |
| Pan | 45 | 0.823–4.064 | 3.997–6.435 | 23.672 |
| Zoom | 42 | 1.940–4.161 | 4.431–6.593 | 13.063 |
| Pick | 26 | 3.508–4.223 | 5.706–6.533 | 18.797 |
| Drag | 415 | 3.928–4.371 | 6.363–8.698 | 87.355 |
| Wire | 827 | 5.467–10.248 | 7.880–12.670 | 22.262 |
| History | 148 | 3.364–3.928 | 5.707–8.131 | 18.332 |

Across all five trials, 1,503 of 36,000 samples (4.17%) finished late.
The ranges summarize five independent p95 values per phase. Timings
include the release frames during dragging and repeated commits and undo
during wiring. The short unpaced benchmark times preview motion separately.

Each pass checks the sheet, compares the retained drawing to a full pack
and verifies the partition of all 16,000 IC pins. It checks every supply
pin against a common net and every other pin against its wire endpoint and
all other nets. The idle probe uses GPU inspection around one second with
no input. It measures the replay driver only. A 30-second window idle test
is still needed. The replay ran alongside development work and is useful for
identifying slow phases. Use a quiet dedicated machine for acceptance.

## Storage and handoff

The [history journal](../src/editor/history.gyr) stores one alternate
record per changed slot. Undo and redo exchange the alternate and active
versions. The editor keeps a separate committed copy for cancellation and
save snapshots. Each circular journal holds twice the sheet limit for its
record type. A transaction can always fit. Record pressure evicts complete
oldest transactions before the normal 31-step limit.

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

From the repository root with the sibling Gyr toolchain, run

```sh
../gyr/build/gyr build --locked -o build/rookcad
ROOKCAD_TEST_BIN="$PWD/build/rookcad" ../gyr/build/gyr test
../gyr/build/gyr run --gpu-debug . -- --smoke
build/rookcad --benchmark
/usr/bin/time -l build/rookcad --stress-benchmark
build/rookcad --trace
../gyr/build/gyr run --shader-engine spirv . -- --benchmark
../gyr/build/gyr check --locked --host linux-x86_64
../gyr/build/gyr check --locked --host windows-x86_64
```

All 35 tests passed with KiCad on PATH and the packaged executable set via
`ROOKCAD_TEST_BIN`. The native smoke replay covers drag, undo, search,
mirror, pin checks, no-connect, redo, group selection and zoom.

## Remaining acceptance work

- Move expensive net checks and bulk routing off the input thread. The
  spatial index and full rule list still rebuild on revision changes.
  Opening and exporting are synchronous. Writer submission copies populated
  records on the main thread and can wait for room in the batch queue.
- Verify display timing, physical input latency, idle window behavior,
  a readable 20 × 12 block view, first glyph costs, native Vulkan on Linux
  and Windows, and an isolated GPU profile. MoltenVK ran on macOS.
- Update a blank PCB and repeat after reannotation to confirm physical
  footprint continuity. The KiCad project manager previously timed out
  during graphical automation.
- Exercise actual full-volume failures, including failed sync and rename.
