# RookCAD

RookCAD is a native schematic and PCB editor written in [Gyr](https://github.com/Jotrorox/gyr).
It supports hierarchical designs, reusable sheets, electrical checks,
symbol and footprint libraries, circuit simulation and manufacturing
documents. Its PCB workspace edits KiCad placement and copper, routes
single tracks and differential pairs on the outer layers, and checks
clearances against project and net rules. KiCad 10 provides the geometry
and plotting tools for 3D assembly views and fabrication packages.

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
- The [Signal link PCB](examples/layout/signal-link.kicad_pcb) has three
  connections left to route. Open it with **File → Open PCB layout…** and
  follow the [layout exercise](docs/pcb.md). The [routed example](examples/layout/signal-link-routed.kicad_pcb)
  uses a via and a copper pour. Try **B** for a via, **P** for a pour,
  **O** for the board outline and **R** for design rules.
- The [differential routing exercise](examples/layout/differential.kicad_pcb)
  has matched pad pairs. Press **X**, then **Tab** to cycle routing modes.
  Try **3** on the routed Signal link to inspect its STEP models.
- The [filter project](examples/hierarchy/blocks.rookpro) has two instances
  of one filter, different resistor values and a bus with four signals.
- The [STM32F405 exercise](examples/controller/README.md) includes USB-C,
  SWD, flash memory, a crystal, power and three assembly configurations.
  It is an editor test fixture without hardware validation.

The editor reads embedded symbols without a separate library installation.
Install KiCad libraries for component browsing, PCB creation and STEP models.
Put KiCad 10's `kicad-cli` on your search path for independent integration
checks, 3D export and fabrication files, and
`ngspice` for simulation. Check footprints, pin assignments and electrical
rules before layout. A generated PCB is an unrouted placement draft.

```sh
./rookcad --check examples/supply.rooksch
./rookcad --project-check examples/hierarchy/blocks.rookpro
./rookcad examples/layout/signal-link.kicad_pcb
./rookcad --board-3d examples/layout/signal-link-routed.kicad_pcb Assembly.html
./rookcad --fabricate examples/layout/signal-link-routed.kicad_pcb Fabrication
./rookcad --project-bundle examples/hierarchy/blocks.rookpro filter-board
./rookcad --release examples/controller/f405.rooksch controller-docs examples/controller/assembly.json
./rookcad --help
```

Choose new output names. Open `filter-board/RookCAD.kicad_pro` in KiCad 10.
The release directory contains PDF and SVG drawings, a bill of materials,
a pin list, a JSON netlist and a manifest.

## Guides

| Workflow | Guide |
| --- | --- |
| Place, wire, annotate and edit fields | [Editor](docs/editor-guide.md) · [Bulk editing and shortcuts](docs/productivity.md) |
| Route schematic wires, pairs and buses | [Routing](docs/routing.md) |
| Place footprints and route copper | [PCB layout and checks](docs/pcb.md) |
| Push tracks, route differential pairs and match lengths | [Interactive routing](docs/pcb-routing.md) |
| Set project and per-net limits | [PCB rules and KiCad round trips](docs/pcb-rules.md) |
| Review and manufacture a board | [3D viewer](docs/pcb-3d.md) · [Fabrication package](docs/fabrication.md) |
| Define components and assign packages | [Symbol editor](docs/symbols.md) · [Footprint checks](docs/footprints.md) |
| Organize and verify a circuit | [Projects, buses and constraints](docs/hierarchy.md) · [Project component table](docs/hierarchy.md#project-component-table) · [Electrical rules](docs/electrical-rules.md) |
| Exchange design changes | [KiCad import, project updates, PCB comparisons and cross-probing](docs/interchange.md) |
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

To [compare the imported pin connections](docs/interchange.md#compare-imported-connectivity)
against KiCad's XML export, run `python3 tools/check-kicad.py examples/exchange`
with `kicad-cli` on your path.
Run `python3 tools/check-kicad-pcb.py --rookcad ./rookcad` with KiCad 10 and
its footprint libraries installed to verify PCB updates after reannotation.
Run `python3 tools/check-layout.py` to verify PCB edits, pours and per-net
limits against KiCad 10's zone refill and design checks. With the standard
STEP models installed, `node tools/check-assembly.mjs ./rookcad` verifies
the 3D assembly export and component clearance calculations.

The GPU checks need a graphics session. See [performance tests](docs/performance.md)
for larger sheets and timing runs. The [original specification](docs/schematic-editor.md)
records the first release goals.

[MIT license](LICENSE) · [Example symbol credits](examples/controller/README.md#library-attribution)
