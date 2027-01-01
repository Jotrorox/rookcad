# RookCAD

RookCAD is a native schematic and PCB editor written in [Gyr](https://github.com/Jotrorox/gyr).
Draw a schematic, assign packages, route a multilayer board and inspect
the assembly in 3D. RookCAD includes [145 symbols and 333 footprints](docs/libraries.md),
a [footprint editor](docs/footprint-editor.md), layout checks and Gerber,
drill and STEP export. The editor and these
workflows run without a separate CAD installation.

A project uses `.rookpro` and `.rooksch` files. Reusable symbol libraries use `.rooksym`. A [board](docs/pcb.md)
uses one `.rookpcb` file for placement, copper, stack, rules and routing
settings. On macOS, use the system menu bar to switch tools. **PCB**
contains layout and synchronization commands, **Layers** controls the
stack, and **Manufacture** creates production and review files. The
**KiCad** menu groups optional import, update and export commands.

## Build and run

The native editor requires a GPU. To build on macOS or Linux, install Git,
Python 3, Meson, Ninja, `tar`, `patch`, a current stable Rust toolchain
with Cargo, and a C compiler with 128-bit integer support, such as Clang
on Apple silicon. From a fresh checkout, run

```sh
tools/build.sh
./rookcad examples/controller/f405.rookpro
```

The [build script](tools/build.sh) runs a locked release build. Use
`tools/build.sh -o FILE` for another destination. The [Gyr launcher](tools/gyr)
finds the pinned revision in a local Git repository (`GYR_SOURCE`,
`.gyr/source` or `../gyr`) or fetches it from GitHub on the first build.
It reads the committed files without changing the source checkout, applies
the [desktop compiler patch](tools/gyr-desktop.patch), and caches the
compiler and libraries under `.gyr/toolchains`. Changes to the pin or patch
trigger a rebuild automatically. A cached build works offline. Set
`ROOKCAD_OFFLINE=1` to prevent downloads even on the first run. An
offline build needs the pinned Gyr source and the locked Cargo packages
in the local caches.

The build installs `rookcad-svg` and its notices alongside the executable.
Keep them together when moving a standalone build. The macOS app includes
them in its bundle. The helper uses resvg for advanced static artwork,
including text, stylesheets and colour separations. You can edit and
manufacture a saved logo without the original SVG or its fonts.

On Apple silicon, run `tools/build-app.sh` to create `build/RookCAD.app`
and `build/RookCAD.zip` for macOS 14 or later. Launch with
`open build/RookCAD.app`. Local development builds use ad hoc signing.
To sign with Developer ID, choose a **Developer ID Application** identity
from `security find-identity -v -p codesigning` and run
`ROOKCAD_SIGN_IDENTITY="<certificate hash>" tools/build-app.sh`.
This enables the hardened runtime and signs locally. Set
`ROOKCAD_TIMESTAMP=1` to request a secure timestamp from Apple.
The script verifies the bundle and its archived copy locally. It never
submits the app for notarization or publishes the archive.
Use `build/RookCAD.app/Contents/MacOS/RookCAD` in place for command-line
operations with the signed app. The bundle signature covers its property
list and resources. Build a separate CLI with `tools/build.sh` if you
need to move the executable on its own.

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
- The [advanced Signal link](examples/layout/advanced.rookpcb) combines
  five-spoke thermal reliefs and angled hatching, a keepout, custom pads, a rounded
  perimeter, two bores, a milled slot and a dimension. Press **H** to
  edit keepouts, **A** to draw graphics and **Shift+E** to export STEP.
  Use **Manufacture → Export STEP with Required Models…** to require
  [detailed component geometry](docs/pcb-3d.md#resolve-detailed-component-models).
  To check the exchanged board in KiCad, copy [Example.pretty](examples/footprints/Example.pretty)
  and its [fp-lib-table](examples/footprints/fp-lib-table) beside the new
  KiCad project. Merge the entry if the project already has a library table.
- The [compound logo](examples/layout/compound-logo.rookpcb) uses
  [SVG artwork](examples/layout/compound-logo.svg) with cutouts, curves and strokes.
  Import [PULSE](examples/layout/ink-separation.svg) in Graphics to try
  [printing the masked icon and lettering separately](docs/pcb-graphics.md#select-printable-ink).
- Open [HybridLink](examples/footprints/Workshop.pretty/HybridLink.kicad_mod)
  to try the [footprint editor](docs/footprint-editor.md).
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
./rookcad --board-step examples/layout/advanced.rookpcb Assembly.step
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
| Design a footprint | [Footprint editor](docs/footprint-editor.md) · [Custom pads and pad stacks](docs/pad-stacks.md) |
| Shape the board and its copper | [Profiles and milling](docs/pcb-profiles.md) · [Zones and thermals](docs/pcb-zones.md) · [Keepouts](docs/pcb-keepouts.md) |
| Add labels, logos and dimensions | [PCB graphics](docs/pcb-graphics.md) |
| Push tracks, route differential pairs and match lengths | [Interactive routing](docs/pcb-routing.md) |
| Set project and per-net limits | [PCB design rules](docs/pcb-rules.md) |
| Review and manufacture a board | [3D viewer and STEP export](docs/pcb-3d.md) · [Fabrication package](docs/fabrication.md) |
| Define components and assign packages | [Built-in libraries](docs/libraries.md) · [Symbol editor](docs/symbols.md) · [Footprint checks](docs/footprints.md) |
| Organize and verify a circuit | [Projects, buses and constraints](docs/hierarchy.md) · [Project component table](docs/hierarchy.md#project-component-table) · [Electrical rules](docs/electrical-rules.md) |
| Exchange design changes | [Schematic and PCB synchronization](docs/pcb-sync.md) · [Optional KiCad interchange](docs/interchange.md) |
| Document and release a design | [Drawing tools](docs/drawing.md) · [Drawing tables](docs/drawing.md#drawing-tables) · [Publishing and variants](docs/publishing.md) |
| Analyze a circuit | [SPICE models, probes and waveforms](docs/simulation.md) |
| Track parts and revisions | [Catalogs, supplier quotes, scripts and reviews](docs/managed.md) |

## Verify the build

```sh
tools/gyr build tools/check-coordinates.gyr --host native --locked --release -o .gyr/coordinates
.gyr/coordinates
python3 tools/check-desktop-compiler.py
ROOKCAD_TEST_BIN="$PWD/rookcad" tools/gyr test --locked --until 180s
./rookcad --gpu-test
./rookcad --smoke
```

Run `python3 tools/check-bootstrap.py` to verify a fresh compiler build,
offline reuse and automatic rebuilding after a patch change in a temporary
directory. Run `python3 tools/check-native.py ./rookcad` to exercise native symbol libraries,
PCB creation, synchronization, custom geometry, STEP, corruption handling
and panel export with only the built-in parts.
`node tools/check-assembly.mjs ./rookcad` checks the standalone viewer.
`python3 tools/check-svg.py ./rookcad` checks imported SVG artwork against
the resulting Gerber regions.
The [STEP guide](docs/pcb-3d.md#export-a-mechanical-step-assembly) includes
an independent geometry check with Open CASCADE.

Optional compatibility checks use an installed KiCad CLI. Run
`python3 tools/check-kicad.py examples/exchange` to compare pin connectivity,
`python3 tools/check-kicad-pcb.py --rookcad ./rookcad` for reannotation, and
`python3 tools/check-layout.py` for rule and copper round trips.

Use the [large-board regression test](docs/large-board.md) to check up
to 4,096 footprints, including a deliberately broken final connection.

On macOS this additional check opens and closes a small AppKit window,
exercises the native menu items and verifies event delivery.

```sh
tools/gyr build tools/check-macos-menus.gyr --host native --locked -o .gyr/check-macos-menus
.gyr/check-macos-menus
```

The GPU checks need a graphics session. See [performance tests](docs/performance.md)
for larger sheets and timing runs. The [original specification](docs/schematic-editor.md)
records the first release goals.

[MIT license](LICENSE) · [Example symbol credits](examples/controller/README.md#library-attribution)
