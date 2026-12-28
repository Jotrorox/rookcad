# RookCAD

RookCAD is a native schematic and PCB editor written in [Gyr](https://github.com/Jotrorox/gyr).
Draw a schematic, assign packages, route a multilayer board and inspect
the assembly in 3D. RookCAD includes [symbols and footprints](docs/libraries.md),
a layout checker and a Gerber and drill exporter. The editor and these
workflows run without a separate CAD installation.

A project uses `.rookpro` and `.rooksch` files. Reusable symbol libraries use `.rooksym`. A [board](docs/pcb.md)
uses one `.rookpcb` file for placement, copper, stack, rules and routing
settings. On macOS, use the system menu bar to switch tools. **PCB**
contains layout and synchronization commands, **Layers** controls the
stack, and **Manufacture** creates production and review files. The
**KiCad** menu groups optional import, update and export commands.

## Build and run

The native editor requires a GPU. The build below uses Git, Meson, Ninja,
`patch` and a C compiler with 128-bit integer support, such as Clang on
Apple silicon. Run these commands from a fresh RookCAD checkout.

```sh
mkdir -p .gyr
git clone --no-checkout https://github.com/Jotrorox/gyr.git .gyr/source
git -C .gyr/source checkout --detach 59a4183200ff467a8301a9cdcfb00ee93f738a36
tools/build-gyr.sh .gyr/source
.gyr/compiler/build/gyr build --locked --release -o rookcad
./rookcad examples/controller/f405.rookpro
```

The [build script](tools/build-gyr.sh) makes a local compiler under
`.gyr/compiler`. The [patch](tools/gyr-desktop.patch) raises the analysis
limits needed to keep the PCB and schematic open at the same time. If
you built an earlier version of RookCAD, rerun `tools/build-gyr.sh` with
the pinned source path before rebuilding the editor. The patch also checks for event registrations
and executor spawns before tracing potential waiters through the entire
call graph. It preserves signed coordinate comparisons in optimized builds
when the compiler inlines a point on an axis. The original source tree
stays unchanged.
Keep the source directory in place because the compiler uses its libraries.
For a compatible existing Gyr checkout, supply its path to the script and
skip the clone and checkout steps.

On Apple silicon, run `tools/build-app.sh` after building the compiler to
create `build/RookCAD.app` and `build/RookCAD.zip`. The app is ad-hoc
signed for local use on macOS 14 or later. Launch it with
`open build/RookCAD.app`.

Press **Cmd+K** on macOS or **Ctrl+K** elsewhere to search commands.
**A** opens the symbol sidebar. Use **Shift+A** for the full browser with
symbol and footprint previews. **W** starts a wire. **Tab** cycles between
single wires, pairs, buses and entries. **Shift+Space** switches between
90°, 45° and free-angle wiring. Click a warning on the sheet to inspect it
or use **I** to list checks. **Home** fits the sheet. Use **Project navigator** for sheets,
nets, components, ports, checks, exclusions and [rules](docs/hierarchy.md#rules-and-checks).
In a project, the footer
shows separate results for the active sheet and the whole circuit.

## Try a design

- The [3.3 V supply](examples/supply.rooksch) is a small single sheet.
- The [Signal link PCB](examples/layout/signal-link.rookpcb) has three
  connections left to route. Open it with **File → Open PCB layout…** and
  follow the [layout exercise](docs/pcb.md). The [routed example](examples/layout/signal-link-routed.rookpcb)
  uses a via and a copper pour. Try **B** for a via, **P** for a pour,
  **O** for the board outline and **R** for design rules.
- The [differential routing exercise](examples/layout/differential.rookpcb)
  has matched pad pairs. Press **X**, then **Tab** to cycle routing modes.
- The [four-layer example](examples/layout/four-layer.rookpcb) has an inner
  ground pour and through, blind and buried vias. Press **3** to inspect
  the assembly, then **Escape** to return to the layout.
- The [filter project](examples/hierarchy/blocks.rookpro) has two instances
  of one filter, different resistor values and a bus with four signals.
- The [STM32F405 exercise](examples/controller/README.md) includes a
  [routed four-layer PCB](examples/controller/f405.rookpcb) with 35 parts,
  USB-C, SWD, flash memory, a crystal and three assembly configurations.
  It is an editor test fixture without hardware validation.

Use `ngspice` for circuit simulation. For a self-contained board exercise,
run the following commands from the repository root. Choose new output paths.

```sh
./rookcad --check examples/supply.rooksch
./rookcad --project-check examples/hierarchy/blocks.rookpro
./rookcad --create-pcb examples/controller/f405.rookpro draft.rookpcb
./rookcad --save-board draft.rookpcb controller.rookpcb 4 1.6
./rookcad examples/layout/signal-link.rookpcb
./rookcad --board-check examples/layout/four-layer.rookpcb
./rookcad --board-3d examples/layout/four-layer.rookpcb Assembly.html
./rookcad --fabricate examples/layout/four-layer.rookpcb Fabrication
./rookcad --release examples/controller/f405.rooksch controller-docs examples/controller/assembly.json
./rookcad --help
```

Generated layouts are placement drafts. Finish placement, draw a profile and
route all connections before exporting. Review `Fabrication/preview.html`
and `Fabrication/assembly.svg` alongside the production ZIP. Verify the
stack, drill spans and design limits with the fabricator.

## Guides

| Workflow | Guide |
| --- | --- |
| Place, wire, annotate and edit fields | [Editor](docs/editor-guide.md) · [Bulk editing and shortcuts](docs/productivity.md) |
| Route schematic wires, pairs and buses | [Routing](docs/routing.md) |
| Place footprints and route copper | [PCB layout](docs/pcb.md) · [Editing and recovery](docs/pcb-editing.md) · [Layer stacks](docs/pcb-layers.md) |
| Push tracks, route differential pairs and match lengths | [Interactive routing](docs/pcb-routing.md) |
| Set project and per-net limits | [PCB design rules](docs/pcb-rules.md) |
| Review and manufacture a board | [3D viewer](docs/pcb-3d.md) · [Fabrication package](docs/fabrication.md) |
| Define components and assign packages | [Built-in libraries](docs/libraries.md) · [Symbol editor](docs/symbols.md) · [Footprint checks](docs/footprints.md) |
| Organize and verify a circuit | [Projects, buses and constraints](docs/hierarchy.md) · [Project component table](docs/hierarchy.md#project-component-table) · [Electrical rules](docs/electrical-rules.md) |
| Exchange design changes | [Schematic and PCB synchronization](docs/pcb-sync.md) · [Optional KiCad interchange](docs/interchange.md) |
| Document and release a design | [Drawing tools](docs/drawing.md) · [Drawing tables](docs/drawing.md#drawing-tables) · [Publishing and variants](docs/publishing.md) |
| Analyze a circuit | [SPICE models, probes and waveforms](docs/simulation.md) |
| Track parts and revisions | [Catalogs, supplier quotes, scripts and reviews](docs/managed.md) |

## Verify the build

```sh
.gyr/compiler/build/gyr build tools/check-coordinates.gyr --host native --locked --release -o .gyr/coordinates
.gyr/coordinates
ROOKCAD_TEST_BIN="$PWD/rookcad" .gyr/compiler/build/gyr test --locked --until 180s
./rookcad --gpu-test
./rookcad --smoke
```

Run `python3 tools/check-native.py ./rookcad` to exercise native symbol libraries,
PCB creation, synchronization, corruption handling and panel export with
only the built-in parts.
`node tools/check-assembly.mjs ./rookcad` checks the standalone viewer.

Optional compatibility checks use an installed KiCad CLI. Run
`python3 tools/check-kicad.py examples/exchange` to compare pin connectivity,
`python3 tools/check-kicad-pcb.py --rookcad ./rookcad` for reannotation, and
`python3 tools/check-layout.py` for rule and copper round trips.

Use the [large-board regression test](docs/large-board.md) to check up
to 4,096 footprints, including a deliberately broken final connection.

On macOS this additional check opens and closes a small AppKit window,
exercises the native menu items and verifies event delivery.

```sh
.gyr/compiler/build/gyr build tools/check-macos-menus.gyr --host native --locked -o .gyr/check-macos-menus
.gyr/check-macos-menus
```

The GPU checks need a graphics session. See [performance tests](docs/performance.md)
for larger sheets and timing runs. The [original specification](docs/schematic-editor.md)
records the first release goals.

[MIT license](LICENSE) · [Example symbol credits](examples/controller/README.md#library-attribution)
