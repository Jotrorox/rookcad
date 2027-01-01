# STM32F405 schematic and four-layer PCB

Open [f405.rookpro](f405.rookpro) to inspect net classes, the Flash bus
alias and the USB differential pair. [f405.rooksch](f405.rooksch) opens
on its own with embedded symbols and annotations. The example uses a
64-pin controller, a USB-C connector with stacked contacts, a regulator,
a crystal, reset and boot networks, serial flash, an indicator and two
headers. J2 exposes SWD and J3 exposes UART and I²C.

Open [f405.rookpcb](f405.rookpcb) to inspect the routed 35-part board.
Press **3** to view the assembly and **Escape** to return to the layout.
Select a part and press **F** to frame it. To cross-probe, open the project
first, then use **File → Open PCB Layout…** and **PCB → Show Selection in
Schematic**.

The 52 × 44 mm board is 1.6 mm thick. Ground occupies the first inner
layer and +3V3 occupies the second. Inspect the paired USB traces between
the controller and its series resistors. Power uses 0.50 mm tracks with
0.20 mm escapes at the fine-pitch controller pins. Six component bodies
in the assembly view use estimated dimensions.

This is a software test design without hardware validation. The class
widths, clearances and pair settings exercise project metadata. Check the
circuit, component selections, mechanical fit, signal integrity and
stackup independently before using any part of it in hardware.

## Try it

Run from the repository root with the [built editor](../../README.md).
Choose unused output names when repeating the commands.

```sh
./rookcad examples/controller/f405.rookpro
./rookcad --project-check examples/controller/f405.rookpro
./rookcad --project-probe examples/controller/f405.rookpro USB_D+
./rookcad --board-check examples/controller/f405.rookpcb
./rookcad --eco examples/controller/f405.rookpro examples/controller/f405.rookpcb
./rookcad --fabricate examples/controller/f405.rookpcb f405-fab --preset assembly
./rookcad --release examples/controller/f405.rooksch f405-full examples/controller/assembly.json
./rookcad --release examples/controller/f405.rooksch f405-lite examples/controller/assembly.json "No external flash"
```

The review should match 35 placements with no changes or conflicts.
Open `f405-fab/preview.html` to inspect the plots and drills, or use
**Manufacture → Export Assembly…** on macOS to open the review window.

The release folders contain a PDF, an SVG, a parts list, a pin list, a
JSON netlist and a release manifest. [Assembly settings](assembly.json)
provide a 35-part base design, a 33-part **No indicator** variant and
a 30-part **No external flash** variant. Unpopulated parts remain on
the schematic and are omitted from these BOMs.

## Check the KiCad board

Export to a new folder, keeping the local [footprint libraries](../../docs/libraries.md#kicad-board-libraries)
with the board. The 35 placements use ten distinct packages.

```sh
mkdir f405-exchange
./rookcad --save-board examples/controller/f405.rookpcb f405-exchange/f405.kicad_pcb
kicad-cli pcb drc --refill-zones --exit-code-violations -o f405-exchange/check.rpt f405-exchange/f405.kicad_pcb
```

The report should show zero violations, warnings and unconnected pads.
This procedure keeps all warning and error checks enabled.

## Mechanical assembly

Run `./rookcad --board-models examples/controller/f405.rookpcb` to see
the [model sources and placements](../../docs/pcb-3d.md#resolve-detailed-component-models).
The connector J1 needs `Connector_USB.3dshapes/USB_C_Receptacle_HRO_TYPE-C-31-M-12.step`.
Some KiCad installations include this model with the royalblue54L_feather
demo instead of the standard model collection. With that demo installed
on macOS, use

```sh
ROOKCAD_3DMODEL_DIR="/Library/Application Support/kicad/demos/royalblue54L_feather/lib/3dmodels" \
  ./rookcad --board-step examples/controller/f405.rookpcb F405-Assembly.step --strict
```

You can also put the model under `3dmodels/Connector_USB.3dshapes/`
beside the board. The required-model export checks all 35 references
and stops if a model is unavailable or unsupported. Verify each model
and placement against the parts you intend to use.

## Start a new layout

Use the [built-in footprints](../../docs/libraries.md) to make a separate
four-layer draft, check it against the schematic and locate a USB terminal.

```sh
./rookcad --create-pcb examples/controller/f405.rookpro draft.rookpcb
./rookcad --save-board draft.rookpcb controller.rookpcb 4 1.6
./rookcad --eco examples/controller/f405.rookpro controller.rookpcb
./rookcad --cross-probe examples/controller/f405.rookpro controller.rookpcb U1.44
```

The initial comparison should match 35 footprints with no changes or
conflicts. U1.44 is on `USB_D-`. An unrouted draft still requires an outline
and all electrical connections on the PCB.

## Connectivity test

[connections.txt](connections.txt) lists the expected pin groups. A dash
marks a separate unnamed net. Each pad on the `NC` line is intentionally
unconnected. The [regression test](../../src/handoff/tests/controller.gyr)
checks 125 connected pins on 30 nets and 37 individual no-connects. It
repeats the check after KiCad export and reimport. If `kicad-cli` is on
the search path, it runs KiCad ERC and checks the XML netlist as well.

## Library attribution

The embedded symbol definitions are converted from the
[KiCad symbol libraries](https://gitlab.com/kicad/libraries/kicad-symbols)
distributed with KiCad 10. Credit belongs to the KiCad library contributors.
The definitions retain the [KiCad library license and exception](https://www.kicad.org/libraries/license/),
based on [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Footprints are referenced by library identifier.
